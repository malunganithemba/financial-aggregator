from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from app.shared.config import get_settings

settings = get_settings()


api_key_header = APIKeyHeader(name=settings.API_KEY_HEADER, auto_error=False)


# For simplicity, I opted to just used static keys, in future could introduce access tokens
VALID_API_KEYS = {"test_key_12345": {"client": "test_client", "rate_limit": 1000}}


def verify_api_key(api_key: str = Security(api_key_header)) -> dict:
    if not api_key or api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key"
        )
    return VALID_API_KEYS[api_key]
