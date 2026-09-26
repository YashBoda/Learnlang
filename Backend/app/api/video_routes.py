from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

# from app.database import get_db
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