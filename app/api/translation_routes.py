import hashlib
import json
import re
import subprocess
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Any, Iterator

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import require_registered_user
from app.config import settings
from app.database import get_db
from app.models.user import User
from app.models.user_video import UserVideo
from app.models.video import Video
from app.repositories.video_repository import VideoRepository
from app.services.media_service import MediaService
from app.services.NLP_approach import main as run_nlp_approach
from app.services.llm_translation_service import (
    GeminiNotConfiguredError,
    GeminiResponseError,
    GeminiTranslationService,
)
from app.services.url_service import URLService
from app.workflows.process_reel_nlp import ProcessReelNLPWorkflow
from app.workflows.process_reel_llm import (
    MAX_REEL_DURATION_SECONDS,
    ProcessReelLLMWorkflow,
    ReelDurationLimitExceededError,
    ReelDurationUnavailableError,
    validate_reel_duration,
)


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


class ProcessPendingReelRequest(BaseModel):
    shortcode: str = Field(min_length=1, pattern=r"^[A-Za-z0-9_-]+$")


def _validate_llm_result(result: Any, status_code: int) -> dict:
    if (
        not isinstance(result, dict)
        or not isinstance(result.get("video"), dict)
        or not isinstance(result["video"].get("language"), str)
        or not isinstance(result.get("segments"), list)
    ):
        raise HTTPException(
            status_code=status_code,
            detail={
                "code": (
                    "cached_output_invalid"
                    if status_code == 500
                    else "processed_output_invalid"
                ),
                "message": "Cached or processed reel output has an invalid format.",
            },
        )
    return result


def _read_cached_llm_result(output_path: Path) -> dict | None:
    if not output_path.is_file():
        return None

    try:
        result = json.loads(output_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "cached_output_unreadable",
                "message": "Cached reel output could not be read.",
            },
        ) from exc

    return _validate_llm_result(result, status_code=500)


@contextmanager
def _lock_reel_processing(db: Session, shortcode: str) -> Iterator[None]:
    lock_id = int.from_bytes(
        hashlib.sha256(shortcode.encode("utf-8")).digest()[:8],
        byteorder="big",
        signed=True,
    )
    connection = db.get_bind().connect()
    acquired = False
    try:
        connection.execute(select(func.pg_advisory_lock(lock_id)))
        acquired = True
        yield
    finally:
        try:
            if acquired:
                connection.execute(select(func.pg_advisory_unlock(lock_id)))
        finally:
            connection.close()


def _record_downloaded_video(
    db: Session,
    user: User,
    shortcode: str,
) -> None:
    video_repository = VideoRepository(db)
    video = video_repository.find_by_shortcode(shortcode)

    if video is None:
        video = Video(
            shortcode=shortcode,
            language="",
            is_stored=True,
            is_processed=False,
        )
        db.add(video)
        db.flush()
    else:
        video.is_stored = True

    user_video = db.get(UserVideo, (user.id, video.id))
    if user_video is None:
        db.add(UserVideo(user_id=user.id, video_id=video.id))

    db.commit()


def _record_processed_video(
    db: Session,
    user: User,
    shortcode: str,
    result: dict,
) -> None:
    video_repository = VideoRepository(db)
    video = video_repository.find_by_shortcode(shortcode)
    language = result["video"]["language"]
    video_path = (
        settings.video_storage_path / shortcode / f"{shortcode}.mp4"
    )
    is_stored = video_path.is_file()

    if video is None:
        video = Video(
            shortcode=shortcode,
            language=language,
            is_stored=is_stored,
            is_processed=True,
        )
        db.add(video)
        db.flush()
    else:
        video.language = language
        video.is_stored = is_stored
        video.is_processed = True

    user_video = db.get(UserVideo, (user.id, video.id))
    if user_video is None:
        db.add(UserVideo(user_id=user.id, video_id=video.id))

    db.commit()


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
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    url_service = URLService()
    if not url_service.validate(request.url):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "invalid_url",
                "message": "Unsupported or invalid Instagram URL",
            },
        )

    try:
        shortcode = url_service.get_shortcode(request.url)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail={"code": "invalid_url", "message": str(exc)},
        ) from exc

    if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "invalid_shortcode",
                "message": "Invalid Instagram reel shortcode",
            },
        )

    with _lock_reel_processing(db, shortcode):
        output_path = settings.llm_outputs_path / shortcode / "response.json"
        result = _read_cached_llm_result(output_path)

        if result is not None:
            _validate_llm_reel_duration(shortcode)

        if result is None:
            try:
                result = ProcessReelLLMWorkflow().execute(
                    request.url,
                    user_id=user.id,
                    on_downloaded=lambda downloaded_shortcode: (
                        _record_downloaded_video(
                            db,
                            user,
                            downloaded_shortcode,
                        )
                    ),
                )
            except ReelDurationLimitExceededError as exc:
                raise _reel_duration_limit_http_error(exc) from exc
            except ReelDurationUnavailableError as exc:
                raise HTTPException(
                    status_code=502,
                    detail={
                        "code": "reel_duration_unavailable",
                        "message": str(exc),
                    },
                ) from exc
            except ValueError as exc:
                raise HTTPException(
                    status_code=400,
                    detail={
                        "code": "invalid_reel_request",
                        "message": str(exc),
                    },
                ) from exc
            except GeminiNotConfiguredError as exc:
                raise HTTPException(
                    status_code=503,
                    detail={
                        "code": "gemini_not_configured",
                        "message": str(exc),
                    },
                ) from exc
            except GeminiResponseError as exc:
                raise HTTPException(
                    status_code=502,
                    detail={
                        "code": "gemini_response_error",
                        "message": str(exc),
                    },
                ) from exc
            result = _validate_llm_result(result, status_code=502)

        _record_processed_video(db, user, shortcode, result)
        return result


def _validate_llm_reel_duration(shortcode: str) -> None:
    try:
        validate_reel_duration(MediaService(), shortcode)
    except ReelDurationLimitExceededError as exc:
        raise _reel_duration_limit_http_error(exc) from exc
    except ReelDurationUnavailableError as exc:
        raise HTTPException(
            status_code=502,
            detail={
                "code": "reel_duration_unavailable",
                "message": str(exc),
            },
        ) from exc


def _reel_duration_limit_http_error(
    exc: ReelDurationLimitExceededError,
) -> HTTPException:
    return HTTPException(
        status_code=422,
        detail={
            "code": "reel_duration_exceeded",
            "message": (
                f"Reels must be {MAX_REEL_DURATION_SECONDS} seconds or shorter; "
                f"this reel is {exc.duration_seconds:g} seconds long."
            ),
        },
    )


@router.post("/process-pending")
def process_pending_reel(
    request: ProcessPendingReelRequest,
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict:
    with _lock_reel_processing(db, request.shortcode):
        video = db.scalar(
            select(Video)
            .join(UserVideo, UserVideo.video_id == Video.id)
            .where(
                UserVideo.user_id == user.id,
                Video.shortcode == request.shortcode,
            )
        )
        if video is None:
            raise HTTPException(
                status_code=403,
                detail={
                    "code": "reel_not_processed",
                    "message": "This reel has not been processed for the authenticated user.",
                },
            )

        if video.is_processed:
            raise HTTPException(
                status_code=409,
                detail={
                    "code": "reel_already_processed",
                    "message": "This reel has already been processed.",
                },
            )

        reel_dir = settings.video_storage_path / request.shortcode
        video_path = reel_dir / f"{request.shortcode}.mp4"
        audio_path = reel_dir / "audio.wav"
        if not video_path.is_file():
            raise HTTPException(
                status_code=404,
                detail=f"Stored video not found: {video_path.name}",
            )

        try:
            MediaService().extract_audio(video_path, audio_path)
            result = GeminiTranslationService().translate_audio(
                audio_path,
                request.shortcode,
                user.id,
            )
        except subprocess.CalledProcessError as exc:
            raise HTTPException(
                status_code=500,
                detail="Audio extraction from the stored video failed.",
            ) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except GeminiNotConfiguredError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        except GeminiResponseError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        result = _validate_llm_result(result, status_code=502)
        _record_processed_video(db, user, request.shortcode, result)
        return result
