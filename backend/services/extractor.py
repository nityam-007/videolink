"""
VideoLink Extraction Engine
Extracts video URLs from webpages using multiple strategies.
"""
import json
import logging
import re
from typing import Optional
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Quality patterns for URL heuristics
QUALITY_PATTERNS = [
    (r"2160|4k|uhd", "2160p"),
    (r"1440|2k|qhd", "1440p"),
    (r"1080|fhd|fullhd|full.hd", "1080p"),
    (r"720|hd(?!r)", "720p"),
    (r"480|sd", "480p"),
    (r"360", "360p"),
    (r"240", "240p"),
    (r"144", "144p"),
]

VIDEO_EXTENSIONS = {
    "mp4": "mp4",
    "webm": "webm",
    "ogg": "ogg",
    "ogv": "ogg",
    "m3u8": "hls",
    "mpd": "dash",
    "avi": "avi",
    "mov": "mov",
    "mkv": "mkv",
    "flv": "flv",
    "wmv": "wmv",
    "ts": "ts",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
}


def detect_quality(url: str, attrs: dict = None) -> str:
    """Detect video quality from URL or attributes"""
    attrs = attrs or {}
    search_text = f"{url} {attrs.get('label', '')} {attrs.get('res', '')} {attrs.get('size', '')}".lower()

    for pattern, quality in QUALITY_PATTERNS:
        if re.search(pattern, search_text):
            return quality

    # Check width/height
    width = attrs.get("width") or attrs.get("data-width", "")
    try:
        w = int(str(width).replace("px", ""))
        if w >= 3840:
            return "2160p"
        elif w >= 2560:
            return "1440p"
        elif w >= 1920:
            return "1080p"
        elif w >= 1280:
            return "720p"
        elif w >= 854:
            return "480p"
        elif w >= 640:
            return "360p"
    except (ValueError, TypeError):
        pass

    return "Unknown"


def get_format(url: str) -> str:
    """Get video format from URL"""
    path = urlparse(url).path.lower()
    for ext, fmt in VIDEO_EXTENSIONS.items():
        if path.endswith(f".{ext}") or f".{ext}?" in path or f"/{ext}/" in path:
            return fmt
    # Check query params
    if "m3u8" in url.lower():
        return "hls"
    if ".mpd" in url.lower():
        return "dash"
    return "mp4"


def make_absolute(url: str, base_url: str) -> str:
    """Convert relative URL to absolute"""
    if url.startswith("//"):
        scheme = urlparse(base_url).scheme
        return f"{scheme}:{url}"
    if url.startswith("http"):
        return url
    return urljoin(base_url, url)


class VideoExtractor:
    """Multi-strategy video URL extractor"""

    def __init__(self, url: str, html: str, timeout: int = 30):
        self.url = url
        self.html = html
        self.soup = BeautifulSoup(html, "html.parser")
        self.timeout = timeout
        self.found_urls: dict[str, dict] = {}  # url -> metadata

    def _add_video(self, url: str, quality: str = None, fmt: str = None,
                   size: str = None, source: str = None):
        """Add a video URL to the collection, deduplicating"""
        if not url or len(url) < 2:
            return
        # Make relative URLs absolute before validation
        url = make_absolute(url, self.url)
        # Basic URL sanity check after normalisation
        if not url.startswith(("http://", "https://")):
            return
        if len(url) < 10:
            return

        if url not in self.found_urls:
            self.found_urls[url] = {
                "url": url,
                "quality": quality or detect_quality(url),
                "format": fmt or get_format(url),
                "size": size or "",
                "source": source or "unknown",
            }

    def extract_html5_video_tags(self):
        """Extract from <video> and <source> tags"""
        # Direct <video src="...">
        for tag in self.soup.find_all("video"):
            src = tag.get("src", "")
            if src:
                self._add_video(
                    src,
                    quality=detect_quality(src, dict(tag.attrs)),
                    source="html5_video",
                )
            # Poster as thumbnail hint (not video)
            for source in tag.find_all("source"):
                src = source.get("src", "")
                if src:
                    attrs = dict(source.attrs)
                    self._add_video(
                        src,
                        quality=detect_quality(src, attrs),
                        fmt=source.get("type", "").replace("video/", "") or None,
                        source="html5_source",
                    )

    def extract_og_meta(self):
        """Extract Open Graph video metadata"""
        og_tags = {
            "og:video": None,
            "og:video:url": None,
            "og:video:secure_url": None,
            "twitter:player:stream": None,
            "twitter:card": None,
        }

        for meta in self.soup.find_all("meta"):
            prop = meta.get("property", "") or meta.get("name", "")
            content = meta.get("content", "")
            if prop in og_tags and content:
                og_tags[prop] = content

        for key in ["og:video:secure_url", "og:video:url", "og:video", "twitter:player:stream"]:
            if og_tags.get(key):
                self._add_video(og_tags[key], source=key.replace(":", "_"))

    def extract_json_ld(self):
        """Extract from JSON-LD VideoObject schemas"""
        for script in self.soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string or "")
                self._process_json_ld(data)
            except (json.JSONDecodeError, AttributeError):
                continue

    def _process_json_ld(self, data):
        """Recursively process JSON-LD data"""
        if isinstance(data, list):
            for item in data:
                self._process_json_ld(item)
            return

        if not isinstance(data, dict):
            return

        graph = data.get("@graph", [])
        if graph:
            for item in graph:
                self._process_json_ld(item)

        schema_type = data.get("@type", "")
        if isinstance(schema_type, list):
            schema_type = " ".join(schema_type)

        if "Video" in schema_type or "VideoObject" in schema_type:
            content_url = data.get("contentUrl", "")
            embed_url = data.get("embedUrl", "")
            if content_url:
                self._add_video(content_url, source="json_ld_contentUrl")
            if embed_url:
                self._add_video(embed_url, source="json_ld_embedUrl")

            # encoding array
            for encoding in data.get("encoding", []):
                if isinstance(encoding, dict):
                    enc_url = encoding.get("contentUrl", "")
                    if enc_url:
                        quality = encoding.get("videoFrameSize", "") or encoding.get("height", "")
                        self._add_video(enc_url, quality=str(quality) if quality else None,
                                       source="json_ld_encoding")

    def extract_from_scripts(self):
        """Extract video URLs embedded in JavaScript"""
        video_url_pattern = re.compile(
            r"""(?:["'`])(https?://[^"'`\s]+\.(?:mp4|webm|m3u8|mpd|ogg|ogv|ts)(?:[^"'`\s]*))(?:["'`])""",
            re.IGNORECASE,
        )
        manifest_patterns = [
            re.compile(r"""(?:["'`])(https?://[^"'`\s]*(?:manifest|playlist)[^"'`\s]*\.(?:m3u8|mpd))(?:["'`])""", re.IGNORECASE),
            re.compile(r'(?:contentUrl|videoUrl|streamUrl|hlsUrl|dashUrl|mp4Url|source)["\s]*:\s*["\'](https?://[^"\']+)["\']', re.IGNORECASE),
        ]

        for script in self.soup.find_all("script"):
            content = script.string or ""
            if not content:
                continue

            for match in video_url_pattern.finditer(content):
                self._add_video(match.group(1), source="script_pattern")

            for pattern in manifest_patterns:
                for match in pattern.finditer(content):
                    url = match.group(1)
                    self._add_video(url, source="script_manifest")

    def extract_data_attributes(self):
        """Extract video URLs from data-* attributes"""
        video_data_attrs = [
            "data-src", "data-video", "data-url", "data-file",
            "data-mp4", "data-webm", "data-stream", "data-hls",
            "data-dash", "data-source", "data-video-url",
        ]

        for tag in self.soup.find_all(True):
            for attr in video_data_attrs:
                value = tag.get(attr, "")
                if value and any(ext in value.lower() for ext in VIDEO_EXTENSIONS):
                    self._add_video(value, source=f"data_attr_{attr}")

            # data-setup JSON (JW Player, Video.js)
            data_setup = tag.get("data-setup", "") or tag.get("data-jwsettings", "")
            if data_setup:
                try:
                    setup = json.loads(data_setup)
                    sources = setup.get("sources", setup.get("playlist", [{}]))
                    if isinstance(sources, list):
                        for s in sources:
                            if isinstance(s, dict):
                                src = s.get("file", s.get("src", ""))
                                if src:
                                    self._add_video(src, source="data_setup")
                except (json.JSONDecodeError, TypeError):
                    pass

    def extract_iframe_embeds(self):
        """Extract video URLs from common embed iframes"""
        for iframe in self.soup.find_all("iframe"):
            src = iframe.get("src", "")
            if not src:
                continue
            # Known video embed patterns
            if any(domain in src for domain in [
                "youtube.com/embed", "youtu.be",
                "vimeo.com/video", "dailymotion.com/embed",
                "player.twitch.tv",
            ]):
                self._add_video(src, fmt="embed", source="iframe_embed")

    def get_page_metadata(self) -> dict:
        """Extract page title and thumbnail"""
        title = ""
        thumbnail = ""

        # Title: og:title > twitter:title > <title>
        for meta in self.soup.find_all("meta"):
            prop = meta.get("property", "") or meta.get("name", "")
            content = meta.get("content", "")
            if prop in ("og:title", "twitter:title") and content:
                title = content
                break

        if not title:
            title_tag = self.soup.find("title")
            if title_tag:
                title = title_tag.get_text(strip=True)

        # Thumbnail: og:image > twitter:image > video poster
        for meta in self.soup.find_all("meta"):
            prop = meta.get("property", "") or meta.get("name", "")
            content = meta.get("content", "")
            if prop in ("og:image", "twitter:image") and content:
                thumbnail = make_absolute(content, self.url)
                break

        if not thumbnail:
            video_tag = self.soup.find("video")
            if video_tag:
                poster = video_tag.get("poster", "")
                if poster:
                    thumbnail = make_absolute(poster, self.url)

        return {"title": title, "thumbnail": thumbnail}

    def run(self) -> dict:
        """Run all extraction strategies"""
        self.extract_html5_video_tags()
        self.extract_og_meta()
        self.extract_json_ld()
        self.extract_from_scripts()
        self.extract_data_attributes()
        self.extract_iframe_embeds()

        metadata = self.get_page_metadata()
        videos = list(self.found_urls.values())

        # Sort: prefer higher quality, prefer mp4 over HLS
        quality_order = {"2160p": 0, "1440p": 1, "1080p": 2, "720p": 3,
                        "480p": 4, "360p": 5, "240p": 6, "144p": 7, "Unknown": 8}
        format_order = {"mp4": 0, "webm": 1, "hls": 2, "dash": 3, "ogg": 4, "embed": 5}

        videos.sort(key=lambda v: (
            quality_order.get(v["quality"], 9),
            format_order.get(v["format"], 9),
        ))

        return {
            "title": metadata["title"],
            "thumbnail": metadata["thumbnail"],
            "videos": videos,
            "url": self.url,
        }


async def fetch_with_httpx(url: str, timeout: int = 30) -> Optional[str]:
    """Fetch page HTML using httpx"""
    async with httpx.AsyncClient(
        headers=HEADERS,
        follow_redirects=True,
        timeout=timeout,
        verify=False,
    ) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.text


async def fetch_with_playwright(url: str, timeout: int = 30000) -> Optional[str]:
    """Fetch page HTML using Playwright for JS-heavy pages"""
    try:
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage"],
            )
            context = await browser.new_context(
                user_agent=HEADERS["User-Agent"],
                viewport={"width": 1280, "height": 720},
            )
            page = await context.new_page()

            # Intercept and log network requests for video URLs
            video_urls = []

            async def handle_request(request):
                url_lower = request.url.lower()
                if any(ext in url_lower for ext in [".mp4", ".webm", ".m3u8", ".mpd"]):
                    video_urls.append(request.url)

            page.on("request", handle_request)

            await page.goto(url, wait_until="networkidle", timeout=timeout)
            # Wait a bit more for lazy-loaded content
            await page.wait_for_timeout(2000)

            html = await page.content()
            await browser.close()

            # Inject network-intercepted URLs as a script tag
            if video_urls:
                injection = f"""
                <script id="vl-intercepted" type="application/json">
                {json.dumps(video_urls)}
                </script>
                """
                html = html + injection

            return html
    except Exception as e:
        logger.error(f"Playwright fetch failed: {e}")
        return None


async def extract_videos(url: str, use_playwright: bool = True) -> dict:
    """
    Main extraction function.
    Handles direct video URLs, then tries httpx, then Playwright fallback.
    """
    from urllib.parse import urlparse as _urlparse
    _parsed = _urlparse(url)
    _path_lower = _parsed.path.lower()

    # Direct video file URL: return it immediately
    _direct_formats = {
        ".mp4": "mp4", ".webm": "webm", ".ogg": "ogg", ".ogv": "ogg",
        ".m3u8": "hls", ".mpd": "dash", ".avi": "avi", ".mov": "mov",
        ".mkv": "mkv", ".flv": "flv", ".wmv": "wmv", ".ts": "ts",
    }
    for _ext, _fmt in _direct_formats.items():
        if _path_lower.endswith(_ext):
            _filename = _parsed.path.split("/")[-1]
            logger.info(f"Direct video URL detected: {url}")
            return {
                "title": _filename,
                "thumbnail": "",
                "videos": [{
                    "url": url,
                    "quality": detect_quality(url),
                    "format": _fmt,
                    "size": "",
                    "source": "direct_url",
                }],
                "url": url,
            }

    html = None

    # Always try httpx first (faster)
    try:
        html = await fetch_with_httpx(url)
    except Exception as e:
        logger.warning(f"httpx fetch failed for {url}: {e}")

    if not html:
        return {"error": "Failed to fetch page", "title": "", "thumbnail": "", "videos": [], "url": url}

    extractor = VideoExtractor(url, html)
    result = extractor.run()

    # If no videos found and playwright enabled, try headless browser
    if not result["videos"] and use_playwright:
        logger.info(f"No videos found with httpx, trying Playwright for {url}")
        try:
            pw_html = await fetch_with_playwright(url)
            if pw_html:
                extractor2 = VideoExtractor(url, pw_html)
                result2 = extractor2.run()
                if result2["videos"]:
                    result = result2
                    if not result["title"]:
                        result["title"] = result2["title"]
                    if not result["thumbnail"]:
                        result["thumbnail"] = result2["thumbnail"]
        except Exception as e:
            logger.error(f"Playwright extraction failed: {e}")

    return result


async def extract_videos_smart(url: str, use_playwright: bool = True) -> dict:
    """
    Smart extraction: uses yt-dlp for supported sites (YouTube, Instagram etc),
    falls back to HTML extractor for everything else.
    """
    from services.ytdlp_extractor import should_use_ytdlp, extract_with_ytdlp

    if should_use_ytdlp(url):
        logger.info(f"Using yt-dlp for: {url}")
        return await extract_with_ytdlp(url)

    # Fall back to standard HTML extractor
    return await extract_videos(url, use_playwright=use_playwright)
