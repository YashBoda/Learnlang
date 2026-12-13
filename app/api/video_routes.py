import json
import re
from pathlib import Path
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_registered_user
from app.config import settings
from app.database import get_db
from app.models.user import User
from app.models.user_video import UserVideo
from app.models.video import Video
from app.services.media_service import MediaService
from app.services.video_service import (
    find_video_thumbnail,
    get_video,
    get_video_thumbnail,
)
from app.workflows.process_video import ProcessVideoWorkflow


router = APIRouter(
    prefix="/videos",
    tags=["videos"],
)


class ProcessVideoRequest(BaseModel):

    user_id: UUID
    url: str


@router.post("/process")
def process_video(
    request: ProcessVideoRequest
):

    workflow = ProcessVideoWorkflow()

    translated_json = workflow.execute(
        user_id=request.user_id,
        url=request.url,
    )

    return translated_json


def _require_video_access(db: Session, user: User, shortcode: str) -> None:
    access = db.scalar(
        select(UserVideo.video_id)
        .join(Video, Video.id == UserVideo.video_id)
        .where(
            UserVideo.user_id == user.id,
            Video.shortcode == shortcode,
            Video.is_stored.is_(True),
            Video.is_processed.is_(True),
        )
    )
    if access is None:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "reel_not_processed",
                "message": "This reel has not been processed for the authenticated user.",
            },
        )


def _require_stored_video_access(
    db: Session,
    user: User,
    shortcode: str,
) -> None:
    access = db.scalar(
        select(UserVideo.video_id)
        .join(Video, Video.id == UserVideo.video_id)
        .where(
            UserVideo.user_id == user.id,
            Video.shortcode == shortcode,
            Video.is_stored.is_(True),
        )
    )
    if access is None:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "reel_not_stored",
                "message": "This reel has not been downloaded for the authenticated user.",
            },
        )


def _read_reel_info(shortcode: str) -> dict[str, object]:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
        raise HTTPException(
            status_code=500,
            detail={
                "code": "invalid_reel_shortcode",
                "message": "A stored reel has an invalid shortcode.",
            },
        )

    video_storage_path = settings.video_storage_path.resolve()
    info_path = (
        video_storage_path / shortcode / f"{shortcode}.info.json"
    ).resolve()
    try:
        info_path.relative_to(video_storage_path)
    except ValueError as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "invalid_reel_metadata_path",
                "message": "A stored reel has an invalid metadata path.",
            },
        ) from exc

    try:
        info = json.loads(info_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "reel_metadata_unavailable",
                "message": f"Metadata for reel {shortcode} could not be read.",
            },
        ) from exc

    if not isinstance(info, dict):
        raise HTTPException(
            status_code=500,
            detail={
                "code": "invalid_reel_metadata",
                "message": f"Metadata for reel {shortcode} has an invalid format.",
            },
        )
    return info


@router.get("/processed-reels")
def get_processed_reels(
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, list[dict[str, object]]]:
    videos = db.scalars(
        select(Video)
        .join(UserVideo, UserVideo.video_id == Video.id)
        .where(
            UserVideo.user_id == user.id,
        )
        .order_by(Video.shortcode)
    ).all()
    reels = []
    media_service = MediaService()
    for video in videos:
        info = _read_reel_info(video.shortcode)
        try:
            thumbnail_path = find_video_thumbnail(video.shortcode)
        except ValueError as exc:
            raise HTTPException(
                status_code=500,
                detail={
                    "code": "invalid_reel_shortcode",
                    "message": "A stored reel has an invalid shortcode.",
                },
            ) from exc

        reels.append(
            {
                "shortcode": video.shortcode,
                "description": (
                    info.get("description")
                    if isinstance(info.get("description"), str)
                    else None
                ),
                "channel": (
                    info.get("channel")
                    if isinstance(info.get("channel"), str)
                    else None
                ),
                "like_count": (
                    info.get("like_count")
                    if isinstance(info.get("like_count"), int)
                    and not isinstance(info.get("like_count"), bool)
                    else None
                ),
                "duration": media_service.get_reel_duration_seconds(
                    video.shortcode
                ),
                "language": video.language,
                "is_stored": video.is_stored,
                "is_processed": video.is_processed,
                "thumbnail_url": (
                    f"https://earflap-dawdler-quail.ngrok-free.dev/videos/thumbnails/{video.shortcode}"
                    if thumbnail_path is not None
                    else None
                ),
            }
        )
    return {"reels": reels}


@router.delete("/processed-reels/{shortcode}")
def delete_processed_reel(
    shortcode: str,
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "invalid_reel_shortcode",
                "message": "Invalid reel shortcode.",
            },
        )

    user_video = db.scalar(
        select(UserVideo)
        .join(Video, Video.id == UserVideo.video_id)
        .where(
            UserVideo.user_id == user.id,
            Video.shortcode == shortcode,
        )
    )
    if user_video is None:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "reel_not_found",
                "message": "This reel is not associated with the authenticated user.",
            },
        )

    db.delete(user_video)
    db.commit()
    return {"message": "Reel removed from your processed reels."}


@router.get("/thumbnails/{shortcode}", response_class=FileResponse)
def serve_video_thumbnail(
    shortcode: str,
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> FileResponse:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "invalid_video_name",
                "message": "Invalid reel shortcode.",
            },
        )
    _require_stored_video_access(db, user, shortcode)
    return get_video_thumbnail(shortcode)


@router.get("/llm-output/{shortcode}")
def get_llm_output(
    shortcode: str,
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "invalid_reel_shortcode",
                "message": "Invalid reel shortcode.",
            },
        )

    _require_video_access(db, user, shortcode)

    output_root = settings.llm_outputs_path.resolve()
    output_path = (
        output_root / shortcode / "response.json"
    ).resolve()
    try:
        output_path.relative_to(output_root)
    except ValueError as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "invalid_llm_output_path",
                "message": "The stored LLM output has an invalid path.",
            },
        ) from exc

    try:
        result = json.loads(output_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "llm_output_not_found",
                "message": "LLM output for this reel is not available.",
            },
        ) from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "llm_output_unavailable",
                "message": "The LLM output could not be read.",
            },
        ) from exc

    if (
        not isinstance(result, dict)
        or not isinstance(result.get("video"), dict)
        or not isinstance(result["video"].get("language"), str)
        or not isinstance(result.get("segments"), list)
    ):
        raise HTTPException(
            status_code=500,
            detail={
                "code": "invalid_llm_output",
                "message": "The stored LLM output has an invalid format.",
            },
        )
    return result


@router.get("/{video_name}", response_class=FileResponse)
def serve_video(
    video_name: str,
    user: Annotated[User, Depends(require_registered_user)],
    db: Annotated[Session, Depends(get_db)],
) -> FileResponse:
    if (
        not video_name
        or Path(video_name).name != video_name
        or Path(video_name).suffix.lower() != ".mp4"
    ):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "invalid_video_name",
                "message": "A valid MP4 reel filename is required.",
            },
        )

    shortcode = Path(video_name).stem
    if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "invalid_video_name",
                "message": "Invalid reel shortcode.",
            },
        )

    _require_video_access(db, user, shortcode)
    return get_video(video_name)