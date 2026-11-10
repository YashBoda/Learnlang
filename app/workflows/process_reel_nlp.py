from pathlib import Path
from typing import Any

from app.config import settings
from app.services.NLP_approach import main as run_nlp_approach
from app.services.media_service import MediaService
from app.services.url_service import URLService


class ProcessReelNLPWorkflow:
    def __init__(self) -> None:
        self.url_service = URLService()
        self.media_service = MediaService()

    def execute(self, url: str) -> dict[str, Any]:
        if not self.url_service.validate(url):
            raise ValueError("Unsupported or invalid Instagram URL")

        shortcode = self.url_service.get_shortcode(url)
        video_path, _, downloaded_shortcode = self.media_service.download_reel(url)
        if downloaded_shortcode != shortcode:
            raise ValueError(
                "Downloaded reel shortcode did not match the requested reel"
            )

        audio_path = settings.audio_storage_path / shortcode / "audio.wav"
        self.media_service.extract_audio(Path(video_path), audio_path)
        return run_nlp_approach(audio_path)
