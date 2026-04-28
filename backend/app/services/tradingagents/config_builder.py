from __future__ import annotations

from app.schemas.runs import CreateRunRequest


def build_runtime_config(payload: CreateRunRequest) -> dict[str, object]:
    return {
        "llm_provider": payload.llm_provider,
        "deep_think_llm": payload.deep_think_llm,
        "quick_think_llm": payload.quick_think_llm,
        "output_language": payload.output_language,
        "selected_analysts": payload.analysts,
    }
