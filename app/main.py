from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from starlette.templating import Jinja2Templates

from .api.routes import router as api_router
from .core.config import RATE_LIMIT

limiter = Limiter(key_func=get_remote_address, default_limits=[RATE_LIMIT])

app = FastAPI(title="Weather API (with Redis cache)")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

templates = Jinja2Templates(directory="app/templates")

@app.middleware("http")
async def add_rate_limit(request: Request, call_next):
    # Apply rate limit globally
    endpoint = request.scope.get("endpoint")
    # slowapi works via decorators, but this middleware ensures default limit
    return await limiter.limit(RATE_LIMIT)(call_next)(request)

app.include_router(api_router)

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})
