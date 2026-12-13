from uuid import UUID

from fastapi import APIRouter
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.services.video_service import get_video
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


@router.get("/{video_name}", response_class=FileResponse)
def serve_video(video_name: str) -> FileResponse:
    return get_video(video_name)