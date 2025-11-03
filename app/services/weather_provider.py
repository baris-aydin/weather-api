import httpx
from ..core.config import VC_API_KEY

class WeatherProviderError(Exception):
    pass

async def fetch_visual_crossing(city: str, unit: str = "metric") -> dict:
    if not VC_API_KEY:
        raise WeatherProviderError("Upstream API key is not configured.")
    unit_group = "metric" if unit.lower() == "metric" else "us"
    # Visual Crossing timeline endpoint
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{city}"
    params = {
        "unitGroup": unit_group,
        "include": "current",
        "key": VC_API_KEY,
        "contentType": "json"
    }
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.get(url, params=params)
        if resp.status_code == 404:
            raise WeatherProviderError("City not found in upstream provider.")
        if resp.status_code >= 400:
            raise WeatherProviderError(f"Upstream error: {resp.status_code} {resp.text[:200]}")
        return resp.json()
