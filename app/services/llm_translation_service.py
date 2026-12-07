import hmac
import json
import logging
import math
import mimetypes
import re
import sys
import time
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from google.genai import types
from langchain_google_genai import ChatGoogleGenerativeAI
from langsmith import Client
from langsmith.utils import LangSmithError

from app.config import settings


logger = logging.getLogger(__name__)
MODEL_NAME = "gemini-3.1-flash-lite"
SHORTCODE_PATTERN = re.compile(r"[A-Za-z0-9_-]+")


PROMPT = """
You are an Indian-language learning assistant. Analyze the provided audio
and return only valid JSON with this exact structure:

{
  "video": {"language": "string", "duration": 0.0},
  "segments": [
    {
      "start": 0.0,
      "end": 0.0,
      "local": {"script": "string", "romanized": "string"},
      "english": "string"
    }
  ],
  "vocabulary": [
    {
      "local": "string",
      "romanized": "string",
      "english": "string"
    }
  ]
}

Identify the spoken language, transcribe speech in its native script,
romanize it, and translate each segment naturally into English.
Use accurate timestamps and total audio duration in seconds.
Ignore silence and non-speech sounds. Do not invent unclear speech.

Create one consolidated vocabulary list containing all unique words
and meaningful expressions from the entire audio. Include each entry
only once, preserving the order of its first occurrence. Do not repeat
vocabulary across segments.

Preserve the exact grammatical form of words as spoken, especially
verbs. Do not convert verbs into dictionary, root, or infinitive forms.
English translations must reflect the original tense, aspect, mood,
person, number, gender, and contextual meaning wherever applicable.

When a local word requires multiple English words to convey its actual
meaning, combine them into a single vocabulary entry. Similarly,
combine multiple local words when they form a meaningful expression
or grammatical unit that cannot be translated accurately word by word.
Avoid splitting expressions in ways that distort their meaning.

Keep genuinely different grammatical forms or contextual meanings as
separate vocabulary entries when necessary, even if their local forms
or English translations are similar.

The top-level "video" field is required for application compatibility
even though the input is audio. Return valid JSON only, without
Markdown, explanations, or additional fields.
"""

class GeminiNotConfiguredError(RuntimeError):
    pass


class GeminiResponseError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _get_langsmith_client(api_key: str) -> Client:
    return Client(
        api_key=api_key,
        api_url=getattr(settings, "LANGSMITH_ENDPOINT", None),
    )


def _langsmith_run_name(
    shortcode: str,
    duration_seconds: int | float | None = None,
    name_suffix: str | None = None,
) -> str:
    duration_prefix = ""
    if (
        isinstance(duration_seconds, (int, float))
        and not isinstance(duration_seconds, bool)
        and math.isfinite(duration_seconds)
        and duration_seconds >= 0
    ):
        total_seconds = int(duration_seconds)
        duration_prefix = (
            f"[{total_seconds // 60:02d}:{total_seconds % 60:02d}] "
        )

    if name_suffix is not None:
        return f"{duration_prefix}{name_suffix}"

    fallback_name = f"{duration_prefix}Gemini audio translation: {shortcode}"
    if not SHORTCODE_PATTERN.fullmatch(shortcode):
        logger.warning(
            "Cannot load reel description for LangSmith run with invalid shortcode."
        )
        return fallback_name

    video_storage_path = settings.video_storage_path.resolve()
    info_path = (
        video_storage_path / shortcode / f"{shortcode}.info.json"
    ).resolve()
    try:
        info_path.relative_to(video_storage_path)
    except ValueError:
        logger.error(
            "Cannot load reel description for LangSmith run; metadata path "
            "escapes video storage."
        )
        return fallback_name

    try:
        info = json.loads(info_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        logger.warning(
            "Reel metadata not found for LangSmith run name (shortcode=%s).",
            shortcode,
        )
        return fallback_name
    except (OSError, json.JSONDecodeError):
        logger.exception(
            "Could not read reel metadata for LangSmith run name "
            "(shortcode=%s).",
            shortcode,
        )
        return fallback_name

    description = info.get("description") if isinstance(info, dict) else None
    if not isinstance(description, str) or not description.strip():
        logger.warning(
            "Reel metadata has no usable description for LangSmith run name "
            "(shortcode=%s).",
            shortcode,
        )
        return fallback_name
    return f"{duration_prefix}{description.strip()[:50]}"


class GeminiTranslationService:
    def __init__(self) -> None:
        api_key = settings.gemini_api_key_2_2
        if not api_key:
            raise GeminiNotConfiguredError(
                "Set GEMINI_API_KEY_2_2 to enable the Gemini translation endpoint."
            )

        self.model = ChatGoogleGenerativeAI(
            model=MODEL_NAME,
            api_key=api_key,
            temperature=0,
        )
        self.client = self.model.client
        if self.client is None:
            raise GeminiNotConfiguredError(
                "The Gemini client could not be initialized."
            )

    def translate_audio(
        self,
        audio_path: Path,
        shortcode: str,
        user_id: UUID | str,
        *,
        langsmith_inputs: dict[str, Any] | None = None,
        langsmith_name_suffix: str | None = None,
        output_directory: Path | None = None,
    ) -> dict[str, Any]:
        audio_path = Path(audio_path)
        if not audio_path.is_file():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        mime_type, _ = mimetypes.guess_type(str(audio_path))
        if mime_type is None or not mime_type.startswith("audio/"):
            raise ValueError(f"Could not determine audio MIME type: {audio_path}")

        audio_bytes = audio_path.read_bytes()

        trace_start_time = datetime.now(timezone.utc)
        call_started_at = time.perf_counter()
        first_token_at: float | None = None
        model_completed_at: float | None = None
        response_text = ""
        received_response = False
        usage_metadata: Any = None
        model_name = MODEL_NAME
        translated_json: dict[str, Any] | None = None
        status = "error"
        error_message: str | None = None

        try:
            for chunk in self.client.models.generate_content_stream(
                model=MODEL_NAME,
                contents=types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(text=PROMPT),
                        types.Part.from_bytes(
                            data=audio_bytes,
                            mime_type=mime_type,
                        ),
                    ],
                ),
                config=types.GenerateContentConfig(temperature=0),
            ):
                received_response = True
                chunk_text = chunk.text
                if chunk_text:
                    if first_token_at is None:
                        first_token_at = time.perf_counter()
                    response_text += chunk_text
                if chunk.usage_metadata is not None:
                    usage_metadata = chunk.usage_metadata
                if chunk.model_version:
                    model_name = chunk.model_version

            model_completed_at = time.perf_counter()
            if not received_response or not response_text:
                raise GeminiResponseError("Gemini returned an empty response.")

            translated_json = self._parse_response(response_text)
            output_root = (
                output_directory
                if output_directory is not None
                else settings.llm_outputs_path
            )
            response_path = output_root / shortcode / "response.json"
            response_path.parent.mkdir(parents=True, exist_ok=True)
            response_path.write_text(
                json.dumps(translated_json, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            status = "success"
            return translated_json
        finally:
            active_exception = sys.exc_info()[1]
            if active_exception is not None:
                status = "error"
                error_message = (
                    f"{type(active_exception).__name__}: {active_exception}"
                )[:1000]
            elapsed_ms = (
                (model_completed_at or time.perf_counter()) - call_started_at
            ) * 1000
            prompt_tokens = self._token_count(
                self._usage_value(usage_metadata, "prompt_token_count")
            )
            tool_input_tokens = self._token_count(
                self._usage_value(usage_metadata, "tool_use_prompt_token_count")
            )
            total_input_tokens = (
                prompt_tokens + (tool_input_tokens or 0)
                if prompt_tokens is not None
                else self._token_count(self._usage_value(usage_metadata, "input_tokens"))
            )
            candidate_tokens = self._token_count(
                self._usage_value(usage_metadata, "candidates_token_count")
            )
            thought_tokens = self._token_count(
                self._usage_value(usage_metadata, "thoughts_token_count")
            )
            output_tokens = (
                candidate_tokens + (thought_tokens or 0)
                if candidate_tokens is not None
                else self._token_count(
                    self._usage_value(usage_metadata, "output_tokens")
                )
            )
            total_tokens = self._token_count(
                self._usage_value(usage_metadata, "total_token_count"),
                self._usage_value(usage_metadata, "total_tokens"),
            )
            if (
                total_tokens is None
                and total_input_tokens is not None
                and output_tokens is not None
            ):
                total_tokens = total_input_tokens + output_tokens

            modality_details = []
            for field_name in (
                "prompt_tokens_details",
                "tool_use_prompt_tokens_details",
            ):
                details = self._usage_value(usage_metadata, field_name)
                if isinstance(details, list):
                    modality_details.extend(details)
            text_input_tokens, audio_input_tokens = self._modality_token_counts(
                modality_details,
                total_input_tokens,
            )
            if total_input_tokens is not None and (
                text_input_tokens is None or audio_input_tokens is None
            ):
                logger.info(
                    "Gemini did not return compatible text/audio token details; "
                    "translation cost is unavailable."
                )

            language = None
            duration_seconds = None
            if translated_json is not None:
                video = translated_json.get("video")
                if isinstance(video, dict):
                    if isinstance(video.get("language"), str):
                        language = video["language"]
                    duration_seconds = video.get("duration")

            estimated_cost_usd = self._estimate_cost(
                text_input_tokens,
                audio_input_tokens,
                output_tokens,
            )
            self._record_trace(
                shortcode=shortcode,
                user_id=user_id,
                start_time=trace_start_time,
                latency_ms=elapsed_ms,
                time_to_first_token_ms=(
                    (first_token_at - call_started_at) * 1000
                    if first_token_at is not None
                    else None
                ),
                total_input_tokens=total_input_tokens,
                duration_seconds=duration_seconds,
                text_input_tokens=text_input_tokens,
                audio_input_tokens=audio_input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                language=language,
                estimated_cost_usd=estimated_cost_usd,
                status=status,
                error_message=error_message,
                model_name=model_name,
                langsmith_inputs=langsmith_inputs,
                langsmith_name_suffix=langsmith_name_suffix,
            )

    @staticmethod
    def _usage_value(usage_metadata: Any, key: str) -> Any:
        if isinstance(usage_metadata, dict):
            return usage_metadata.get(key)
        return getattr(usage_metadata, key, None)

    @staticmethod
    def _token_count(*values: Any) -> int | None:
        for value in values:
            if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                return value
        return None

    @classmethod
    def _modality_token_counts(
        cls,
        details: list[Any],
        total_input_tokens: int | None,
    ) -> tuple[int | None, int | None]:
        tokens_by_modality: dict[str, int] = {}
        for detail in details:
            modality = cls._usage_value(detail, "modality")
            modality = getattr(modality, "value", modality)
            token_count = cls._token_count(cls._usage_value(detail, "token_count"))
            if modality in {"TEXT", "AUDIO"} and token_count is not None:
                tokens_by_modality[modality] = (
                    tokens_by_modality.get(modality, 0) + token_count
                )

        text_tokens = tokens_by_modality.get("TEXT")
        audio_tokens = tokens_by_modality.get("AUDIO")
        if text_tokens is None or audio_tokens is None:
            return None, None
        if (
            total_input_tokens is not None
            and text_tokens + audio_tokens != total_input_tokens
        ):
            return None, None
        return text_tokens, audio_tokens

    @staticmethod
    def _estimate_cost(
        text_input_tokens: int | None,
        audio_input_tokens: int | None,
        output_tokens: int | None,
    ) -> float | None:
        text_input_rate = getattr(
            settings,
            "GEMINI_TEXT_INPUT_USD_PER_MILLION_TOKENS",
            None,
        )
        audio_input_rate = getattr(
            settings,
            "GEMINI_AUDIO_INPUT_USD_PER_MILLION_TOKENS",
            None,
        )
        output_rate = getattr(settings, "GEMINI_OUTPUT_USD_PER_MILLION_TOKENS", None)
        if (
            text_input_tokens is None
            or audio_input_tokens is None
            or output_tokens is None
            or text_input_rate is None
            or audio_input_rate is None
            or output_rate is None
        ):
            return None
        return round(
            (
                text_input_tokens * text_input_rate
                + audio_input_tokens * audio_input_rate
                + output_tokens * output_rate
            )
            / 1_000_000,
            10,
        )

    @staticmethod
    def _record_trace(
        *,
        shortcode: str,
        user_id: UUID | str,
        start_time: datetime,
        latency_ms: float,
        time_to_first_token_ms: float | None,
        total_input_tokens: int | None,
        duration_seconds: int | float | None,
        text_input_tokens: int | None,
        audio_input_tokens: int | None,
        output_tokens: int | None,
        total_tokens: int | None,
        language: str | None,
        estimated_cost_usd: float | None,
        status: str,
        error_message: str | None,
        model_name: str,
        langsmith_inputs: dict[str, Any] | None = None,
        langsmith_name_suffix: str | None = None,
    ) -> None:
        if not getattr(settings, "LANGSMITH_TRACING", False):
            return

        api_key = getattr(settings, "LANGSMITH_API_KEY", None)
        hash_key = getattr(settings, "LANGSMITH_USER_ID_HASH_KEY", None)
        if not api_key or not hash_key:
            logger.error(
                "LangSmith tracing is enabled but LANGSMITH_API_KEY and "
                "LANGSMITH_USER_ID_HASH_KEY are required; trace was not sent."
            )
            return

        pseudonymous_user_id = hmac.new(
            hash_key.encode("utf-8"),
            str(user_id).encode("utf-8"),
            digestmod="sha256",
        ).hexdigest()
        metadata = {
            "model": model_name,
            "total_input_tokens": total_input_tokens,
            "text_input_tokens": text_input_tokens,
            "audio_input_tokens": audio_input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "shortcode": shortcode,
            "video_language": language,
            "latency_ms": round(latency_ms, 2),
            "time_to_first_token_ms": (
                round(time_to_first_token_ms, 2)
                if time_to_first_token_ms is not None
                else None
            ),
            "estimated_cost_usd": estimated_cost_usd,
            "status": status,
            "error_message": error_message,
            "user_id": pseudonymous_user_id,
        }

        try:
            _get_langsmith_client(api_key).create_run(
                id=uuid4(),
                project_name=getattr(settings, "LANGSMITH_PROJECT", "default"),
                name=_langsmith_run_name(
                    shortcode,
                    duration_seconds,
                    name_suffix=langsmith_name_suffix,
                ),
                run_type="llm",
                inputs=(
                    langsmith_inputs
                    if langsmith_inputs is not None
                    else {"shortcode": shortcode}
                ),
                outputs={"video_language": language},
                error=error_message,
                start_time=start_time,
                end_time=datetime.now(timezone.utc),
                extra={"metadata": metadata},
            )
        except LangSmithError:
            logger.exception(
                "Could not submit the Gemini translation trace to LangSmith."
            )

    @staticmethod
    def _parse_response(content: Any) -> dict[str, Any]:
        if isinstance(content, str):
            response_text = content
        elif isinstance(content, list):
            text_parts = [
                part["text"]
                for part in content
                if isinstance(part, dict) and isinstance(part.get("text"), str)
            ]
            response_text = "".join(text_parts)
        else:
            response_text = ""

        try:
            result = json.loads(response_text)
        except json.JSONDecodeError as exc:
            raise GeminiResponseError(
                "Gemini returned a response that was not valid JSON."
            ) from exc

        if (
            not isinstance(result, dict)
            or not isinstance(result.get("video"), dict)
            or not isinstance(result.get("segments"), list)
        ):
            raise GeminiResponseError(
                "Gemini response must contain a 'video' object and 'segments' array."
            )
        return result
