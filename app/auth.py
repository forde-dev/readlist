import os

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

_bearer = HTTPBearer()

API_TOKEN = os.getenv("API_TOKEN", "")


async def require_token(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> str:
    if not API_TOKEN or credentials.credentials != API_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing token",
        )
    return credentials.credentials
