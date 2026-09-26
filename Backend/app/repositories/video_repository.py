from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.video import Video


class VideoRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_source_shortcode(
        self,
        user_id: UUID,
        source: str,
        shortcode: str,
    ):

        stmt = select(Video).where(
            Video.user_id == user_id,
            Video.source == source,
            Video.shortcode == shortcode,
        )

        return self.db.scalar(stmt)

    def create(self, video: Video):

        self.db.add(video)
        self.db.commit()
        self.db.refresh(video)

        return video

    def update(self, video: Video):

        self.db.commit()
        self.db.refresh(video)

        return video