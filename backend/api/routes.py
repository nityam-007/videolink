"""API Routes"""
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, field_validator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import Optional, List
import logging

from core.validators import validate_url, normalize_url
from core.config import settings
from db.database import get_db, SearchHistory, ExtractedVideo, User
from services.extractor import extract_videos_smart as extract_videos
from services.cache import get_cached_result, cache_result

logger = logging.getLogger(__name__)
router = APIRouter()


class ExtractRequest(BaseModel):
    url: str

    @field_validator("url")
    @classmethod
    def validate_url_field(cls, v):
        from core.validators import normalize_url, validate_url
        v = normalize_url(v)
        is_valid, error = validate_url(v)
        if not is_valid:
            raise ValueError(error)
        return v


class VideoItem(BaseModel):
    quality: str
    format: str
    size: str
    url: str
    source: Optional[str] = None


class ExtractResponse(BaseModel):
    title: str
    thumbnail: str
    videos: List[VideoItem]
    cached: bool = False
    url: str


class SearchHistoryItem(BaseModel):
    id: int
    url: str
    title: Optional[str]
    thumbnail: Optional[str]
    video_count: int
    success: bool
    created_at: str


async def get_or_create_user(request: Request, db: AsyncSession) -> User:
    """Get or create user based on IP"""
    ip = request.client.host if request.client else "unknown"
    result = await db.execute(select(User).where(User.ip_address == ip))
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            ip_address=ip,
            user_agent=request.headers.get("user-agent", "")[:500],
        )
        db.add(user)
        await db.flush()

    return user


@router.post("/extract", response_model=ExtractResponse)
async def extract_video(
    body: ExtractRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Extract video URLs from a webpage.
    
    Accepts a URL and returns extracted video information including
    multiple quality options, formats, and metadata.
    """
    url = body.url
    logger.info(f"Extraction requested for: {url}")

    # Check cache first
    cached = await get_cached_result(url)
    if cached:
        return ExtractResponse(**cached, cached=True)

    # Get/create user
    user = await get_or_create_user(request, db)

    # Perform extraction
    try:
        result = await extract_videos(url, use_playwright=settings.USE_PLAYWRIGHT)
    except Exception as e:
        logger.error(f"Extraction failed for {url}: {e}")
        # Record failed search
        search = SearchHistory(
            user_id=user.id,
            url=url,
            success=False,
            error_message=str(e)[:500],
        )
        db.add(search)
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")

    videos = result.get("videos", [])
    title = result.get("title", "")
    thumbnail = result.get("thumbnail", "")

    # Save to database
    search = SearchHistory(
        user_id=user.id,
        url=url,
        title=title[:500] if title else None,
        thumbnail=thumbnail[:1000] if thumbnail else None,
        video_count=len(videos),
        success=True,
    )
    db.add(search)
    await db.flush()

    # Save extracted videos
    for video in videos[:50]:  # Cap at 50 videos
        ev = ExtractedVideo(
            search_id=search.id,
            url=video.get("url", "")[:2000],
            quality=video.get("quality", "")[:50],
            format=video.get("format", "")[:20],
            size=video.get("size", "")[:50],
            source_type=video.get("source", "")[:100],
        )
        db.add(ev)

    # Prepare response
    response_data = {
        "title": title,
        "thumbnail": thumbnail,
        "videos": [
            {
                "quality": v.get("quality", "Unknown"),
                "format": v.get("format", "mp4"),
                "size": v.get("size", ""),
                "url": v.get("url", ""),
                "source": v.get("source", ""),
            }
            for v in videos
        ],
        "url": url,
        "cached": False,
    }

    # Cache the result
    await cache_result(url, response_data)

    return ExtractResponse(**response_data)


@router.get("/history", response_model=List[SearchHistoryItem])
async def get_history(
    request: Request,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    """Get recent search history for current user"""
    ip = request.client.host if request.client else "unknown"

    result = await db.execute(
        select(SearchHistory)
        .join(User)
        .where(User.ip_address == ip)
        .where(SearchHistory.success == True)
        .order_by(desc(SearchHistory.created_at))
        .limit(min(limit, 50))
    )
    searches = result.scalars().all()

    return [
        SearchHistoryItem(
            id=s.id,
            url=s.url,
            title=s.title,
            thumbnail=s.thumbnail,
            video_count=s.video_count,
            success=s.success,
            created_at=s.created_at.isoformat() if s.created_at else "",
        )
        for s in searches
    ]


@router.delete("/history/{search_id}")
async def delete_history_item(
    search_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Delete a search history item"""
    ip = request.client.host if request.client else "unknown"

    result = await db.execute(
        select(SearchHistory)
        .join(User)
        .where(SearchHistory.id == search_id)
        .where(User.ip_address == ip)
    )
    search = result.scalar_one_or_none()

    if not search:
        raise HTTPException(status_code=404, detail="History item not found")

    await db.delete(search)
    return {"message": "Deleted successfully"}


@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get global extraction statistics"""
    from sqlalchemy import func

    total_searches = await db.execute(select(func.count(SearchHistory.id)))
    total_videos = await db.execute(select(func.count(ExtractedVideo.id)))

    return {
        "total_searches": total_searches.scalar() or 0,
        "total_videos_extracted": total_videos.scalar() or 0,
    }
