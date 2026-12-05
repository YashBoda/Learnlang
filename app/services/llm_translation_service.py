import base64
import json
import mimetypes
from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import settings


PROMPT = """
You are an Indian-language learning assistant. Analyze the provided audio and
return only valid JSON with this exact structure:
{
  "video": {"language": "string", "duration": 0.0},
  "segments": [
    {
      "start": 0.0,
      "end": 0.0,
      "local": {"script": "string", "romanized": "string"},
      "english": "string",
      "words": [
        {"local": "string", "romanized": "string", "english": "string"}
      ]
    }
  ]
}

Identify the language from the audio, transcribe speech in its native script,
romanize that transcription, and translate each segment naturally into English.
Include word-level local, romanized, and English meanings in spoken order.
Use accurate speech timestamps and the audio duration in seconds. Ignore
silence and non-speech sounds. Do not invent unclear speech. The top-level
"video" field is required for application compatibility even though the input
is audio. Return JSON only, without Markdown or other text.
"""


class GeminiNotConfiguredError(RuntimeError):
    pass


class GeminiResponseError(RuntimeError):
    pass


class GeminiTranslationService:
    def __init__(self) -> None:
        api_key = settings.gemini_api_key_2_2
        if not api_key:
            raise GeminiNotConfiguredError(
                "Set GEMINI_API_KEY_2_2 to enable the Gemini translation endpoint."
            )

        self.model = ChatGoogleGenerativeAI(
            model="gemini-3.1-flash-lite",
            api_key=api_key,
            temperature=0,
        )

    def translate_audio(self, audio_path: Path, shortcode: str) -> dict[str, Any]:
        
        print('Translate LLM Called !!!!')
        audio_path = Path(audio_path)
        if not audio_path.is_file():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        mime_type, _ = mimetypes.guess_type(str(audio_path))
        if mime_type is None or not mime_type.startswith("audio/"):
            raise ValueError(f"Could not determine audio MIME type: {audio_path}")

        audio_content = {
            "type": "audio",
            "base64": base64.b64encode(audio_path.read_bytes()).decode("utf-8"),
            "mime_type": mime_type,
            "file_name": audio_path.name,
        }
        response = self.model.invoke(
            [
                HumanMessage(
                    content=[
                        {"type": "text", "text": PROMPT},
                        audio_content,
                    ]
                )
            ]
        )

        translated_json = self._parse_response(response.content)
        response_path = settings.llm_outputs_path / shortcode / "response.json"
        response_path.parent.mkdir(parents=True, exist_ok=True)
        response_path.write_text(
            json.dumps(translated_json, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return translated_json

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
