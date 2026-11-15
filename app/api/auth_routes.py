import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException

from clerk_backend_api import RequestState

from app.auth import require_auth


router = APIRouter(
    prefix="/auth",
    tags=["authentication"],
)


@router.get("/verify")
def verify_clerk_session(
    state: Annotated[RequestState, Depends(require_auth)],
) -> dict[str, Any]:
    if state.payload is None:
        raise HTTPException(
            status_code=500,
            detail="Clerk verified the token but returned no claims.",
        )
    print(json.dumps(state.payload, indent=2, ensure_ascii=False))
    return {
        "authenticated": True,
        "claims": state.payload,
    }
