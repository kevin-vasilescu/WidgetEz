"""FastAPI application exposing validation and generation endpoints."""

from __future__ import annotations

import re
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

from droplet_api import __version__
from droplet_api.generate import Generated, generate_spec
from droplet_api.providers import MockProvider, Provider, ProviderError
from droplet_api.ratelimit import RateLimiter
from droplet_api.validator import FAMILIES, validate

_CONTROL = re.compile(r"[\x00-\x1f\x7f]")
MAX_PROMPT = 500


def _errors(code: str, path: str, message: str) -> JSONResponse:
    body = {"errors": [{"code": code, "path": path, "message": message}]}
    return JSONResponse(body, status_code=422)


def create_app(provider: Provider | None = None, limiter: RateLimiter | None = None) -> FastAPI:
    """Build the API application.

    Args:
        provider: Spec provider; defaults to the mock provider.
        limiter: Rate limiter; defaults to 20 requests per minute per client.
    """
    active: Provider = provider or MockProvider()
    gate = limiter or RateLimiter()
    app = FastAPI(title="WidgetEz API", version=__version__)

    @app.middleware("http")
    async def rate_limit(request: Request, call_next: Any) -> Response:
        client = request.client.host if request.client else "unknown"
        if request.url.path.startswith("/v1/") and not gate.allow(client):
            return JSONResponse({"detail": "rate limit exceeded"}, status_code=429)
        response: Response = await call_next(request)
        return response

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @app.post("/v1/widgets/validate")
    def validate_endpoint(body: dict[str, Any]) -> dict[str, Any]:
        errors = [e.as_dict() for e in validate(body.get("spec"))]
        return {"valid": not errors, "errors": errors}

    @app.post("/v1/widgets/generate", response_model=None)
    def generate(body: dict[str, Any]) -> Any:
        raw = body.get("prompt")
        if not isinstance(raw, str):
            return _errors("E_TYPE", "prompt", "prompt must be a string")
        prompt = _CONTROL.sub("", raw).strip()
        if not 1 <= len(prompt) <= MAX_PROMPT:
            return _errors("E_TEXT_LENGTH", "prompt", f"prompt must be 1 to {MAX_PROMPT} characters")
        family = body.get("family", "medium")
        if family not in FAMILIES:
            return _errors("E_FAMILY", "family", "family must be small, medium or large")
        try:
            result = generate_spec(active, prompt, family)
        except ProviderError:
            return JSONResponse({"detail": "provider unavailable"}, status_code=502)
        if isinstance(result, Generated):
            return {"spec": result.spec, "provider": active.name, "attempts": result.attempts}
        return JSONResponse({"errors": [e.as_dict() for e in result.errors]}, status_code=422)

    return app
