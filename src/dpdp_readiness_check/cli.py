"""Command-line interface for dpdp-check."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Callable, TextIO

from .scoring import (
    load_questions,
    normalize_answer,
    render_report_json,
    render_report_markdown,
    render_report_text,
    score_answers,
)

FORMATTERS = {
    "text": render_report_text,
    "markdown": render_report_markdown,
    "json": render_report_json,
}


def _load_answers_file(path: str) -> dict[str, str]:
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read answers file {path!r}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError("answers file must contain a JSON object mapping question IDs to answers")
    return raw


def _prompt_answers(
    questions: list[dict],
    input_fn: Callable[[str], str] = input,
    out: TextIO = sys.stdout,
) -> dict[str, str]:
    answers: dict[str, str] = {}
    out.write("Answer each question with yes, partly, no, or na.\n\n")
    for q in questions:
        out.write(f"[{q['id']}] ({q['category']}) {q['text']}\n")
        while True:
            try:
                raw = input_fn("  Answer [yes/partly/no/na]: ")
            except EOFError as exc:
                raise ValueError("interactive input ended before all questions were answered") from exc
            try:
                answers[q["id"]] = normalize_answer(raw)
                break
            except ValueError as exc:
                out.write(f"  {exc}\n")
    return answers


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dpdp-check",
        description="20-question DPDP readiness self-check (engineering tool, not legal advice).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    q_cmd = sub.add_parser("questions", help="print the 20 readiness questions")
    q_cmd.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="output format (default: text)",
    )

    run_cmd = sub.add_parser("run", help="score answers and print a readiness report")
    run_cmd.add_argument(
        "--answers",
        help="path to JSON file mapping question IDs (Q01..Q20) to yes/partly/no/na",
    )
    run_cmd.add_argument(
        "--format",
        choices=sorted(FORMATTERS),
        default="text",
        help="report format (default: text)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2

    try:
        questions = load_questions()
        if args.cmd == "questions":
            if args.format == "json":
                print(json.dumps(questions, indent=2, ensure_ascii=False))
            else:
                for q in questions:
                    ref = f" [{q['reference']}]" if q.get("reference") else ""
                    print(f"{q['id']} ({q['category']}, w={q['weight']}){ref}: {q['text']}")
            return 0

        if args.cmd == "run":
            if args.answers:
                answers = _load_answers_file(args.answers)
            else:
                answers = _prompt_answers(questions)
            result = score_answers(answers, questions)
            print(FORMATTERS[args.format](result))
            return 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0
