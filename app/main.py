from fastapi import FastAPI

from app.api.auth_routes import router as auth_router
from app.api.review_routes import router as review_router
from app.api.translation_routes import router as translation_router
from app.api.video_routes import router as video_router


app = FastAPI(
    title="Local Language Learning API",
)


app.include_router(auth_router)
app.include_router(video_router)
app.include_router(translation_router)
app.include_router(review_router)


@app.get("/health")
def health():

    return {
        "status": "ok"
    }