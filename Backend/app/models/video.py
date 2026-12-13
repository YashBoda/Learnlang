import uuid

from sqlalchemy import (
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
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

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    source: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    source_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    shortcode: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    language_id: Mapped[int | None] = mapped_column(
        ForeignKey("languages.id", ondelete="SET NULL"),
    )

    duration_seconds: Mapped[float | None] = mapped_column(
        Numeric(10, 3),
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="PENDING",
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="videos",
    )

    language = relationship(
        "Language",
    )

    segments = relationship(
        "TranscriptSegment",
        back_populates="video",
        cascade="all, delete-orphan",
        order_by="TranscriptSegment.segment_index",
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "source",
            "shortcode",
            name="uq_user_source_shortcode",
        ),
    )