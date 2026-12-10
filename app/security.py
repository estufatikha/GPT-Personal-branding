import hashlib
import secrets
from fastapi import Header, HTTPException
from .config import settings

def require_api_key(x_api_key: str = Header(default="", alias="X-API-Key")) -> str:
    if not secrets.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(status_code=401, detail="Invalid API key")
    return hashlib.sha256(x_api_key.encode()).hexdigest()
