from pathlib import Path

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):

    DATABASE_URL: str | None = None
    OPENAI_API_KEY: str | None = None
    NGROK_AUTH_TOKEN: str | None = None
    CLERK_SECRET_KEY: str | None = None
    CLERK_JWT_KEY: str | None = None
    LANGSMITH_TRACING: bool = False
    LANGSMITH_API_KEY: str | None = None
    LANGSMITH_ENDPOINT: str | None = None
    LANGSMITH_PROJECT: str = "default"
    LANGSMITH_USER_ID_HASH_KEY: str | None = None
    GEMINI_TEXT_INPUT_USD_PER_MILLION_TOKENS: float | None = Field(
        default=None,
        ge=0,
    )
    GEMINI_AUDIO_INPUT_USD_PER_MILLION_TOKENS: float | None = Field(
        default=None,
        ge=0,
    )
    GEMINI_OUTPUT_USD_PER_MILLION_TOKENS: float | None = Field(
        default=None,
        ge=0,
    )

    VIDEO_STORAGE_PATH: str = "./downloads"
    AUDIO_STORAGE_PATH: str = "./storage/audio"
    LLM_OUTPUTS_PATH: str = "./LLM Outputs"

    VAANI_PYTHON: str = "vaani-env/Scripts/python.exe"
    INDIC_PYTHON: str = "indic-env/Scripts/python.exe"
    XLIT_PYTHON: str = "venv_xlit310/Scripts/python.exe"
    INDIC_TRANS2_PYTHON: str = "IndicTrans2/Scripts/python.exe"

    gemini_api_key_2_2: str | None = Field(
        default=None,
        validation_alias="GEMINI_API_KEY_2_2",
    )

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parents[2]

    @property
    def backend_root(self) -> Path:
        return Path(__file__).resolve().parents[1]

    def resolve_project_path(self, value: str) -> Path:
        path = Path(value)
        if not path.is_absolute():
            path = self.project_root / path
        return path.resolve()

    def resolve_backend_path(self, value: str) -> Path:
        path = Path(value)
        if not path.is_absolute():
            path = self.backend_root / path
        return path.resolve()

    @property
    def video_storage_path(self) -> Path:
        return self.resolve_backend_path(self.VIDEO_STORAGE_PATH)

    @property
    def audio_storage_path(self) -> Path:
        return self.resolve_backend_path(self.AUDIO_STORAGE_PATH)

    @property
    def llm_outputs_path(self) -> Path:
        return self.resolve_backend_path(self.LLM_OUTPUTS_PATH)

    @property
    def vaani_python(self) -> Path:
        return self.resolve_project_path(self.VAANI_PYTHON)

    @property
    def indic_python(self) -> Path:
        return self.resolve_project_path(self.INDIC_PYTHON)

    @property
    def xlit_python(self) -> Path:
        return self.resolve_project_path(self.XLIT_PYTHON)

    @property
    def indic_trans2_python(self) -> Path:
        return self.resolve_project_path(self.INDIC_TRANS2_PYTHON)

    class Config:
        env_file = Path(__file__).resolve().parents[2] / ".env"
        extra = "ignore"


settings = Settings()