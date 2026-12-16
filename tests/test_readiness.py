import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from dpdp_readiness_check import (
    CATEGORIES,
    TOOLS,
    load_questions,
    render_report_json,
    render_report_markdown,
    render_report_text,
    score_answers,
)
from dpdp_readiness_check.cli import _prompt_answers, main

ROOT = Path(__file__).resolve().parent.parent


def test_questions_schema():
    qs = load_questions()
    assert len(qs) == 20
    ids = [q["id"] for q in qs]
    assert ids == [f"Q{i:02d}" for i in range(1, 21)]
    seen_cats = set()
    for q in qs:
        assert q["category"] in CATEGORIES
        seen_cats.add(q["category"])
        assert q["weight"] in (1, 2, 3)
        assert q["text"].strip()
        assert q["why_it_matters"].strip()
        assert q["next_step"].strip()
        assert q["tool"] in TOOLS
    assert seen_cats == set(CATEGORIES)


def test_scoring_edges_and_na_reweighting():
    qs = load_questions()
    assert score_answers({q["id"]: "yes" for q in qs}, qs)["score"] == 100.0
    assert score_answers({q["id"]: "yes" for q in qs}, qs)["level"] == "Ready to review with a professional"
    assert score_answers({q["id"]: "no" for q in qs}, qs)["score"] == 0.0
    assert score_answers({q["id"]: "no" for q in qs}, qs)["level"] == "Not started"
    assert score_answers({q["id"]: "na" for q in qs}, qs)["score"] == 0.0

    # Mark 18 questions N/A; remaining Q01 (w=3, yes) and Q02 (w=3, no) => 50.0%
    ans = {q["id"]: "na" for q in qs}
    ans["Q01"] = "yes"
    ans["Q02"] = "no"
    res = score_answers(ans, qs)
    assert res["applicable_questions"] == 2
    assert res["na_questions"] == 18
    assert res["score"] == 50.0
    assert res["level"] == "Developing"
    assert [g["id"] for g in res["top_gaps"]] == ["Q02"]


def test_gap_ranking_and_ties():
    qs = load_questions()
    # Two weight-3 "no" gaps (Q01, Q02) and two weight-2 "no" gaps (Q03, Q05); all others yes
    ans = {q["id"]: "yes" for q in qs}
    ans["Q05"] = "no"
    ans["Q03"] = "no"
    ans["Q02"] = "no"
    ans["Q01"] = "no"
    ans["Q10"] = "partly"  # weight 3 * 0.5 = shortfall 1.5
    res = score_answers(ans, qs)
    assert [g["id"] for g in res["top_gaps"]] == ["Q01", "Q02", "Q03", "Q05", "Q10"]


def test_invalid_inputs_rejected():
    with pytest.raises(ValueError, match="unknown question"):
        score_answers({"Q99": "yes"})
    with pytest.raises(ValueError, match="invalid answer"):
        score_answers({"Q01": "maybe"})


def test_cli_noninteractive_and_formats(tmp_path, capsys):
    qs = load_questions()
    ans = {q["id"]: ("yes" if i % 2 == 0 else "partly") for i, q in enumerate(qs)}
    ans["Q10"] = "no"
    ans_path = tmp_path / "answers.json"
    ans_path.write_text(json.dumps(ans), encoding="utf-8")

    assert main(["questions"]) == 0
    assert "Q01" in capsys.readouterr().out

    for fmt in ("text", "markdown", "json"):
        assert main(["run", "--answers", str(ans_path), "--format", fmt]) == 0
        out = capsys.readouterr().out
        if fmt == "json":
            parsed = json.loads(out)
            assert parsed["applicable_questions"] == 20
        elif fmt == "markdown":
            assert "# DPDP Readiness Self-Check Report" in out
        else:
            assert "DPDP Readiness Self-Check Report" in out

    # Bad file -> exit code 2 without traceback
    assert main(["run", "--answers", str(tmp_path / "missing.json")]) == 2
    assert "error:" in capsys.readouterr().err


def test_interactive_prompts():
    qs = load_questions()
    answers_iter = iter(["yes"] * len(qs))
    from io import StringIO
    out = StringIO()
    collected = _prompt_answers(qs, input_fn=lambda _: next(answers_iter), out=out)
    assert len(collected) == 20
    assert all(v == "yes" for v in collected.values())


def test_web_build_and_js_parity():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    qs = load_questions()
    for q in qs:
        assert q["id"] in html
    assert not re.search(r'<script[^>]+src=', html, re.I)
    assert not re.search(r'<link[^>]+href=["\']https?://', html, re.I)

    node = shutil.which("node")
    if node is None:
        pytest.skip("node not installed")

    m = re.search(r"<script>(.*)</script>", html, re.S)
    assert m is not None
    script_body = m.group(1)

    vectors = [
        {q["id"]: "yes" for q in qs},
        {q["id"]: "no" for q in qs},
        {q["id"]: ("na" if i < 5 else ("partly" if i % 2 else "yes")) for i, q in enumerate(qs)},
        {q["id"]: ("no" if q["weight"] == 3 else "partly") for q in qs},
    ]
    js_runner = (
        script_body
        + "\nconst vectors = "
        + json.dumps(vectors)
        + ";\nconsole.log(JSON.stringify(vectors.map(v => scoreAnswers(v, QUESTIONS))));\n"
    )
    proc = subprocess.run([node, "-e", js_runner], capture_output=True, text=True, check=True)
    js_results = json.loads(proc.stdout)

    for vec, js_res in zip(vectors, js_results):
        py_res = score_answers(vec, qs)
        assert js_res["score"] == py_res["score"]
        assert js_res["level"] == py_res["level"]
        assert js_res["earned"] == py_res["earned"]
        assert js_res["possible"] == py_res["possible"]
        assert [g["id"] for g in js_res["top_gaps"]] == [g["id"] for g in py_res["top_gaps"]]
        assert [c["score"] for c in js_res["categories"]] == [c["score"] for c in py_res["categories"]]


def test_web_privacy_and_copy_rules():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    low = html.lower()
    assert "runs locally in your browser; nothing is sent anywhere" in low
    assert "this is an engineering tool, not legal advice." in low
    for forbidden in ("expert", "specialist", "certified", "authority", "dpdp-compliant", "nightowlschool.com"):
        assert forbidden not in low, f"forbidden word found in web/index.html: {forbidden}"
    assert "renderMarkdownSummary" in html
    assert "@media print" in html
