from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.review import ReviewType


class CreateReviewRequest(BaseModel):
    comment: str | None = None


class ReviewResponse(BaseModel):
    id: UUID
    review_type: ReviewType
    video_id: UUID | None
    comment: str | None
    created_at: datetime
