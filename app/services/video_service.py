import re
from pathlib import Path

from fastapi import HTTPException
from fastapi.responses import FileResponse

from app.config import settings


def find_video_thumbnail(shortcode: str) -> Path | None:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
        raise ValueError("Invalid reel shortcode")

    video_storage_path = settings.video_storage_path.resolve()
    reel_dir = (video_storage_path / shortcode).resolve()
    try:
        reel_dir.relative_to(video_storage_path)
    except ValueError:
        raise ValueError("Invalid reel shortcode")

    for extension in (".jpg", ".jpeg", ".png", ".webp"):
        thumbnail_path = (reel_dir / f"{shortcode}{extension}").resolve()
        try:
            thumbnail_path.relative_to(video_storage_path)
        except ValueError:
            raise ValueError("Invalid thumbnail path")

        if thumbnail_path.is_file():
            return thumbnail_path

    return None


def get_video_thumbnail(shortcode: str) -> FileResponse:
    thumbnail_path = find_video_thumbnail(shortcode)
    if thumbnail_path is None:
        raise HTTPException(
            status_code=404,
            detail="Video thumbnail not found",
        )

    return FileResponse(path=thumbnail_path)


def get_video(video_name: str) -> FileResponse:
    video_storage_path = settings.video_storage_path.resolve()
    video_filename = Path(video_name)
    if video_filename.name != video_name:
        raise HTTPException(
            status_code=400,
            detail="Invalid video path"
        )

    video_path = (
        video_storage_path / video_filename.stem / video_filename.name
    ).resolve()

    try:
        video_path.relative_to(video_storage_path)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid video path"
        )

    if video_path.suffix.lower() != ".mp4":
        raise HTTPException(
            status_code=400,
            detail="Only MP4 videos are supported"
        )

    if not video_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Video not found"
        )

    return FileResponse(
        path=video_path,
        media_type="video/mp4"
    )