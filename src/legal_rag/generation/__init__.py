"""Vietnamese Labor Law answer generation with citation grounding."""

from legal_rag.generation.generator import GenerationResult, QwenGenerator
from legal_rag.generation.prompt import (
    DEFAULT_SYSTEM_PROMPT,
    build_messages,
    check_citation_grounding,
    extract_citations,
    format_context,
)

__all__ = [
    "DEFAULT_SYSTEM_PROMPT",
    "GenerationResult",
    "QwenGenerator",
    "build_messages",
    "check_citation_grounding",
    "extract_citations",
    "format_context",
]
