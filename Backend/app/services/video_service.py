from pathlib import Path
from fastapi import HTTPException
from fastapi.responses import FileResponse

from app.config import settings


def get_video(video_name: str) -> FileResponse:
    video_storage_path = settings.video_storage_path
    video_path = (video_storage_path / video_name).resolve()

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