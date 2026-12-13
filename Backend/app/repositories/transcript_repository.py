from sqlalchemy.orm import Session

from app.models.transcript_segment import TranscriptSegment


class TranscriptRepository:

    def __init__(self, db: Session):
        self.db = db

    def create_segments(
        self,
        segments: list[TranscriptSegment],
    ):

        self.db.add_all(segments)

        self.db.commit()

        return segments