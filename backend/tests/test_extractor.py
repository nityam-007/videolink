"""Unit tests for VideoLink backend"""
import pytest
from unittest.mock import patch, AsyncMock, MagicMock

from core.validators import validate_url, normalize_url
from services.extractor import VideoExtractor, detect_quality, get_format


# === Validator Tests ===

class TestURLValidator:
    def test_valid_http_url(self):
        valid, msg = validate_url("http://example.com/video")
        assert valid is True
        assert msg == ""

    def test_valid_https_url(self):
        valid, msg = validate_url("https://example.com/video")
        assert valid is True

    def test_empty_url(self):
        valid, msg = validate_url("")
        assert valid is False
        assert "empty" in msg.lower()

    def test_localhost_blocked(self):
        valid, msg = validate_url("http://localhost/video")
        assert valid is False

    def test_private_ip_blocked(self):
        valid, msg = validate_url("http://192.168.1.1/video")
        assert valid is False

    def test_ftp_scheme_blocked(self):
        valid, msg = validate_url("ftp://example.com/video")
        assert valid is False

    def test_no_scheme(self):
        valid, msg = validate_url("example.com/video")
        assert valid is False

    def test_url_too_long(self):
        long_url = "https://example.com/" + "a" * 3000
        valid, msg = validate_url(long_url)
        assert valid is False

    def test_127_blocked(self):
        valid, msg = validate_url("http://127.0.0.1/admin")
        assert valid is False


class TestNormalizeURL:
    def test_adds_https(self):
        assert normalize_url("example.com") == "https://example.com"

    def test_strips_whitespace(self):
        assert normalize_url("  https://example.com  ") == "https://example.com"

    def test_preserves_https(self):
        url = "https://example.com/path?q=1"
        assert normalize_url(url) == url


# === Extractor Tests ===

SAMPLE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Test Video Page</title>
    <meta property="og:title" content="My Video" />
    <meta property="og:image" content="https://example.com/thumb.jpg" />
    <meta property="og:video" content="https://example.com/video.mp4" />
    <meta property="twitter:player:stream" content="https://example.com/stream.m3u8" />
</head>
<body>
    <video src="https://example.com/direct.mp4" poster="https://example.com/poster.jpg">
        <source src="https://example.com/1080p.mp4" type="video/mp4" />
        <source src="https://example.com/720p.webm" type="video/webm" />
    </video>
    <script type="application/ld+json">
    {
        "@type": "VideoObject",
        "name": "Test Video",
        "contentUrl": "https://example.com/jsonld.mp4",
        "thumbnailUrl": "https://example.com/thumb.jpg"
    }
    </script>
</body>
</html>
"""


class TestVideoExtractor:
    def setup_method(self):
        self.extractor = VideoExtractor("https://example.com", SAMPLE_HTML)

    def test_extracts_og_video(self):
        self.extractor.extract_og_meta()
        assert "https://example.com/video.mp4" in self.extractor.found_urls

    def test_extracts_twitter_stream(self):
        self.extractor.extract_og_meta()
        assert "https://example.com/stream.m3u8" in self.extractor.found_urls

    def test_extracts_html5_video(self):
        self.extractor.extract_html5_video_tags()
        assert "https://example.com/direct.mp4" in self.extractor.found_urls

    def test_extracts_source_tags(self):
        self.extractor.extract_html5_video_tags()
        assert "https://example.com/1080p.mp4" in self.extractor.found_urls
        assert "https://example.com/720p.webm" in self.extractor.found_urls

    def test_extracts_json_ld(self):
        self.extractor.extract_json_ld()
        assert "https://example.com/jsonld.mp4" in self.extractor.found_urls

    def test_full_run_deduplicates(self):
        result = self.extractor.run()
        urls = [v["url"] for v in result["videos"]]
        assert len(urls) == len(set(urls))

    def test_metadata_extraction(self):
        result = self.extractor.run()
        assert result["title"] == "My Video"
        assert result["thumbnail"] == "https://example.com/thumb.jpg"

    def test_quality_detection(self):
        assert detect_quality("https://cdn.example.com/1080p.mp4") == "1080p"
        assert detect_quality("https://cdn.example.com/720p-video.mp4") == "720p"
        assert detect_quality("https://cdn.example.com/video_4k.mp4") == "2160p"
        assert detect_quality("https://cdn.example.com/hd-video.mp4") == "720p"

    def test_format_detection(self):
        assert get_format("https://example.com/video.mp4") == "mp4"
        assert get_format("https://example.com/video.webm") == "webm"
        assert get_format("https://example.com/playlist.m3u8") == "hls"
        assert get_format("https://example.com/manifest.mpd") == "dash"

    def test_relative_url_not_added(self):
        html = '<video src="/relative/path.mp4"></video>'
        ext = VideoExtractor("https://example.com", html)
        ext.extract_html5_video_tags()
        # Should be made absolute
        assert "https://example.com/relative/path.mp4" in ext.found_urls


SCRIPT_HTML = """
<html><body>
<script>
var player = {
    sources: [
        {"src": "https://cdn.example.com/video-1080.mp4", "type": "video/mp4"},
        {"src": "https://cdn.example.com/playlist.m3u8", "type": "application/x-mpegURL"}
    ]
};
var videoUrl = "https://stream.example.com/content.webm";
</script>
</body></html>
"""


class TestScriptExtraction:
    def test_extracts_from_js(self):
        ext = VideoExtractor("https://example.com", SCRIPT_HTML)
        ext.extract_from_scripts()
        found = set(ext.found_urls.keys())
        assert "https://cdn.example.com/video-1080.mp4" in found
        assert "https://cdn.example.com/playlist.m3u8" in found
        assert "https://stream.example.com/content.webm" in found


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
