import os
from fastapi import Header, HTTPException
from dotenv import load_dotenv

load_dotenv()

# Read API keys from .env
# Example: ALLOWED_API_KEYS=key1,key2,key3
API_KEYS = os.getenv("ALLOWED_API_KEYS", "")

# Convert to set
VALID_API_KEYS = set([key.strip() for key in API_KEYS.split(",") if key])


def verify_api_key(x_api_key: str = Header(None)):
    """
    Validate API Key from request header:
    Header: x-api-key: your_key
    """

    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="API Key missing"
        )

    if x_api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )

    return x_api_key
