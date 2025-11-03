# Weather API (Python FastAPI + Redis Cache)

Backend-focused sample that proxies a 3rd-party weather provider (Visual Crossing) and caches responses in Redis.

## Features
- FastAPI async backend
- Redis cache with TTL (default 12h)
- Rate limiting with `slowapi` (configurable via `RATE_LIMIT`)
- Environment variables via `.env`
- Docker & docker-compose (Redis included)
- Minimal HTML page to test the API
- Tests with `pytest` and `respx`

## Endpoints
- `GET /healthz` — liveness
- `GET /weather?city=Ottawa&unit=metric` — returns cached or upstream data. 
  - Units: `metric` (°C) or `us` (°F)
  - Adds header `X-Cache: HIT|MISS`

## Quickstart (local)
1. Create a `.env` from `.env.example` and fill values:
   ```env
   VC_API_KEY=your_visual_crossing_api_key
   REDIS_URL=redis://localhost:6379/0
   RATE_LIMIT=60/minute
   CACHE_TTL=43200
   ```
2. Start Redis (e.g., `docker run -p 6379:6379 redis:7-alpine`) or use docker-compose below.
3. Install deps & run:
   ```bash
   python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
4. Open http://localhost:8000 to try the tiny UI.

## Docker Compose
```bash
cp .env.example .env  # fill your key and settings
docker compose up --build
```

## Tests
```bash
pytest -q
```

## Notes
- Visual Crossing docs: use the *Timeline* endpoint with `include=current`.
- Cache key format: `weather:<city lowercase>:<unit>`
- On upstream failure, API responds `502` with a friendly message.
