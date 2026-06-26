"""URL validation and sanitization"""
import re
from urllib.parse import urlparse
from core.config import settings


BLOCKED_DOMAINS = {
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "::1",
    "10.0.0.0",
    "192.168.0.0",
    "172.16.0.0",
}

ALLOWED_SCHEMES = {"http", "https"}


def validate_url(url: str) -> tuple[bool, str]:
    """
    Validate a URL for safety and format.
    Returns (is_valid, error_message)
    """
    if not url:
        return False, "URL cannot be empty"

    if len(url) > settings.MAX_URL_LENGTH:
        return False, f"URL too long (max {settings.MAX_URL_LENGTH} characters)"

    try:
        parsed = urlparse(url)
    except Exception:
        return False, "Invalid URL format"

    if parsed.scheme not in ALLOWED_SCHEMES:
        return False, f"URL must use http or https scheme"

    if not parsed.netloc:
        return False, "URL must have a valid domain"

    # SSRF protection - block internal/private IPs
    hostname = parsed.hostname or ""
    if hostname in BLOCKED_DOMAINS:
        return False, "URL points to a blocked address"

    # Block IP ranges
    ip_pattern = re.compile(
        r"^(10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.|127\.|0\.0\.0\.0|::1)"
    )
    if ip_pattern.match(hostname):
        return False, "URL points to a private/internal address"

    return True, ""


def normalize_url(url: str) -> str:
    """Normalize URL for consistent caching"""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url
