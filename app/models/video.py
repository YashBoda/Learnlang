import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String, false, func, true
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Video(Base):

    __tablename__ = "videos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    shortcode: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    language: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    is_stored: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=true(),
    )

    is_processed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )

    user_links = relationship(
        "UserVideo",
        back_populates="video",
        cascade="all, delete-orphan",
    )

    segments = relationship(
        "TranscriptSegment",
        back_populates="video",
        cascade="all, delete-orphan",
        order_by="TranscriptSegment.segment_index",
    )