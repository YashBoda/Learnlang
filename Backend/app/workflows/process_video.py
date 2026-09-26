# from sqlalchemy import select
# from sqlalchemy.orm import Session

# from app.models.video import Video
# from app.models.language import Language
# from app.models.transcript_segment import TranscriptSegment

# from app.repositories.video_repository import VideoRepository
# from app.repositories.transcript_repository import TranscriptRepository

from app.services.url_service import URLService
from app.services.get_translation import get_translation
# from app.config import settings

class ProcessVideoWorkflow:

    # def __init__(self, db: Session):
    def __init__(self):

    #     self.db = db

    #     self.video_repo = VideoRepository(db)
    #     self.transcript_repo = TranscriptRepository(db)

        self.url_service = URLService()

    def execute(
        self,
        user_id,
        url: str,
    ):

        # ---------------------------------
        # 1. Validate URL
        # ---------------------------------

        if not self.url_service.validate(url):

            raise ValueError(
                "Unsupported or invalid URL"
            )

        # ---------------------------------
        # 2. Extract source + shortcode
        # ---------------------------------

        source = self.url_service.get_source(url)

        shortcode = self.url_service.get_shortcode(url)

        # ---------------------------------
        # 3. Check DB
        # ---------------------------------

        # existing_video = (
        #     self.video_repo.find_by_source_shortcode(
        #         user_id=user_id,
        #         source=source,
        #         shortcode=shortcode,
        #     )
        # )

        # ---------------------------------
        # 4. Return cached result
        # ---------------------------------

        # if (
        #     existing_video
        #     and existing_video.status == "COMPLETED"
        # ):

        #     return existing_video

        # ---------------------------------
        # 5. Create DB record
        # ---------------------------------
        # existing_video = False
        # if not existing_video:

        #     video = Video(
        #         user_id=user_id,
        #         source=source,
        #         source_url=url,
        #         shortcode=shortcode,
        #         status="PROCESSING",
        #     )

        #     # video = self.video_repo.create(video)

        # else:

        #     video = existing_video

        #     video.status = "PROCESSING"

            # self.video_repo.update(video)

        try:

            # get_translation owns download, audio extraction, LLM analysis,
            # and response JSON storage.
            response_path, translated_json = get_translation(url)

            # video_data = translated_json["video"]
            # language_name = video_data["language"]

            # language = self.db.scalar(
            #     select(Language).where(Language.name == language_name)
            # )

            # video.language_id = language.id if language else None
            # video.duration_seconds = video_data["duration"]

            # ---------------------------------
            # 7. Save translated segments
            # ---------------------------------

            # db_segments = []

            # for segment_index, segment in enumerate(
            #     translated_json["segments"]
            # ):

            #     db_segment = TranscriptSegment(
            #         video_id=video.id,
            #         language_id=video.language_id,
            #         segment_index=segment_index,
            #         start_time=segment["start"],
            #         end_time=segment["end"],
            #         local_text=segment["local"]["script"],
            #         english_text=segment["english"],
            #         romanized_text=segment["local"]["romanized"],
            #     )

            #     db_segments.append(db_segment)

            # self.transcript_repo.create_segments(
            #     db_segments
            # )

            # ---------------------------------
            # 8. Mark completed
            # ---------------------------------

            # video.status = "COMPLETED"

            # self.video_repo.update(video)

            # return video
            return translated_json

        except Exception:

            # video.status = "FAILED"

            # self.video_repo.update(video)

            raise