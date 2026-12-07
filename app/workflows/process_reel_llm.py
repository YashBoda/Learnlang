import re
from pathlib import Path
from typing import Any, Callable
from uuid import UUID

from app.config import settings
from app.services.llm_translation_service import GeminiTranslationService
from app.services.media_service import MediaService
from app.services.url_service import URLService


MAX_REEL_DURATION_SECONDS = 50


class ReelDurationUnavailableError(RuntimeError):
    pass


class ReelDurationLimitExceededError(ValueError):
    def __init__(self, duration_seconds: float) -> None:
        self.duration_seconds = duration_seconds
        super().__init__(
            f"Reel duration is {duration_seconds:g} seconds; "
            f"the maximum allowed is {MAX_REEL_DURATION_SECONDS} seconds."
        )


def validate_reel_duration(media_service: MediaService, shortcode: str) -> None:
    duration_seconds = media_service.get_reel_duration_seconds(shortcode)
    if duration_seconds is None:
        raise ReelDurationUnavailableError(
            "Could not determine reel duration from its downloaded metadata."
        )
    if duration_seconds > MAX_REEL_DURATION_SECONDS:
        raise ReelDurationLimitExceededError(duration_seconds)


class ProcessReelLLMWorkflow:
    def __init__(self) -> None:
        self.url_service = URLService()
        self.media_service = MediaService()

    def execute(
        self,
        url: str,
        user_id: UUID | str,
        on_downloaded: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        if not self.url_service.validate(url):
            raise ValueError("Unsupported or invalid Instagram URL")

        shortcode = self.url_service.get_shortcode(url)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
            raise ValueError("Invalid Instagram reel shortcode")

        video_path, _, downloaded_shortcode = self.media_service.download_reel(url)
        if downloaded_shortcode != shortcode:
            raise ValueError(
                "Downloaded reel shortcode did not match the requested reel"
            )
        validate_reel_duration(self.media_service, shortcode)
        if on_downloaded is not None:
            on_downloaded(shortcode)

        audio_path = settings.video_storage_path / shortcode / "audio.wav"
        self.media_service.extract_audio(Path(video_path), audio_path)
        llm_service = GeminiTranslationService()
        return llm_service.translate_audio(audio_path, shortcode, user_id)
