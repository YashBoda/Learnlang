import json
import wave
from pathlib import Path
from typing import Any

from app.config import settings
from app.services.language_service import LanguageService
from app.services.mapping_service import MappingService
from app.services.media_service import MediaService
from app.services.romanization_service import RomanizationService
from app.services.transcription_service import TranscriptionService
from app.services.translation_service import TranslationService


def get_translation(url: str) -> tuple[Path, dict[str, Any]]:
    media_service = MediaService()
    video_path, _, shortcode = media_service.download_reel(url)
    audio_path = settings.audio_storage_path / shortcode / "audio.wav"
    media_service.extract_audio(video_path, audio_path)

    language_service = LanguageService()
    language_code = language_service.detect(audio_path)
    local_text = TranscriptionService().transcribe(audio_path, language_code)
    romanized_text = RomanizationService().romanize(local_text, language_code)
    english_text = TranslationService().translate(local_text, language_code)
    alignments = MappingService().align(local_text, english_text)

    with wave.open(str(audio_path), "rb") as audio_file:
        frame_rate = audio_file.getframerate()
        if frame_rate <= 0:
            raise ValueError(f"Invalid WAV sample rate: {frame_rate}")
        duration = audio_file.getnframes() / frame_rate
    if duration <= 0:
        raise ValueError(f"Audio file contains no samples: {audio_path}")

    translated_json = {
        "video": {
            "language": language_service.get_language_name(language_code),
            "duration": duration,
        },
        "segments": [
            {
                "start": 0.0,
                "end": duration,
                "local": {
                    "script": local_text,
                    "romanized": romanized_text,
                },
                "english": english_text,
                "words": [],
                "mapping": alignments,
            }
        ],
    }

    response_path = settings.llm_outputs_path / shortcode / "response.json"
    response_path.parent.mkdir(parents=True, exist_ok=True)
    response_path.write_text(
        json.dumps(translated_json, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return response_path, translated_json
