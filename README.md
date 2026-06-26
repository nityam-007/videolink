# VideoLink 🎬

> Extract direct video download links from any webpage — MP4, WebM, HLS, DASH and more.

![VideoLink Screenshot](https://via.placeholder.com/800x400/1a1a2e/a78bfa?text=VideoLink)

## Features

- **Multi-strategy extraction** — HTML5 video tags, Open Graph metadata, JSON-LD VideoObject, JavaScript-embedded URLs, HLS/DASH manifests
- **Glassmorphism dark UI** — Beautiful Next.js 15 frontend with skeleton loading and video preview modal
- **Production-ready backend** — FastAPI with async PostgreSQL, Redis caching, rate limiting
- **Playwright fallback** — Headless Chromium for JS-rendered pages
- **Docker support** — One-command deployment with Docker Compose

## Tech Stack

| Layer    | Technology                           |
|----------|--------------------------------------|
| Frontend | Next.js 15, TypeScript, TailwindCSS  |
| Backend  | FastAPI, Python 3.12                 |
| Database | PostgreSQL 16                        |
| Cache    | Redis 7                              |
| Scraping | BeautifulSoup4 + Playwright          |

## Quick Start

### Docker (Recommended)

```bash
# Clone the repo
git clone https://github.com/yourusername/videolink.git
cd videolink

# Copy and configure environment
cp .env.example .env
# Edit .env with your values

# Start all services
docker compose up -d

# View logs
docker compose logs -f
```

Frontend: http://localhost:3000  
API docs: http://localhost:8000/docs

### Local Development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
playwright install chromium

# Start PostgreSQL and Redis first, then:
uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API Reference

### POST /api/extract

Extract videos from a webpage.

```bash
curl -X POST http://localhost:8000/api/extract \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/video-page"}'
```

**Response:**
```json
{
  "title": "My Awesome Video",
  "thumbnail": "https://example.com/thumb.jpg",
  "videos": [
    {
      "quality": "1080p",
      "format": "mp4",
      "size": "",
      "url": "https://cdn.example.com/video-1080.mp4"
    },
    {
      "quality": "720p",
      "format": "hls",
      "size": "",
      "url": "https://cdn.example.com/playlist.m3u8"
    }
  ],
  "cached": false,
  "url": "https://example.com/video-page"
}
```

### GET /api/history

Get recent search history for the current IP.

### DELETE /api/history/{id}

Remove a history item.

### GET /api/stats

Global extraction statistics.

## Extraction Strategies

VideoLink uses these strategies in order:

1. `<video src="...">` HTML5 video tags
2. `<source src="...">` source tags inside video elements
3. `og:video` Open Graph metadata
4. `twitter:player:stream` Twitter card streams
5. JSON-LD `VideoObject` schema (contentUrl, embedUrl, encoding)
6. JavaScript-embedded `.mp4`, `.webm`, `.m3u8`, `.mpd` URLs
7. `data-src`, `data-video`, `data-setup` attribute scanning
8. Network request interception via Playwright (fallback)

## Configuration

| Variable              | Default                       | Description                    |
|-----------------------|-------------------------------|--------------------------------|
| `DATABASE_URL`        | postgresql+asyncpg://...      | PostgreSQL connection string   |
| `REDIS_URL`           | redis://localhost:6379        | Redis connection string        |
| `SECRET_KEY`          | (required)                    | App secret key                 |
| `RATE_LIMIT_REQUESTS` | 20                            | Requests per window            |
| `RATE_LIMIT_WINDOW`   | 60                            | Window size in seconds         |
| `USE_PLAYWRIGHT`      | true                          | Enable Playwright fallback     |
| `CACHE_TTL`           | 3600                          | Cache TTL in seconds           |

## Running Tests

```bash
cd backend
pytest tests/ -v
```

## Project Structure

```
videolink/
├── backend/
│   ├── api/
│   │   └── routes.py          # FastAPI endpoints
│   ├── core/
│   │   ├── config.py          # Settings
│   │   ├── rate_limiter.py    # Redis rate limiting
│   │   └── validators.py      # URL validation + SSRF protection
│   ├── db/
│   │   ├── database.py        # SQLAlchemy models
│   │   └── redis_client.py    # Redis client
│   ├── services/
│   │   ├── extractor.py       # Video extraction engine
│   │   └── cache.py           # Caching service
│   ├── tests/
│   │   └── test_extractor.py  # Unit tests
│   ├── main.py                # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app/
│   │   ├── layout.tsx         # Root layout
│   │   ├── page.tsx           # Homepage
│   │   └── globals.css        # Global styles + glassmorphism
│   ├── components/
│   │   ├── shared/
│   │   │   ├── UrlInput.tsx
│   │   │   ├── ResultsDisplay.tsx
│   │   │   ├── ResultsSkeleton.tsx
│   │   │   ├── VideoPreviewModal.tsx
│   │   │   └── RecentSearches.tsx
│   │   └── ui/               # Shadcn UI components
│   ├── hooks/
│   │   └── useExtractor.ts
│   ├── lib/
│   │   ├── api.ts
│   │   └── utils.ts
│   ├── types/index.ts
│   └── Dockerfile
├── docker/
│   └── nginx.conf
├── docker-compose.yml
├── docker-compose.dev.yml
└── .env.example
```

## Legal Note

This tool is for extracting videos that you have the right to download. Always respect copyright, terms of service, and applicable laws. VideoLink does not bypass DRM or authentication.

## License

MIT
