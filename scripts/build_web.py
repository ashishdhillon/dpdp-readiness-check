"""Build the self-contained web/index.html from src/dpdp_readiness_check/questions.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from dpdp_readiness_check.scoring import CATEGORIES, TOOLS, load_questions  # noqa: E402

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>DPDP Readiness Self-Check</title>
  <style>
    :root {
      --bg: #f8fafc;
      --card: #ffffff;
      --text: #0f172a;
      --muted: #475569;
      --border: #cbd5e1;
      --accent: #1d4ed8;
      --accent-soft: #eff6ff;
      --ok: #166534;
      --warn: #92400e;
      --bad: #991b1b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 1.5rem 1rem 3rem;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    main { max-width: 860px; margin: 0 auto; }
    header, section, fieldset {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1.25rem;
      margin-bottom: 1rem;
    }
    h1 { margin: 0 0 0.5rem; font-size: 1.6rem; }
    h2 { margin: 0 0 0.75rem; font-size: 1.2rem; }
    .notice {
      background: var(--accent-soft);
      border-left: 4px solid var(--accent);
      padding: 0.75rem 1rem;
      margin: 0.75rem 0 0;
      font-size: 0.95rem;
    }
    .meta { color: var(--muted); font-size: 0.9rem; margin: 0.25rem 0 0; }
    fieldset { border: 1px solid var(--border); }
    legend { font-weight: 600; padding: 0 0.4rem; }
    .q-why { color: var(--muted); font-size: 0.92rem; margin: 0.35rem 0 0.75rem; }
    .options {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
    }
    .options label {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      padding: 0.35rem 0.65rem;
      border: 1px solid var(--border);
      border-radius: 6px;
      cursor: pointer;
    }
    .options input:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
    .actions { display: flex; gap: 0.75rem; flex-wrap: wrap; margin: 1rem 0; }
    button {
      background: var(--accent);
      color: #ffffff;
      border: 0;
      border-radius: 6px;
      padding: 0.6rem 1rem;
      font-size: 1rem;
      cursor: pointer;
    }
    button.secondary {
      background: #e2e8f0;
      color: var(--text);
    }
    table { width: 100%; border-collapse: collapse; margin-top: 0.5rem; }
    th, td { text-align: left; padding: 0.45rem 0.5rem; border-bottom: 1px solid var(--border); }
    th.num, td.num { text-align: right; }
    .score-big { font-size: 1.8rem; font-weight: 700; margin: 0.25rem 0; }
    .gap-card {
      border-top: 1px solid var(--border);
      padding-top: 0.75rem;
      margin-top: 0.75rem;
    }
    a { color: var(--accent); }
  </style>
</head>
<body>
  <main>
    <header>
      <h1>DPDP Readiness Self-Check</h1>
      <p>20 engineering questions across 7 categories. Runs entirely in your browser; nothing is sent anywhere, and no cookies or analytics are used.</p>
      <p class="notice">This is an engineering tool, not legal advice. Check the Act and Rules text and talk to a privacy or legal professional before relying on it.</p>
    </header>

    <section id="results" aria-live="polite">
      <h2>Summary</h2>
      <p class="score-big" id="score-value">0.0 / 100 — Not started</p>
      <p class="meta" id="score-counts"></p>
      <table>
        <thead>
          <tr><th>Category</th><th class="num">Score</th><th class="num">Points</th></tr>
        </thead>
        <tbody id="category-rows"></tbody>
      </table>
      <h2 style="margin-top: 1.25rem;">Top 5 Gaps</h2>
      <div id="gaps-list"></div>
    </section>

    <div class="actions">
      <button type="button" id="btn-reset" class="secondary">Reset all to No</button>
      <button type="button" id="btn-export">Download answers JSON</button>
    </div>

    <form id="quiz-form" aria-label="DPDP readiness questions"></form>
  </main>

  <script>
    const QUESTIONS = __QUESTIONS_JSON__;
    const CATEGORIES = __CATEGORIES_JSON__;
    const TOOLS = __TOOLS_JSON__;

    const ANSWER_FACTORS = {
      yes: 1.0,
      partly: 0.5,
      no: 0.0,
      na: null,
    };

    function levelForScore(score) {
      if (score >= 80.0) return "Ready to review with a professional";
      if (score >= 50.0) return "Developing";
      if (score >= 25.0) return "Early";
      return "Not started";
    }

    function roundTo(value, decimals) {
      const factor = Math.pow(10, decimals);
      const scaled = value * factor;
      const floor = Math.floor(scaled);
      const diff = scaled - floor;
      if (Math.abs(diff - 0.5) < 1e-12) {
        return (floor % 2 === 0 ? floor : floor + 1) / factor;
      }
      return Math.round(scaled) / factor;
    }

    function scoreAnswers(answers, questions) {
      let earned = 0.0;
      let possible = 0.0;
      let applicable = 0;
      let naCount = 0;
      const counts = { yes: 0, partly: 0, no: 0, na: 0 };
      const catStats = {};
      for (const cat of CATEGORIES) {
        catStats[cat] = { earned: 0.0, possible: 0.0, applicable: 0, na: 0 };
      }
      const gaps = [];

      for (const q of questions) {
        const raw = (answers[q.id] || "no").trim().toLowerCase();
        const ans = raw === "n/a" ? "na" : raw;
        const factor = ANSWER_FACTORS[ans];
        counts[ans] += 1;
        const weight = Number(q.weight);
        if (!catStats[q.category]) {
          catStats[q.category] = { earned: 0.0, possible: 0.0, applicable: 0, na: 0 };
        }
        if (factor === null) {
          naCount += 1;
          catStats[q.category].na += 1;
          continue;
        }
        applicable += 1;
        earned += weight * factor;
        possible += weight;
        catStats[q.category].applicable += 1;
        catStats[q.category].earned += weight * factor;
        catStats[q.category].possible += weight;

        if (factor < 1.0) {
          const shortfall = roundTo(weight * (1.0 - factor), 4);
          const toolInfo = TOOLS[q.tool] || { url: "" };
          gaps.push({
            id: q.id,
            category: q.category,
            text: q.text,
            answer: ans,
            weight: weight,
            shortfall: shortfall,
            reference: q.reference || "",
            next_step: q.next_step,
            tool: q.tool,
            tool_url: toolInfo.url,
          });
        }
      }

      const overall = possible > 0 ? roundTo((earned / possible) * 100.0, 1) : 0.0;
      const level = levelForScore(overall);
      const categories = CATEGORIES.map((cat) => {
        const st = catStats[cat];
        return {
          category: cat,
          score: st.possible > 0 ? roundTo((st.earned / st.possible) * 100.0, 1) : null,
          earned: roundTo(st.earned, 2),
          possible: roundTo(st.possible, 2),
          applicable_count: st.applicable,
          na_count: st.na,
        };
      });

      gaps.sort((a, b) => {
        if (b.shortfall !== a.shortfall) return b.shortfall - a.shortfall;
        if (b.weight !== a.weight) return b.weight - a.weight;
        return a.id.localeCompare(b.id);
      });

      return {
        score: overall,
        level: level,
        earned: roundTo(earned, 2),
        possible: roundTo(possible, 2),
        total_questions: questions.length,
        applicable_questions: applicable,
        na_questions: naCount,
        counts: counts,
        categories: categories,
        top_gaps: gaps.slice(0, 5),
      };
    }

    if (typeof document !== "undefined") {
      const state = {};
      for (const q of QUESTIONS) state[q.id] = "no";

      const form = document.getElementById("quiz-form");
      for (const q of QUESTIONS) {
        const fs = document.createElement("fieldset");
        const legend = document.createElement("legend");
        legend.textContent = `${q.id} (${q.category}, weight ${q.weight}): ${q.text}`;
        fs.appendChild(legend);

        const why = document.createElement("p");
        why.className = "q-why";
        why.textContent = q.why_it_matters + (q.reference ? ` (${q.reference})` : "");
        fs.appendChild(why);

        const opts = document.createElement("div");
        opts.className = "options";
        for (const [val, labelText] of [["yes", "Yes"], ["partly", "Partly"], ["no", "No"], ["na", "Not applicable"]]) {
          const lbl = document.createElement("label");
          const inp = document.createElement("input");
          inp.type = "radio";
          inp.name = q.id;
          inp.value = val;
          inp.checked = val === "no";
          inp.addEventListener("change", () => {
            state[q.id] = val;
            render();
          });
          lbl.appendChild(inp);
          lbl.appendChild(document.createTextNode(labelText));
          opts.appendChild(lbl);
        }
        fs.appendChild(opts);
        form.appendChild(fs);
      }

      function render() {
        const res = scoreAnswers(state, QUESTIONS);
        document.getElementById("score-value").textContent = `${res.score.toFixed(1)} / 100 — ${res.level}`;
        document.getElementById("score-counts").textContent =
          `Applicable: ${res.applicable_questions} / ${res.total_questions} ` +
          `(yes=${res.counts.yes}, partly=${res.counts.partly}, no=${res.counts.no}, na=${res.counts.na})`;

        const tbody = document.getElementById("category-rows");
        tbody.innerHTML = "";
        for (const cat of res.categories) {
          const tr = document.createElement("tr");
          const tdName = document.createElement("td");
          tdName.textContent = cat.category;
          const tdScore = document.createElement("td");
          tdScore.className = "num";
          tdScore.textContent = cat.score === null ? "n/a" : `${cat.score.toFixed(1)}%`;
          const tdPts = document.createElement("td");
          tdPts.className = "num";
          tdPts.textContent = `${cat.earned} / ${cat.possible}`;
          tr.appendChild(tdName);
          tr.appendChild(tdScore);
          tr.appendChild(tdPts);
          tbody.appendChild(tr);
        }

        const gapsEl = document.getElementById("gaps-list");
        gapsEl.innerHTML = "";
        if (res.top_gaps.length === 0) {
          const p = document.createElement("p");
          p.textContent = "No gaps found across applicable questions.";
          gapsEl.appendChild(p);
        } else {
          res.top_gaps.forEach((gap, idx) => {
            const div = document.createElement("div");
            div.className = "gap-card";
            const title = document.createElement("strong");
            title.textContent = `${idx + 1}. ${gap.id} (${gap.category}, answer=${gap.answer}, shortfall=${gap.shortfall})`;
            div.appendChild(title);
            const step = document.createElement("p");
            step.textContent = `Next step: ${gap.next_step}`;
            div.appendChild(step);
            const toolP = document.createElement("p");
            toolP.textContent = "Tool: ";
            const a = document.createElement("a");
            a.href = gap.tool_url;
            a.target = "_blank";
            a.rel = "noopener noreferrer";
            a.textContent = gap.tool;
            toolP.appendChild(a);
            div.appendChild(toolP);
            gapsEl.appendChild(div);
          });
        }
      }

      document.getElementById("btn-reset").addEventListener("click", () => {
        for (const q of QUESTIONS) {
          state[q.id] = "no";
          const radio = form.querySelector(`input[name="${q.id}"][value="no"]`);
          if (radio) radio.checked = true;
        }
        render();
      });

      document.getElementById("btn-export").addEventListener("click", () => {
        const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "dpdp-answers.json";
        a.click();
        URL.revokeObjectURL(url);
      });

      render();
    }
  </script>
</body>
</html>
"""


def build() -> Path:
    questions = load_questions()
    html = (
        HTML_TEMPLATE.replace("__QUESTIONS_JSON__", json.dumps(questions, ensure_ascii=False))
        .replace("__CATEGORIES_JSON__", json.dumps(CATEGORIES, ensure_ascii=False))
        .replace("__TOOLS_JSON__", json.dumps(TOOLS, ensure_ascii=False))
    )
    out = ROOT / "web" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    written = build()
    print(f"built {written}")
