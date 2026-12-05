
import base64
import binascii
import json
from typing import Annotated, Any

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from clerk_backend_api import (
    AuthenticateRequestOptions,
    RequestState,
    authenticate_request,
)

from app.config import settings
from app.database import get_db
from app.models.user import User

http_bearer = HTTPBearer(auto_error=False)


def _decode_unverified_payload(
    token: str,
) -> tuple[dict[str, Any] | None, str | None]:
    if len(token) > 16_384:
        return None, "Token is too large to decode."

    parts = token.split(".")
    if len(parts) != 3:
        return None, "Token is not a three-part JWT."

    payload_part = parts[1]
    padded_payload = payload_part + "=" * (-len(payload_part) % 4)
    try:
        payload_bytes = base64.urlsafe_b64decode(padded_payload)
        payload = json.loads(payload_bytes)
    except (binascii.Error, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return None, "JWT payload is not valid base64-encoded JSON."

    if not isinstance(payload, dict):
        return None, "JWT payload is not a JSON object."
    return payload, None



def require_auth(
    request: Request,
    _credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(http_bearer)
    ] = None,
) -> RequestState:

    if _credentials is not None:
        decoded_payload, decode_error = _decode_unverified_payload(
            _credentials.credentials
        )
        print(
            json.dumps(
                {
                    "verification": "pending",
                    "decoded_claims_unverified": decoded_payload,
                    "decode_error": decode_error,
                },
                indent=2,
                ensure_ascii=False,
            )
        )

    if not settings.CLERK_SECRET_KEY and not settings.CLERK_JWT_KEY:
        raise HTTPException(
            status_code=503,
            detail="Clerk server-side token verification is not configured.",
        )

    # Verify the token cryptographically without restricting its authorized party.
    state = authenticate_request(
        request,
        AuthenticateRequestOptions(
            secret_key=settings.CLERK_SECRET_KEY,
            jwt_key=settings.CLERK_JWT_KEY,
            accepts_token=["session_token"],
        ),
    )

    if not state.is_signed_in:
        reason = state.reason

        failure_detail = {
            "code": reason.value[0] if reason else "unauthorized",
            "message": (
                state.message
                or "Clerk could not verify the supplied session token."
            ),
        }

        print(json.dumps({
            "verification": "failed",
            "reason": failure_detail,
        }, indent=2))

        raise HTTPException(
            status_code=401,
            detail=failure_detail,
            headers={"WWW-Authenticate": "Bearer"},
        )

    return state


def require_registered_user(
    state: Annotated[RequestState, Depends(require_auth)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    clerk_id = state.payload.get("sub") if state.payload else None
    if not isinstance(clerk_id, str) or not clerk_id:
        raise HTTPException(
            status_code=401,
            detail="Verified Clerk session does not contain a user ID.",
        )

    user = db.scalar(select(User).where(User.clerk_id == clerk_id))
    if user is None:
        raise HTTPException(
            status_code=403,
            detail="User is not registered. Verify the session before processing reels.",
        )
    return user