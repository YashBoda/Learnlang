import re
from pathlib import Path
from typing import Any, Callable

from app.config import settings
from app.services.llm_translation_service import GeminiTranslationService
from app.services.media_service import MediaService
from app.services.url_service import URLService


class ProcessReelLLMWorkflow:
    def __init__(self) -> None:
        self.url_service = URLService()
        self.media_service = MediaService()

    def execute(
        self,
        url: str,
        on_downloaded: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        if not self.url_service.validate(url):
            raise ValueError("Unsupported or invalid Instagram URL")

        shortcode = self.url_service.get_shortcode(url)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
            raise ValueError("Invalid Instagram reel shortcode")

        llm_service = GeminiTranslationService()
        video_path, _, downloaded_shortcode = self.media_service.download_reel(url)
        if downloaded_shortcode != shortcode:
            raise ValueError(
                "Downloaded reel shortcode did not match the requested reel"
            )
        if on_downloaded is not None:
            on_downloaded(shortcode)

        audio_path = settings.video_storage_path / shortcode / "audio.wav"
        self.media_service.extract_audio(Path(video_path), audio_path)
        return llm_service.translate_audio(audio_path, shortcode)
