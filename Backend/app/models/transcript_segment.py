import uuid

from sqlalchemy import ForeignKey, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TranscriptSegment(Base):

    __tablename__ = "transcript_segments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    video_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("videos.id", ondelete="CASCADE"),
        nullable=False,
    )

    language_id: Mapped[int | None] = mapped_column(
        ForeignKey("languages.id", ondelete="SET NULL"),
    )

    segment_index: Mapped[int] = mapped_column(
        nullable=False,
    )

    start_time: Mapped[float] = mapped_column(
        Numeric(10, 3),
        nullable=False,
    )

    end_time: Mapped[float] = mapped_column(
        Numeric(10, 3),
        nullable=False,
    )

    local_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    english_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    romanized_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    confidence: Mapped[float | None] = mapped_column(
        Numeric(5, 4),
    )

    video = relationship(
        "Video",
        back_populates="segments",
    )

    language = relationship(
        "Language",
    )