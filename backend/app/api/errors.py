"""
Global exception handlers mapping domain exceptions to standard ErrorEnvelope JSON.
Directly implements design.md §7.9 and §10.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.core.exceptions import (
    CampusAIError,
    ValidationFailure,
    UnauthorizedError,
    ForbiddenError,
    NotFoundError,
    LocationNotFound,
)
from app.schemas.common import ErrorEnvelope, ErrorDetail, FieldIssueSchema


def register_exception_handlers(app: FastAPI) -> None:
    """
    Purpose : Attach custom exception handlers to the FastAPI application instance.
    Inputs  : app (FastAPI): The application instance.
    Returns : None.
    Raises  : None.
    """

    @app.exception_handler(ValidationFailure)
    async def validation_failure_handler(request: Request, exc: ValidationFailure) -> JSONResponse:
        """Handle internal ValidationFailure with field issues."""
        details = [
            FieldIssueSchema(field=issue.field, issue=issue.issue, code=issue.code)
            for issue in exc.issues
        ]
        envelope = ErrorEnvelope(
            error=ErrorDetail(
                code=exc.code,
                message=exc.message,
                details=details
            )
        )
        return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=envelope.model_dump())

    @app.exception_handler(RequestValidationError)
    async def pydantic_validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        """Handle FastAPI/Pydantic request body schema validation errors."""
        details = []
        for err in exc.errors():
            loc = ".".join(str(x) for x in err.get("loc", []) if x != "body")
            msg = err.get("msg", "Invalid value")
            err_type = err.get("type", "VALIDATION_ERROR")
            details.append(FieldIssueSchema(field=loc or "body", issue=msg, code=err_type))

        envelope = ErrorEnvelope(
            error=ErrorDetail(
                code="VALIDATION_ERROR",
                message="Request payload failed schema validation",
                details=details
            )
        )
        return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=envelope.model_dump())

    @app.exception_handler(UnauthorizedError)
    async def unauthorized_handler(request: Request, exc: UnauthorizedError) -> JSONResponse:
        """Handle missing or unrecognized user credentials."""
        envelope = ErrorEnvelope(
            error=ErrorDetail(
                code=exc.code,
                message=exc.message
            )
        )
        return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content=envelope.model_dump())

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(request: Request, exc: ForbiddenError) -> JSONResponse:
        """Handle role permission rejections."""
        envelope = ErrorEnvelope(
            error=ErrorDetail(
                code=exc.code,
                message=exc.message
            )
        )
        return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content=envelope.model_dump())

    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
        """Handle resource or entity not found errors."""
        envelope = ErrorEnvelope(
            error=ErrorDetail(
                code=exc.code,
                message=exc.message
            )
        )
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content=envelope.model_dump())

    @app.exception_handler(CampusAIError)
    async def general_campus_error_handler(request: Request, exc: CampusAIError) -> JSONResponse:
        """Handle general CampusAI domain errors."""
        envelope = ErrorEnvelope(
            error=ErrorDetail(
                code=exc.code,
                message=exc.message
            )
        )
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content=envelope.model_dump())

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """Handle unexpected crashes without leaking server stack trace to client."""
        envelope = ErrorEnvelope(
            error=ErrorDetail(
                code="INTERNAL_SERVER_ERROR",
                message="An unexpected server error occurred during request processing."
            )
        )
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=envelope.model_dump())

