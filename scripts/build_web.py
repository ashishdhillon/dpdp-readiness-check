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
      --accent-dark: #1e40af;
      --accent-soft: #eff6ff;
      --ok: #15803d;
      --ok-soft: #dcfce7;
      --warn: #b45309;
      --warn-soft: #fef3c7;
      --bad: #b91c1c;
      --bad-soft: #fee2e2;
      --shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 1.5rem 1rem 3.5rem;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }
    main { max-width: 920px; margin: 0 auto; }
    header, section, fieldset {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 1.25rem 1.35rem;
      margin-bottom: 1rem;
      box-shadow: var(--shadow);
    }
    header h1 { margin: 0 0 0.4rem; font-size: 1.7rem; letter-spacing: -0.02em; }
    h2 { margin: 0 0 0.75rem; font-size: 1.18rem; }
    .badge-row { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.65rem; }
    .badge {
      display: inline-block;
      font-size: 0.8rem;
      font-weight: 600;
      padding: 0.2rem 0.6rem;
      border-radius: 999px;
      background: var(--accent-soft);
      color: var(--accent-dark);
      border: 1px solid #bfdbfe;
    }
    .badge.privacy { background: var(--ok-soft); color: var(--ok); border-color: #bbf7d0; }
    .notice {
      background: var(--warn-soft);
      border-left: 4px solid var(--warn);
      color: #78350f;
      padding: 0.75rem 1rem;
      margin: 0.8rem 0 0;
      border-radius: 4px;
      font-size: 0.93rem;
    }
    .meta { color: var(--muted); font-size: 0.9rem; margin: 0.25rem 0 0; }
    .score-header {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: 0.75rem;
    }
    .score-big { font-size: 1.9rem; font-weight: 800; margin: 0.15rem 0; }
    .level-pill {
      display: inline-block;
      padding: 0.25rem 0.75rem;
      border-radius: 999px;
      font-size: 0.88rem;
      font-weight: 700;
    }
    .level-ready { background: var(--ok-soft); color: var(--ok); }
    .level-dev { background: var(--accent-soft); color: var(--accent-dark); }
    .level-early { background: var(--warn-soft); color: var(--warn); }
    .level-none { background: var(--bad-soft); color: var(--bad); }
    .bar-track {
      width: 100%;
      height: 10px;
      background: #e2e8f0;
      border-radius: 999px;
      overflow: hidden;
      margin: 0.6rem 0 0.75rem;
    }
    .bar-fill {
      height: 100%;
      width: 0%;
      background: var(--accent);
      transition: width 0.2s ease;
    }
    .cat-bar-track {
      width: 110px;
      height: 8px;
      background: #e2e8f0;
      border-radius: 999px;
      overflow: hidden;
      display: inline-block;
      vertical-align: middle;
      margin-right: 0.5rem;
    }
    .cat-bar-fill { height: 100%; background: var(--accent); }
    table { width: 100%; border-collapse: collapse; margin-top: 0.5rem; }
    th, td { text-align: left; padding: 0.5rem 0.5rem; border-bottom: 1px solid var(--border); font-size: 0.94rem; }
    th.num, td.num { text-align: right; white-space: nowrap; }
    .toolbar {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }
    .actions, .presets, .filters {
      display: flex;
      gap: 0.55rem;
      flex-wrap: wrap;
      align-items: center;
    }
    .group-label {
      font-size: 0.85rem;
      font-weight: 700;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.03em;
      margin-right: 0.25rem;
    }
    button, .file-btn {
      background: var(--accent);
      color: #ffffff;
      border: 1px solid transparent;
      border-radius: 7px;
      padding: 0.52rem 0.9rem;
      font-size: 0.92rem;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }
    button:hover, .file-btn:hover { background: var(--accent-dark); }
    button.secondary, .file-btn.secondary {
      background: #f1f5f9;
      color: var(--text);
      border-color: var(--border);
    }
    button.secondary:hover, .file-btn.secondary:hover { background: #e2e8f0; }
    button.chip {
      background: #ffffff;
      color: var(--text);
      border: 1px solid var(--border);
      padding: 0.35rem 0.7rem;
      font-size: 0.85rem;
      border-radius: 999px;
    }
    button.chip[aria-pressed="true"] {
      background: var(--accent);
      color: #ffffff;
      border-color: var(--accent);
    }
    button:focus-visible, input:focus-visible, a:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }
    .status-msg {
      min-height: 1.35rem;
      font-size: 0.88rem;
      font-weight: 600;
      color: var(--ok);
      margin: 0;
    }
    fieldset { border: 1px solid var(--border); }
    fieldset.hidden { display: none; }
    legend { font-weight: 700; padding: 0 0.45rem; font-size: 0.98rem; }
    .q-why { color: var(--muted); font-size: 0.91rem; margin: 0.35rem 0 0.75rem; }
    .options {
      display: flex;
      flex-wrap: wrap;
      gap: 0.65rem;
    }
    .options label {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      padding: 0.38rem 0.75rem;
      border: 1px solid var(--border);
      border-radius: 7px;
      cursor: pointer;
      font-size: 0.92rem;
      background: #ffffff;
    }
    .options label:has(input:checked) {
      border-color: var(--accent);
      background: var(--accent-soft);
      font-weight: 600;
    }
    .gap-card {
      border-top: 1px solid var(--border);
      padding-top: 0.75rem;
      margin-top: 0.75rem;
    }
    .gap-card p { margin: 0.3rem 0; font-size: 0.93rem; }
    a { color: var(--accent); }
    footer {
      text-align: center;
      color: var(--muted);
      font-size: 0.86rem;
      margin-top: 1.5rem;
    }
    @media (max-width: 640px) {
      .cat-bar-track { display: none; }
      header, section, fieldset { padding: 1rem; }
    }
    @media print {
      body { background: #ffffff; padding: 0; }
      header, section { box-shadow: none; border-color: #94a3b8; break-inside: avoid; }
      .no-print, #quiz-form { display: none !important; }
    }
  </style>
</head>
<body>
  <main>
    <header>
      <div class="badge-row">
        <span class="badge privacy">Runs locally in your browser; nothing is sent anywhere</span>
        <span class="badge">20 Questions · 7 Categories · Zero Dependencies</span>
      </div>
      <h1>DPDP Readiness Self-Check</h1>
      <p style="margin: 0;">Helps you check, track, and prepare engineering systems for India's DPDP Act, 2023 and DPDP Rules, 2025. Runs locally in your browser; nothing is sent anywhere, and no cookies or analytics are used.</p>
      <p class="notice"><strong>Not legal advice:</strong> This is an engineering tool, not legal advice. Check the Act and Rules text and talk to a privacy or legal professional before relying on it.</p>
    </header>

    <section id="results" aria-live="polite">
      <div class="score-header">
        <div>
          <h2 style="margin-bottom: 0.2rem;">Readiness Summary</h2>
          <p class="score-big" id="score-value">0.0 / 100 — Not started</p>
        </div>
        <span id="level-pill" class="level-pill level-none">Not started</span>
      </div>
      <div class="bar-track" aria-hidden="true"><div class="bar-fill" id="overall-bar"></div></div>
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

    <section class="toolbar no-print" aria-label="Presets and export controls">
      <div class="presets">
        <span class="group-label">Demo presets:</span>
        <button type="button" class="chip" id="preset-startup">Early-Stage AI Startup</button>
        <button type="button" class="chip" id="preset-rag">Mid-Stage SaaS + RAG</button>
        <button type="button" class="chip" id="preset-strong">Strong Baseline</button>
        <button type="button" class="chip" id="btn-reset">Reset all to No</button>
      </div>
      <div class="actions">
        <button type="button" id="btn-copy-md">Copy Markdown summary</button>
        <button type="button" id="btn-export" class="secondary">Download answers JSON</button>
        <label class="file-btn secondary" for="file-import">Import answers JSON
          <input type="file" id="file-import" accept=".json,application/json" style="display:none;">
        </label>
        <button type="button" id="btn-print" class="secondary">Print / Save PDF</button>
      </div>
      <p id="status-msg" class="status-msg" aria-live="polite"></p>
      <div class="filters" id="category-filters" role="group" aria-label="Filter questions by category"></div>
    </section>

    <form id="quiz-form" aria-label="DPDP readiness questions"></form>

    <footer>
      Open-source tool: <a href="https://github.com/ashishdhillon/dpdp-readiness-check" target="_blank" rel="noopener noreferrer">ashishdhillon/dpdp-readiness-check</a> · Runs locally in your browser; nothing is sent anywhere.
    </footer>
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

    const PRESETS = {
      startup: {
        Q01: "partly", Q02: "no", Q03: "no", Q04: "no", Q05: "no", Q06: "partly",
        Q07: "yes", Q08: "partly", Q09: "no", Q10: "no", Q11: "no", Q12: "partly",
        Q13: "no", Q14: "no", Q15: "na", Q16: "na", Q17: "no", Q18: "partly",
        Q19: "no", Q20: "no",
      },
      rag: {
        Q01: "yes", Q02: "yes", Q03: "partly", Q04: "partly", Q05: "partly", Q06: "yes",
        Q07: "yes", Q08: "yes", Q09: "partly", Q10: "partly", Q11: "no", Q12: "yes",
        Q13: "partly", Q14: "no", Q15: "na", Q16: "na", Q17: "partly", Q18: "yes",
        Q19: "partly", Q20: "partly",
      },
      strong: {
        Q01: "yes", Q02: "yes", Q03: "yes", Q04: "yes", Q05: "yes", Q06: "yes",
        Q07: "yes", Q08: "yes", Q09: "yes", Q10: "yes", Q11: "partly", Q12: "yes",
        Q13: "yes", Q14: "partly", Q15: "na", Q16: "na", Q17: "yes", Q18: "yes",
        Q19: "yes", Q20: "partly",
      },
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

    function renderMarkdownSummary(res) {
      const lines = [
        "# DPDP Readiness Self-Check Report",
        "",
        "> This is an engineering tool, not legal advice. Check the Act and Rules text and talk to a privacy or legal professional before relying on it.",
        "",
        `- **Overall score:** ${res.score.toFixed(1)} / 100 (${res.level})`,
        `- **Applicable questions:** ${res.applicable_questions} / ${res.total_questions} (yes=${res.counts.yes}, partly=${res.counts.partly}, no=${res.counts.no}, na=${res.counts.na})`,
        "",
        "## Category Breakdown",
        "",
        "| Category | Score | Points |",
        "| --- | ---: | ---: |",
      ];
      for (const cat of res.categories) {
        const sc = cat.score === null ? "n/a" : `${cat.score.toFixed(1)}%`;
        lines.push(`| ${cat.category} | ${sc} | ${cat.earned} / ${cat.possible} |`);
      }
      lines.push("", "## Top 5 Gaps", "");
      if (res.top_gaps.length === 0) {
        lines.push("No gaps found across applicable questions.");
      } else {
        res.top_gaps.forEach((g, idx) => {
          lines.push(`${idx + 1}. **${g.id}** (${g.category}, answer=${g.answer}, shortfall=${g.shortfall})`);
          lines.push(`   - Next step: ${g.next_step}`);
          lines.push(`   - Tool: [${g.tool}](${g.tool_url})`);
        });
      }
      return lines.join("\\n");
    }

    if (typeof document !== "undefined") {
      const state = {};
      for (const q of QUESTIONS) state[q.id] = "no";
      let activeFilter = "ALL";

      const form = document.getElementById("quiz-form");
      const fieldsets = [];
      for (const q of QUESTIONS) {
        const fs = document.createElement("fieldset");
        fs.dataset.category = q.category;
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
        fieldsets.push(fs);
      }

      const filtersEl = document.getElementById("category-filters");
      const filterLabel = document.createElement("span");
      filterLabel.className = "group-label";
      filterLabel.textContent = "Filter:";
      filtersEl.appendChild(filterLabel);

      const filterButtons = [];
      for (const cat of ["ALL", ...CATEGORIES]) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "chip";
        btn.textContent = cat === "ALL" ? `All (${QUESTIONS.length})` : cat;
        btn.setAttribute("aria-pressed", cat === "ALL" ? "true" : "false");
        btn.addEventListener("click", () => {
          activeFilter = cat;
          for (const b of filterButtons) {
            b.setAttribute("aria-pressed", b === btn ? "true" : "false");
          }
          for (const fs of fieldsets) {
            fs.classList.toggle("hidden", activeFilter !== "ALL" && fs.dataset.category !== activeFilter);
          }
        });
        filtersEl.appendChild(btn);
        filterButtons.push(btn);
      }

      function setStatus(msg, isError) {
        const el = document.getElementById("status-msg");
        el.style.color = isError ? "var(--bad)" : "var(--ok)";
        el.textContent = msg;
      }

      function applyState(newAnswers, label) {
        for (const q of QUESTIONS) {
          const raw = String(newAnswers[q.id] || "no").trim().toLowerCase();
          const val = raw === "n/a" ? "na" : (ANSWER_FACTORS[raw] !== undefined ? raw : "no");
          state[q.id] = val;
          const radio = form.querySelector(`input[name="${q.id}"][value="${val}"]`);
          if (radio) radio.checked = true;
        }
        render();
        if (label) setStatus(label, false);
      }

      function render() {
        const res = scoreAnswers(state, QUESTIONS);
        document.getElementById("score-value").textContent = `${res.score.toFixed(1)} / 100 — ${res.level}`;
        document.getElementById("overall-bar").style.width = `${Math.min(100, Math.max(0, res.score))}%`;

        const pill = document.getElementById("level-pill");
        pill.textContent = res.level;
        pill.className = "level-pill " + (
          res.score >= 80 ? "level-ready" :
          res.score >= 50 ? "level-dev" :
          res.score >= 25 ? "level-early" : "level-none"
        );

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
          if (cat.score !== null) {
            const track = document.createElement("span");
            track.className = "cat-bar-track";
            const fill = document.createElement("span");
            fill.className = "cat-bar-fill";
            fill.style.width = `${Math.min(100, Math.max(0, cat.score))}%`;
            track.appendChild(fill);
            tdScore.appendChild(track);
            tdScore.appendChild(document.createTextNode(`${cat.score.toFixed(1)}%`));
          } else {
            tdScore.textContent = "n/a";
          }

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

      document.getElementById("preset-startup").addEventListener("click", () => {
        applyState(PRESETS.startup, "Loaded preset: Early-Stage AI Startup.");
      });
      document.getElementById("preset-rag").addEventListener("click", () => {
        applyState(PRESETS.rag, "Loaded preset: Mid-Stage SaaS + RAG.");
      });
      document.getElementById("preset-strong").addEventListener("click", () => {
        applyState(PRESETS.strong, "Loaded preset: Strong Baseline.");
      });
      document.getElementById("btn-reset").addEventListener("click", () => {
        const blank = {};
        for (const q of QUESTIONS) blank[q.id] = "no";
        applyState(blank, "Reset all 20 questions to No.");
      });

      document.getElementById("btn-copy-md").addEventListener("click", async () => {
        const md = renderMarkdownSummary(scoreAnswers(state, QUESTIONS));
        try {
          await navigator.clipboard.writeText(md);
          setStatus("Copied Markdown summary to clipboard.", false);
        } catch (err) {
          const ta = document.createElement("textarea");
          ta.value = md;
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          document.body.removeChild(ta);
          setStatus("Copied Markdown summary to clipboard.", false);
        }
      });

      document.getElementById("btn-export").addEventListener("click", () => {
        const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "dpdp-answers.json";
        a.click();
        URL.revokeObjectURL(url);
        setStatus("Downloaded dpdp-answers.json.", false);
      });

      document.getElementById("file-import").addEventListener("change", (ev) => {
        const file = ev.target.files && ev.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          try {
            const parsed = JSON.parse(String(reader.result || "{}"));
            if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
              throw new Error("Expected a JSON object mapping Q01..Q20 to answers.");
            }
            applyState(parsed, `Imported answers from ${file.name}.`);
          } catch (err) {
            setStatus(`Could not import JSON: ${err.message}`, true);
          }
        };
        reader.readAsText(file);
        ev.target.value = "";
      });

      document.getElementById("btn-print").addEventListener("click", () => {
        window.print();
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
