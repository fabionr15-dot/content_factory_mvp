from __future__ import annotations

import os

from content_factory.generators.base import DraftResult
from content_factory.generators.deterministic import generate_draft_deterministic
from content_factory.generators.openai_generator import generate_draft_openai, openai_config_from_env
from content_factory.models.client_profile import ClientProfile


class GeneratorModeError(RuntimeError):
    """Raised when generator mode requirements cannot be satisfied."""


def _ensure_gen(draft: dict, payload: dict) -> None:
    existing = draft.get("_generator")
    if isinstance(existing, dict):
        merged = dict(existing)
        merged.update({k: v for k, v in payload.items() if v is not None})
        draft["_generator"] = merged
    else:
        draft["_generator"] = payload


def generate_draft(*, profile: ClientProfile, keyword_plan: dict) -> DraftResult:
    mode = os.getenv("CONTENT_FACTORY_GENERATOR", "deterministic").strip().lower()

    if mode in {"deterministic", "fallback"}:
        result = generate_draft_deterministic(profile=profile, keyword_plan=keyword_plan)
        if isinstance(result.draft, dict):
            tag = "fallback_deterministic" if mode == "fallback" else "deterministic"
            _ensure_gen(result.draft, {"mode": tag})
        return result

    if mode == "openai":
        cfg = openai_config_from_env()
        result = generate_draft_openai(profile=profile, keyword_plan=keyword_plan, cfg=cfg)
        if isinstance(result.draft, dict):
            _ensure_gen(result.draft, {"mode": "openai", "model": cfg.model})
        return result

    if mode == "auto":
        cfg = openai_config_from_env()
        try:
            result = generate_draft_openai(profile=profile, keyword_plan=keyword_plan, cfg=cfg)
            if isinstance(result.draft, dict):
                _ensure_gen(result.draft, {"mode": "openai", "model": cfg.model})
            return result
        except Exception as e:
            fallback = generate_draft_deterministic(profile=profile, keyword_plan=keyword_plan)
            if isinstance(fallback.draft, dict):
                _ensure_gen(
                    fallback.draft,
                    {"mode": "fallback_deterministic", "error": str(e)[:200], "model": cfg.model},
                )
            return fallback

    raise GeneratorModeError(
        f"Unknown CONTENT_FACTORY_GENERATOR={mode!r}. Use deterministic, fallback, openai, or auto."
    )
