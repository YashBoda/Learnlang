from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.video import Video


class VideoRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_shortcode(self, shortcode: str) -> Video | None:
        stmt = select(Video).where(Video.shortcode == shortcode)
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