import re
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_registered_user
from app.database import get_db
from app.models.review import Review, ReviewType
from app.models.user import User
from app.models.user_video import UserVideo
from app.models.video import Video
from app.schemas.review import CreateReviewRequest, ReviewResponse


router = APIRouter(
    prefix="/reviews",
    tags=["reviews"],
)


def _create_review(
    db: Session,
    user: User,
    review_type: ReviewType,
    video_id: UUID | None,
    comment: str | None,
) -> ReviewResponse:
    review = Review(
        user_id=user.id,
        review_type=review_type,
        video_id=video_id,
        comment=comment,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return ReviewResponse(
        id=review.id,
        review_type=review.review_type,
        video_id=review.video_id,
        comment=review.comment,
        created_at=review.created_at,
    )


@router.post("/app", status_code=201, response_model=ReviewResponse)
def create_app_review(
    request: CreateReviewRequest,
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ReviewResponse:
    return _create_review(
        db,
        user,
        ReviewType.APP,
        video_id=None,
        comment=request.comment,
    )


@router.post("/reels/{shortcode}", status_code=201, response_model=ReviewResponse)
def create_reel_review(
    shortcode: str,
    request: CreateReviewRequest,
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ReviewResponse:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "invalid_reel_shortcode",
                "message": "Invalid reel shortcode.",
            },
        )

    video = db.scalar(
        select(Video)
        .join(UserVideo, UserVideo.video_id == Video.id)
        .where(
            UserVideo.user_id == user.id,
            Video.shortcode == shortcode,
            Video.is_stored.is_(True),
            Video.is_processed.is_(True),
        )
    )
    if video is None:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "reel_not_processed",
                "message": "This reel has not been processed for the authenticated user.",
            },
        )

    return _create_review(
        db,
        user,
        ReviewType.VIDEO,
        video_id=video.id,
        comment=request.comment,
    )
