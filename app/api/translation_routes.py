from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.NLP_approach import main as run_nlp_approach
from app.services.llm_translation_service import (
    GeminiNotConfiguredError,
    GeminiResponseError,
)
from app.workflows.process_reel_nlp import ProcessReelNLPWorkflow
from app.workflows.process_reel_llm import ProcessReelLLMWorkflow


router = APIRouter(
    prefix="/translations",
    tags=["translations"],
)


class NLPTranslationRequest(BaseModel):
    audio_path: str = Field(min_length=1)


class NLPReelTranslationRequest(BaseModel):
    url: str = Field(min_length=1)


class LLMReelTranslationRequest(BaseModel):
    url: str = Field(min_length=1)


@router.post("/nlp-approach")
def translate_audio_with_nlp_approach(
    request: NLPTranslationRequest,
) -> dict:
    audio_path = Path(request.audio_path).expanduser()
    if not audio_path.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"Audio file not found: {audio_path}",
        )

    return run_nlp_approach(audio_path)


@router.post("/nlp-approach/reel")
def translate_reel_with_nlp_approach(
    request: NLPReelTranslationRequest,
) -> dict:
    try:
        return ProcessReelNLPWorkflow().execute(request.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/llm-approach")
def translate_reel_with_llm_approach(
    request: LLMReelTranslationRequest,
) -> dict:
    try:
        return ProcessReelLLMWorkflow().execute(request.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except GeminiNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except GeminiResponseError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
