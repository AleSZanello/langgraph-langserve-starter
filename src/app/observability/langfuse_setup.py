"""Lazy Langfuse callback handler factory.

Returns [] when Langfuse env vars are absent so the server boots regardless.
"""

from __future__ import annotations

from typing import Any

from app.config import get_settings


def get_langfuse_callbacks() -> list[Any]:
    settings = get_settings()
    if not settings.langfuse_enabled:
        return []

    try:
        from langfuse.callback import CallbackHandler  # type: ignore

        return [
            CallbackHandler(
                public_key=settings.langfuse_public_key,
                secret_key=settings.langfuse_secret_key,
                host=settings.langfuse_host,
            )
        ]
    except Exception:  # pragma: no cover
        return []
