import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from clerk_backend_api import Clerk, RequestState

from app.auth import require_auth
from app.config import settings
from app.database import get_db
from app.models.user import User


router = APIRouter(
    prefix="/auth",
    tags=["authentication"],
)


@router.post("/register")
@router.get("/verify", include_in_schema=False, deprecated=True)
def register_clerk_user(
    state: Annotated[RequestState, Depends(require_auth)],
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if state.payload is None:
        raise HTTPException(
            status_code=500,
            detail="Clerk verified the token but returned no claims.",
        )

    clerk_id = state.payload.get("sub")
    if not isinstance(clerk_id, str) or not clerk_id:
        raise HTTPException(
            status_code=401,
            detail="Verified Clerk session does not contain a user ID.",
        )

    user = db.scalar(select(User).where(User.clerk_id == clerk_id))
    if user is None:
        if not settings.CLERK_SECRET_KEY:
            raise HTTPException(
                status_code=503,
                detail="CLERK_SECRET_KEY is required to register Clerk users.",
            )

        clerk_user = Clerk(
            bearer_auth=settings.CLERK_SECRET_KEY,
        ).users.get(user_id=clerk_id)
        email_addresses = clerk_user.email_addresses or []
        primary_email_id = clerk_user.primary_email_address_id
        primary_email = next(
            (
                address.email_address
                for address in email_addresses
                if address.id == primary_email_id
            ),
            email_addresses[0].email_address if email_addresses else None,
        )
        user = User(
            clerk_id=clerk_id,
            email=primary_email,
            first_name=clerk_user.first_name,
            last_name=clerk_user.last_name,
        )
        db.add(user)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            user = db.scalar(select(User).where(User.clerk_id == clerk_id))
            if user is None:
                raise

    print(json.dumps(state.payload, indent=2, ensure_ascii=False))
    return {
        "authenticated": True,
        "claims": state.payload,
        "registered": True,
        "user": {
            "id": str(user.id),
            "clerk_id": user.clerk_id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
        },
    }
