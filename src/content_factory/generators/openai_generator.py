from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Any

from openai import OpenAI

from content_factory.generators.base import DraftResult
from content_factory.models.client_profile import ClientProfile
from content_factory.pipeline.context import SourceItem
from content_factory.utils.draft_normalize import normalize_draft
from content_factory.utils.draft_validate import validate_draft_schema


@dataclass(frozen=True, slots=True)
class OpenAIConfig:
    model: str
    timeout_s: float = 45.0
    repair_retry: bool = True


def _env(name: str, default: str | None = None) -> str | None:
    v = os.getenv(name)
    if v is None or not v.strip():
        return default
    return v.strip()


def _build_prompt(profile: ClientProfile, keyword_plan: dict) -> str:
    topics_primary = (keyword_plan or {}).get("primary", [])
    topics_secondary = (keyword_plan or {}).get("secondary", [])
    offer = profile.business.offers[0] if profile.business.offers else "service"

    return (
        "You are a professional content writer.\n"
        "Return ONLY JSON, no markdown, no commentary.\n"
        "Language: English.\n"
        "Constraints:\n"
        "No unverifiable claims.\n"
        "No percentages.\n"
        "Avoid superlatives like best, #1, guaranteed, always, never.\n"
        "service_area MUST be exactly the service area value provided.\n"
        "contact_cta MUST be exactly the CTA value provided.\n"
        "If you cite external facts, include sources in sources_used.\n\n"
        "Return JSON with keys: draft, sources_used.\n"
        "draft must contain: title, h1, intro, sections, service_area, contact_cta, topic.\n"
        "Each section: id, title, paragraphs, bullets.\n"
        "sources_used is a list of items with: id, title, url, used_in.\n\n"
        f"Client brand name: {profile.brand.name}\n"
        f"Brand voice: {profile.brand.voice}\n"
        f"Service area: {profile.business.service_area}\n"
        f"Offer focus: {offer}\n"
        f"CTA: {profile.publishing.contact_cta}\n"
        f"Primary topics: {topics_primary}\n"
        f"Secondary topics: {topics_secondary}\n"
    )


def _build_repair_prompt(bad_text: str) -> str:
    return (
        "Fix the following into valid JSON only.\n"
        "Do not add commentary. Do not wrap in markdown.\n"
        "The JSON must have keys: draft, sources_used.\n"
        "sources_used must be a list.\n\n"
        "TEXT TO FIX:\n"
        f"{bad_text}"
    )


def _extract_text(resp: Any) -> str:
    txt = getattr(resp, "output_text", None)
    if isinstance(txt, str) and txt.strip():
        return txt.strip()

    out = getattr(resp, "output", None)
    if isinstance(out, list):
        parts: list[str] = []
        for item in out:
            content = getattr(item, "content", None)
            if isinstance(content, list):
                for c in content:
                    t = getattr(c, "text", None)
                    if isinstance(t, str) and t.strip():
                        parts.append(t)
        if parts:
            return "\n".join(parts).strip()

    return ""


def _extract_usage(resp: Any) -> dict[str, Any] | None:
    usage = getattr(resp, "usage", None)
    if usage is None:
        return None
    # try dict like
    if isinstance(usage, dict):
        return usage
    # try dataclass or pydantic model
    try:
        d = usage.__dict__
        if isinstance(d, dict) and d:
            return d
    except Exception:
        return None
    return None


_JSON_OBJ_RE = re.compile(r"\{.*\}", re.DOTALL)


def _extract_first_json_object(text: str) -> str:
    m = _JSON_OBJ_RE.search(text)
    if not m:
        return ""
    return m.group(0).strip()


def _parse_json_best_effort(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        candidate = _extract_first_json_object(text)
        if not candidate:
            raise
        return json.loads(candidate)


def _to_sources(raw_sources: Any) -> list[SourceItem]:
    sources: list[SourceItem] = []
    if not raw_sources or not isinstance(raw_sources, list):
        return sources
    for s in raw_sources:
        if not isinstance(s, dict):
            continue
        sid = str(s.get("id", "")).strip() or "src"
        title = str(s.get("title", "")).strip() or "Source"
        url = str(s.get("url", "")).strip()
        used_in = s.get("used_in", [])
        if not isinstance(used_in, list):
            used_in = []
        used_in = [str(x) for x in used_in if str(x).strip()]
        if url:
            sources.append(SourceItem(id=sid, title=title, url=url, used_in=used_in))
    return sources


def _call_openai_text(*, client: OpenAI, model: str, prompt: str, timeout_s: float) -> tuple[str, dict[str, Any] | None]:
    resp = client.responses.create(model=model, input=prompt, timeout=timeout_s)
    text = _extract_text(resp)
    if not text:
        raise RuntimeError("OpenAI response contained no text")
    return text, _extract_usage(resp)


def generate_draft_openai(*, profile: ClientProfile, keyword_plan: dict, cfg: OpenAIConfig) -> DraftResult:
    api_key = _env("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")
    if "INCOLLA" in api_key or "PASTE" in api_key:
        raise RuntimeError("OPENAI_API_KEY looks like a placeholder, not a real key")

    client = OpenAI(api_key=api_key)

    prompt = _build_prompt(profile, keyword_plan)
    repair_used = False
    usage: dict[str, Any] | None = None

    text, usage0 = _call_openai_text(client=client, model=cfg.model, prompt=prompt, timeout_s=cfg.timeout_s)
    usage = usage0 or usage

    try:
        data = _parse_json_best_effort(text)
    except Exception:
        if not cfg.repair_retry:
            raise
        repair_used = True
        repaired, usage1 = _call_openai_text(
            client=client,
            model=cfg.model,
            prompt=_build_repair_prompt(text),
            timeout_s=cfg.timeout_s,
        )
        usage = usage1 or usage
        data = _parse_json_best_effort(repaired)
        text = repaired

    draft = data["draft"]
    if not isinstance(draft, dict):
        raise RuntimeError("OpenAI JSON invalid: draft is not an object")

    draft = normalize_draft(draft=draft, profile=profile)

    try:
        validate_draft_schema(draft)
    except Exception:
        if not cfg.repair_retry:
            raise
        repair_used = True
        repaired, usage2 = _call_openai_text(
            client=client,
            model=cfg.model,
            prompt=_build_repair_prompt(
                json.dumps({"draft": draft, "sources_used": data.get("sources_used", [])}, ensure_ascii=False)
            ),
            timeout_s=cfg.timeout_s,
        )
        usage = usage2 or usage
        data2 = _parse_json_best_effort(repaired)
        draft2 = data2["draft"]
        if not isinstance(draft2, dict):
            raise RuntimeError("Repair JSON invalid: draft is not an object")
        draft2 = normalize_draft(draft=draft2, profile=profile)
        validate_draft_schema(draft2)
        draft = draft2
        data = data2
        text = repaired

    # attach generator info into draft for pipeline extraction
    gen_info: dict[str, Any] = {
        "mode": "openai",
        "model": cfg.model,
        "repair_used": bool(repair_used),
        "prompt_chars": len(prompt),
        "output_chars": len(text),
    }
    if usage:
        gen_info["usage"] = usage

    draft["_generator"] = gen_info

    sources = _to_sources(data.get("sources_used", []))
    return DraftResult(draft=draft, sources_used=sources)


def openai_config_from_env() -> OpenAIConfig:
    model = _env("OPENAI_MODEL", "gpt-4.1-mini") or "gpt-4.1-mini"
    timeout_s = float(_env("OPENAI_TIMEOUT_S", "45") or "45")
    repair_retry = (_env("OPENAI_REPAIR_RETRY", "1") or "1").strip() not in {"0", "false", "False"}
    return OpenAIConfig(model=model, timeout_s=timeout_s, repair_retry=repair_retry)
