from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    
    DATABASE_URL: str | None = None
    OPENAI_API_KEY: str | None = None
    NGROK_AUTH_TOKEN: str | None = None

    VIDEO_STORAGE_PATH: str = "./storage/videos"
    AUDIO_STORAGE_PATH: str = "./storage/audio"

    gemini_api_key_2_2: str | None = Field(
        default=None,
        validation_alias="GEMINI_API_KEY_2_2",
    )

    class Config:
        env_file = ".env"


settings = Settings()