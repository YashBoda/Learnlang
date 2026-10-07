from pathlib import Path

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):

    DATABASE_URL: str | None = None
    OPENAI_API_KEY: str | None = None
    NGROK_AUTH_TOKEN: str | None = None

    VIDEO_STORAGE_PATH: str = "./downloads"
    AUDIO_STORAGE_PATH: str = "./storage/audio"

    gemini_api_key_2_2: str | None = Field(
        default=None,
        validation_alias="GEMINI_API_KEY_2_2",
    )

    @property
    def video_storage_path(self) -> Path:
        path = Path(self.VIDEO_STORAGE_PATH)
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[1] / path
        return path.resolve()

    class Config:
        env_file = ".env"


settings = Settings()