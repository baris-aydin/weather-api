import os
from dotenv import load_dotenv

load_dotenv()

VC_API_KEY = os.getenv("VC_API_KEY", "")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
RATE_LIMIT = os.getenv("RATE_LIMIT", "60/minute")
CACHE_TTL = int(os.getenv("CACHE_TTL", "43200"))  # 12 hours by default
