from fastapi import FastAPI
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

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


def _is_llm_approach_request(request: Request) -> bool:
    return request.url.path.rstrip("/") == "/translations/llm-approach"


def _structured_error_detail(
    status_code: int,
    detail: object,
) -> dict[str, object]:
    if isinstance(detail, dict):
        code = detail.get("code")
        message = detail.get("message")
        if isinstance(code, str) and isinstance(message, str):
            return detail
        if isinstance(message, str):
            error_message = message
        else:
            error_message = str(detail)
    else:
        error_message = str(detail)

    error_codes = {
        400: "invalid_request",
        401: "unauthorized",
        403: "user_not_registered",
        404: "not_found",
        409: "conflict",
        422: "request_validation_error",
        500: "internal_server_error",
        502: "upstream_error",
        503: "service_not_configured",
    }
    return {
        "code": error_codes.get(status_code, "http_error"),
        "message": error_message,
    }


@app.exception_handler(StarletteHTTPException)
async def handle_http_exception(
    request: Request,
    exc: StarletteHTTPException,
) -> Response:
    if not _is_llm_approach_request(request):
        return await http_exception_handler(request, exc)

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": _structured_error_detail(exc.status_code, exc.detail),
        },
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def handle_request_validation_error(
    request: Request,
    exc: RequestValidationError,
) -> Response:
    if not _is_llm_approach_request(request):
        return await request_validation_exception_handler(request, exc)

    errors = [
        {
            "field": ".".join(str(part) for part in error["loc"]),
            "message": error["msg"],
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "detail": {
                "code": "request_validation_error",
                "message": "Request validation failed.",
                "errors": errors,
            },
        },
    )


@app.get("/health")
def health():

    return {
        "status": "ok"
    }