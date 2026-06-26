"""
yt-dlp based extractor for YouTube and 1000+ supported sites.
"""
import asyncio
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Sites that yt-dlp handles better than our HTML extractor
YTDLP_DOMAINS = {
    "youtube.com", "youtu.be",
    "instagram.com", "instagr.am",
    "twitter.com", "x.com", "t.co",
    "tiktok.com", "vm.tiktok.com",
    "facebook.com", "fb.watch",
    "dailymotion.com", "dai.ly",
    "twitch.tv", "clips.twitch.tv",
    "reddit.com", "v.redd.it",
    "bilibili.com",
    "vimeo.com",
    "streamable.com",
    "gfycat.com",
    "imgur.com",
    "ted.com",
    "rumble.com",
    "odysee.com",
    "loom.com",
}


def should_use_ytdlp(url: str) -> bool:
    """Check if URL should be handled by yt-dlp."""
    from urllib.parse import urlparse
    hostname = urlparse(url).hostname or ""
    hostname = hostname.replace("www.", "")
    return hostname in YTDLP_DOMAINS


def format_size(bytes_val) -> str:
    """Format bytes to human readable size."""
    if not bytes_val:
        return ""
    try:
        b = int(bytes_val)
        for unit in ["B", "KB", "MB", "GB"]:
            if b < 1024:
                return f"{b:.1f} {unit}"
            b /= 1024
        return f"{b:.1f} GB"
    except (ValueError, TypeError):
        return ""


async def extract_with_ytdlp(url: str) -> dict:
    """
    Extract video info using yt-dlp.
    Returns same format as the HTML extractor.
    """
    try:
        import yt_dlp
    except ImportError:
        logger.error("yt-dlp not installed. Run: pip install yt-dlp")
        return {"error": "yt-dlp not installed", "title": "", "thumbnail": "", "videos": [], "url": url}

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": False,
        "noplaylist": True,
        "skip_download": True,
        # Don't actually download, just get info
        "format": "bestvideo+bestaudio/best",
        # Cookies from browser for sites that need login
        # "cookiesfrombrowser": ("chrome",),
    }

    def run_ytdlp():
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            return ydl.extract_info(url, download=False)

    try:
        # Run in thread pool to avoid blocking async event loop
        loop = asyncio.get_event_loop()
        info = await loop.run_in_executor(None, run_ytdlp)
    except Exception as e:
        logger.error(f"yt-dlp extraction failed for {url}: {e}")
        return {
            "error": str(e),
            "title": "",
            "thumbnail": "",
            "videos": [],
            "url": url,
        }

    if not info:
        return {"error": "No info returned", "title": "", "thumbnail": "", "videos": [], "url": url}

    title = info.get("title", "")
    thumbnail = info.get("thumbnail", "")
    formats = info.get("formats", [])

    videos = []
    seen_quality_format = set()

    for fmt in formats:
        fmt_id = fmt.get("format_id", "")
        vcodec = fmt.get("vcodec", "none")
        acodec = fmt.get("acodec", "none")
        ext = fmt.get("ext", "mp4")
        url_direct = fmt.get("url", "")
        manifest_url = fmt.get("manifest_url", "")
        protocol = fmt.get("protocol", "")

        # Skip audio-only formats
        if vcodec == "none":
            continue

        # Skip formats without a usable URL
        if not url_direct and not manifest_url:
            continue

        # Determine quality
        height = fmt.get("height")
        width = fmt.get("width")
        if height:
            quality = f"{height}p"
        elif width:
            quality = f"{width}w"
        else:
            quality = fmt.get("format_note", "Unknown")

        # Determine format
        if protocol in ("m3u8", "m3u8_native"):
            file_format = "hls"
            video_url = manifest_url or url_direct
        elif protocol == "mpd":
            file_format = "dash"
            video_url = manifest_url or url_direct
        else:
            file_format = ext
            video_url = url_direct

        # Deduplicate by quality+format combo
        key = f"{quality}-{file_format}"
        if key in seen_quality_format:
            continue
        seen_quality_format.add(key)

        # File size
        filesize = fmt.get("filesize") or fmt.get("filesize_approx")
        size = format_size(filesize)

        videos.append({
            "url": video_url,
            "quality": quality,
            "format": file_format,
            "size": size,
            "source": "yt-dlp",
        })

    # Sort by quality (highest first)
    def quality_sort_key(v):
        q = v["quality"]
        try:
            return -int(q.replace("p", "").replace("w", ""))
        except ValueError:
            return 0

    videos.sort(key=quality_sort_key)

    # If no separate format URLs (e.g. direct stream), add the best format URL
    if not videos and info.get("url"):
        videos.append({
            "url": info["url"],
            "quality": f"{info.get('height', 'Unknown')}p" if info.get("height") else "Best",
            "format": info.get("ext", "mp4"),
            "size": format_size(info.get("filesize")),
            "source": "yt-dlp",
        })

    return {
        "title": title,
        "thumbnail": thumbnail,
        "videos": videos,
        "url": url,
    }
