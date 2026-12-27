import os
import asyncio
from fastapi import HTTPException  # type: ignore[import-not-found]
from google.auth.transport import requests as google_requests  # type: ignore[import-not-found]
from google.oauth2 import id_token as google_id_token  # type: ignore[import-not-found]

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
_transport = google_requests.Request()


def _verify_sync(token: str) -> dict:
    try:
        claims = google_id_token.verify_oauth2_token(
            token, _transport, GOOGLE_CLIENT_ID
        )
    except ValueError:
        raise HTTPException(status_code=401, detail="Google token verification failed")

    if not claims.get("email_verified"):
        raise HTTPException(status_code=401, detail="Google email not verified")

    return claims


async def verify_google_id_token(token: str) -> dict:
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=503, detail="Google sign-in not configured")
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, _verify_sync, token)