from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field
import json

from ..core.cache import get_cached, set_cached
from ..services.weather_provider import fetch_visual_crossing, WeatherProviderError

router = APIRouter()

class WeatherResponse(BaseModel):
    city: str
    unit: str = Field(pattern="^(metric|us)$")
    source: str  # cache or upstream
    payload: dict

@router.get("/healthz")
async def healthcheck():
    return {"ok": True}

@router.get("/weather", response_model=WeatherResponse)
async def get_weather(city: str, unit: str = "metric", response: Response = None):
    unit = unit.lower()
    if unit not in ("metric", "us"):
        raise HTTPException(status_code=400, detail="unit must be 'metric' or 'us'")

    cached = await get_cached(city, unit)
    if cached:
        if response is not None:
            response.headers["X-Cache"] = "HIT"
        return WeatherResponse(city=city, unit=unit, source="cache", payload=json.loads(cached))

    try:
        data = await fetch_visual_crossing(city, unit=unit)
    except WeatherProviderError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception:
        raise HTTPException(status_code=502, detail="Unexpected upstream error")

    # Normalize minimal payload of interest
    normalized = {
        "resolvedAddress": data.get("resolvedAddress"),
        "address": data.get("address"),
        "timezone": data.get("timezone"),
        "currentConditions": data.get("currentConditions", {}),
    }

    await set_cached(city, unit, json.dumps(normalized))
    if response is not None:
        response.headers["X-Cache"] = "MISS"
    return WeatherResponse(city=city, unit=unit, source="upstream", payload=normalized)
