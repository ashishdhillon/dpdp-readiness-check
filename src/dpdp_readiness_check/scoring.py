"""Weighted scoring, category breakdown, top gaps, and report formatting."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

CATEGORIES = [
    "Notice and consent",
    "Data principal rights",
    "Security safeguards",
    "Breach readiness",
    "Vendors and processors",
    "Retention and erasure",
    "AI-specific",
]

LEVELS = [
    (80.0, "Ready to review with a professional"),
    (50.0, "Developing"),
    (25.0, "Early"),
    (0.0, "Not started"),
]

TOOLS = {
    "consent-ledger": {
        "url": "https://github.com/ashishdhillon/consent-ledger",
        "purpose": "Consent state machine and withdrawal tracking",
    },
    "forget-me": {
        "url": "https://github.com/ashishdhillon/forget-me",
        "purpose": "Erasure across vector DB, caches, and logs with a receipt",
    },
    "breach-72": {
        "url": "https://github.com/ashishdhillon/breach-72",
        "purpose": "72-hour breach clock, checklist, and draft notices",
    },
    "dpdp-rag-audit": {
        "url": "https://github.com/ashishdhillon/dpdp-rag-audit",
        "purpose": "Scan a RAG knowledge base for personal data risks",
    },
    "bharatid": {
        "url": "https://github.com/ashishdhillon/bharatid",
        "purpose": "Find and redact Indian IDs and contact details",
    },
    "guardkit": {
        "url": "https://github.com/ashishdhillon/guardkit",
        "purpose": "Runtime guardrails for LLM applications",
    },
}

ANSWER_FACTORS: dict[str, float | None] = {
    "yes": 1.0,
    "y": 1.0,
    "partly": 0.5,
    "partial": 0.5,
    "p": 0.5,
    "no": 0.0,
    "n": 0.0,
    "na": None,
    "n/a": None,
    "not applicable": None,
    "not_applicable": None,
}

CANONICAL_ANSWERS: dict[str, str] = {
    "yes": "yes",
    "y": "yes",
    "partly": "partly",
    "partial": "partly",
    "p": "partly",
    "no": "no",
    "n": "no",
    "na": "na",
    "n/a": "na",
    "not applicable": "na",
    "not_applicable": "na",
}


def questions_path() -> Path:
    return Path(__file__).with_name("questions.json")


def load_questions(path: str | Path | None = None) -> list[dict[str, Any]]:
    target = Path(path) if path is not None else questions_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not load questions from {target}: {exc}") from exc
    if not isinstance(data, list):
        raise ValueError("questions.json must contain a list of question objects")
    return data


def normalize_answer(raw: Any) -> str:
    if not isinstance(raw, str):
        raise ValueError(f"invalid answer {raw!r}; expected yes, partly, no, or na")
    key = raw.strip().lower()
    if key not in CANONICAL_ANSWERS:
        raise ValueError(f"invalid answer {raw!r}; expected yes, partly, no, or na")
    return CANONICAL_ANSWERS[key]


def level_for_score(score: float) -> str:
    for threshold, label in LEVELS:
        if score >= threshold:
            return label
    return "Not started"


def score_answers(
    answers: dict[str, str],
    questions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Score answers against the 20 questions.

    >>> qs = load_questions()
    >>> all_yes = {q["id"]: "yes" for q in qs}
    >>> score_answers(all_yes, qs)["score"]
    100.0
    """
    if questions is None:
        questions = load_questions()
    if not isinstance(answers, dict):
        raise ValueError("answers must be an object mapping question IDs to yes/partly/no/na")

    known_ids = {q["id"] for q in questions}
    unknown = sorted(set(answers) - known_ids)
    if unknown:
        raise ValueError(f"unknown question id(s): {', '.join(unknown)}")

    earned = 0.0
    possible = 0.0
    applicable_count = 0
    na_count = 0
    counts = {"yes": 0, "partly": 0, "no": 0, "na": 0}
    cat_stats: dict[str, dict[str, Any]] = {
        cat: {"earned": 0.0, "possible": 0.0, "applicable": 0, "na": 0}
        for cat in CATEGORIES
    }
    gaps: list[dict[str, Any]] = []

    for q in questions:
        qid = q["id"]
        cat = q["category"]
        weight = int(q["weight"])
        ans = normalize_answer(answers.get(qid, "no"))
        counts[ans] += 1
        factor = ANSWER_FACTORS[ans]

        if cat not in cat_stats:
            cat_stats[cat] = {"earned": 0.0, "possible": 0.0, "applicable": 0, "na": 0}

        if factor is None:
            na_count += 1
            cat_stats[cat]["na"] += 1
            continue

        applicable_count += 1
        earned += weight * factor
        possible += weight
        cat_stats[cat]["applicable"] += 1
        cat_stats[cat]["earned"] += weight * factor
        cat_stats[cat]["possible"] += weight

        if factor < 1.0:
            shortfall = round(weight * (1.0 - factor), 4)
            tool_name = q["tool"]
            tool_info = TOOLS.get(tool_name, {"url": "", "purpose": ""})
            gaps.append(
                {
                    "id": qid,
                    "category": cat,
                    "text": q["text"],
                    "answer": ans,
                    "weight": weight,
                    "shortfall": shortfall,
                    "reference": q.get("reference", ""),
                    "next_step": q["next_step"],
                    "tool": tool_name,
                    "tool_url": tool_info["url"],
                }
            )

    overall = round((earned / possible) * 100.0, 1) if possible > 0 else 0.0
    level = level_for_score(overall)

    breakdown = []
    for cat in CATEGORIES:
        st = cat_stats[cat]
        cat_score = (
            round((st["earned"] / st["possible"]) * 100.0, 1)
            if st["possible"] > 0
            else None
        )
        breakdown.append(
            {
                "category": cat,
                "score": cat_score,
                "earned": round(st["earned"], 2),
                "possible": round(st["possible"], 2),
                "applicable_count": st["applicable"],
                "na_count": st["na"],
            }
        )

    gaps.sort(key=lambda g: (-g["shortfall"], -g["weight"], g["id"]))
    top_gaps = gaps[:5]

    return {
        "score": overall,
        "level": level,
        "earned": round(earned, 2),
        "possible": round(possible, 2),
        "total_questions": len(questions),
        "applicable_questions": applicable_count,
        "na_questions": na_count,
        "counts": counts,
        "categories": breakdown,
        "top_gaps": top_gaps,
    }


def render_report_text(result: dict[str, Any]) -> str:
    lines = [
        "DPDP Readiness Self-Check Report",
        "Engineering self-check only, not legal advice.",
        "",
        f"Score: {result['score']:.1f} / 100  ({result['level']})",
        (
            f"Applicable questions: {result['applicable_questions']} / {result['total_questions']}"
            f" (yes={result['counts']['yes']}, partly={result['counts']['partly']},"
            f" no={result['counts']['no']}, na={result['counts']['na']})"
        ),
        "",
        "Category Breakdown:",
    ]
    for cat in result["categories"]:
        score_str = f"{cat['score']:.1f}%" if cat["score"] is not None else "n/a"
        lines.append(
            f"  - {cat['category']:<24} {score_str:<7} ({cat['earned']}/{cat['possible']})"
        )
    lines.append("")
    lines.append("Top Gaps (ranked by weight x shortfall):")
    if not result["top_gaps"]:
        lines.append("  None. All applicable questions were answered yes.")
    else:
        for idx, gap in enumerate(result["top_gaps"], start=1):
            ref = f" [{gap['reference']}]" if gap["reference"] else ""
            lines.append(
                f"  {idx}. {gap['id']} ({gap['category']}, answer={gap['answer']},"
                f" weight={gap['weight']}, shortfall={gap['shortfall']}){ref}"
            )
            lines.append(f"     Question: {gap['text']}")
            lines.append(f"     Next step: {gap['next_step']}")
            lines.append(f"     Tool: {gap['tool']} ({gap['tool_url']})")
    return "\n".join(lines)


def render_report_markdown(result: dict[str, Any]) -> str:
    lines = [
        "# DPDP Readiness Self-Check Report",
        "",
        "> This is an engineering tool, not legal advice. Check the Act and Rules text and talk to a privacy or legal professional before relying on it.",
        "",
        f"- **Score:** {result['score']:.1f} / 100 (**{result['level']}**)",
        (
            f"- **Answers:** {result['counts']['yes']} yes, {result['counts']['partly']} partly,"
            f" {result['counts']['no']} no, {result['counts']['na']} n/a"
        ),
        "",
        "## Category Breakdown",
        "",
        "| Category | Score | Points |",
        "|---|---:|---:|",
    ]
    for cat in result["categories"]:
        score_str = f"{cat['score']:.1f}%" if cat["score"] is not None else "n/a"
        lines.append(f"| {cat['category']} | {score_str} | {cat['earned']} / {cat['possible']} |")
    lines.append("")
    lines.append("## Top Gaps")
    lines.append("")
    if not result["top_gaps"]:
        lines.append("No gaps found across applicable questions.")
    else:
        for idx, gap in enumerate(result["top_gaps"], start=1):
            ref = f" ({gap['reference']})" if gap["reference"] else ""
            lines.append(
                f"{idx}. **{gap['id']} — {gap['category']}** (`{gap['answer']}`, weight {gap['weight']}, shortfall {gap['shortfall']}){ref}"
            )
            lines.append(f"   - Question: {gap['text']}")
            lines.append(f"   - Next step: {gap['next_step']}")
            lines.append(f"   - Tool: [{gap['tool']}]({gap['tool_url']})")
    return "\n".join(lines)


def render_report_json(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=2, ensure_ascii=False)
