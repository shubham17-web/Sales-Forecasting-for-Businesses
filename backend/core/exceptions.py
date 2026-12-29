from fastapi import Request
from fastapi.responses import JSONResponse


async def file_not_found_handler(
    request: Request, exc: FileNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={
            "error": {
                "code": "RESOURCE_UNAVAILABLE",
                "message": "A required application resource is unavailable.",
            }
        },
    )


async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "INVALID_VALUE",
                "message": str(exc),
            }
        },
    )


async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred.",
            }
        },
    )
