"""20-question DPDP readiness self-check for engineering teams."""
from __future__ import annotations

from .scoring import (
    CATEGORIES,
    LEVELS,
    TOOLS,
    load_questions,
    render_report_json,
    render_report_markdown,
    render_report_text,
    score_answers,
)

__version__ = "0.1.0"
__all__ = [
    "CATEGORIES",
    "LEVELS",
    "TOOLS",
    "load_questions",
    "render_report_json",
    "render_report_markdown",
    "render_report_text",
    "score_answers",
]
