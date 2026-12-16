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

HTML_TEMPLATE = r"""<!DOCTYPE html>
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
    main { max-width: 960px; margin: 0 auto; }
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
    .actions, .presets, .filters, .draft-row {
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
    button.small-btn {
      font-size: 0.8rem;
      padding: 0.25rem 0.6rem;
    }
    button:focus-visible, input:focus-visible, textarea:focus-visible, a:focus-visible {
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
    .draft-row {
      padding-top: 0.5rem;
      border-top: 1px dashed var(--border);
      font-size: 0.88rem;
    }
    .draft-toggle {
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
      font-weight: 600;
      cursor: pointer;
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
    .evidence-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 0.5rem;
      margin-top: 0.75rem;
      padding-top: 0.65rem;
      border-top: 1px solid #e2e8f0;
    }
    @media (min-width: 640px) {
      .evidence-grid { grid-template-columns: 1fr 2fr; }
    }
    .evidence-grid label {
      display: block;
      font-size: 0.8rem;
      font-weight: 600;
      color: var(--muted);
      margin-bottom: 0.2rem;
    }
    .evidence-grid input[type="text"] {
      width: 100%;
      padding: 0.38rem 0.55rem;
      border: 1px solid var(--border);
      border-radius: 6px;
      font-size: 0.86rem;
      font-family: inherit;
      color: var(--text);
    }
    .gaps-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-top: 1.25rem;
    }
    .gap-card {
      border-top: 1px solid var(--border);
      padding-top: 0.75rem;
      margin-top: 0.75rem;
    }
    .gap-top {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.45rem;
    }
    .prio-pill {
      display: inline-block;
      font-size: 0.75rem;
      font-weight: 700;
      padding: 0.14rem 0.5rem;
      border-radius: 999px;
      margin-right: 0.4rem;
    }
    .prio-p1 { background: var(--bad-soft); color: var(--bad); }
    .prio-p2 { background: var(--warn-soft); color: var(--warn); }
    .prio-p3 { background: var(--accent-soft); color: var(--accent-dark); }
    .gap-card p { margin: 0.3rem 0; font-size: 0.93rem; }
    .gap-note {
      background: #f8fafc;
      border-left: 3px solid var(--accent);
      padding: 0.3rem 0.6rem;
      font-size: 0.86rem;
      color: var(--muted);
    }
    .filter-empty {
      background: var(--card);
      border: 1px dashed var(--border);
      border-radius: 10px;
      padding: 1rem;
      color: var(--muted);
      text-align: center;
    }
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
        <span class="badge">20 Questions · 7 Categories · Action Plan &amp; Evidence Notes</span>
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

      <div class="gaps-header">
        <h2 style="margin: 0;" id="gaps-heading">Prioritized Action Plan (Top 5 Gaps)</h2>
        <button type="button" id="btn-toggle-all-gaps" class="secondary small-btn no-print">Show all gaps</button>
      </div>
      <div id="gaps-list"></div>
    </section>

    <section class="toolbar no-print" aria-label="Presets, filters, and export controls">
      <div class="presets">
        <span class="group-label">Demo presets:</span>
        <button type="button" class="chip" id="preset-startup">Early-Stage AI Startup</button>
        <button type="button" class="chip" id="preset-rag">Mid-Stage SaaS + RAG</button>
        <button type="button" class="chip" id="preset-strong">Strong Baseline</button>
        <button type="button" class="chip" id="btn-reset">Reset all to No</button>
      </div>
      <div class="actions">
        <button type="button" id="btn-copy-md">Copy Markdown summary</button>
        <button type="button" id="btn-download-md" class="secondary">Download report (.md)</button>
        <button type="button" id="btn-export" class="secondary">Download CLI answers.json</button>
        <button type="button" id="btn-export-bundle" class="secondary">Download answers + notes JSON</button>
        <label class="file-btn secondary" for="file-import">Import JSON
          <input type="file" id="file-import" accept=".json,application/json" style="display:none;">
        </label>
        <button type="button" id="btn-print" class="secondary">Print / Save PDF</button>
      </div>
      <div class="draft-row">
        <label class="draft-toggle" for="opt-local-save">
          <input type="checkbox" id="opt-local-save">
          <span>Remember draft in this browser (opt-in localStorage)</span>
        </label>
        <button type="button" id="btn-clear-draft" class="secondary small-btn">Clear saved draft</button>
      </div>
      <p id="status-msg" class="status-msg" aria-live="polite"></p>
      <div class="filters" id="status-filters" role="group" aria-label="Filter questions by answer status">
        <span class="group-label">Status:</span>
        <button type="button" class="chip" data-status="all" aria-pressed="true">All (20)</button>
        <button type="button" class="chip" data-status="gaps" aria-pressed="false">Gaps only (No + Partly)</button>
        <button type="button" class="chip" data-status="no" aria-pressed="false">No only</button>
        <button type="button" class="chip" data-status="yes" aria-pressed="false">Yes only</button>
      </div>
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
    const STORAGE_KEY = "dpdp_readiness_draft_v2";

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

    function priorityForShortfall(shortfall) {
      if (shortfall >= 2.5) return { code: "P1", label: "P1 High", cls: "prio-p1" };
      if (shortfall >= 1.5) return { code: "P2", label: "P2 Medium", cls: "prio-p2" };
      return { code: "P3", label: "P3 Low", cls: "prio-p3" };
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
        all_gaps: gaps,
      };
    }

    function renderMarkdownSummary(res, notesMap, includeAllGaps) {
      const notes = notesMap || {};
      const gapList = includeAllGaps ? (res.all_gaps || res.top_gaps) : res.top_gaps;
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
      lines.push("", includeAllGaps ? `## Prioritized Action Plan (${gapList.length} Gaps)` : "## Top 5 Gaps", "");
      if (gapList.length === 0) {
        lines.push("No gaps found across applicable questions.");
      } else {
        gapList.forEach((g, idx) => {
          const pr = priorityForShortfall(g.shortfall).label;
          lines.push(`${idx + 1}. **[${pr}] ${g.id}** (${g.category}, answer=${g.answer}, shortfall=${g.shortfall})`);
          lines.push(`   - Next step: ${g.next_step}`);
          lines.push(`   - Tool: [${g.tool}](${g.tool_url})`);
          const entry = notes[g.id];
          if (entry && (entry.owner || entry.note)) {
            const parts = [];
            if (entry.owner) parts.push(`Owner: ${entry.owner}`);
            if (entry.note) parts.push(`Evidence/Note: ${entry.note}`);
            lines.push(`   - ${parts.join(" | ")}`);
          }
        });
      }
      return lines.join("\n");
    }

    if (typeof document !== "undefined") {
      const state = {};
      const notes = {};
      for (const q of QUESTIONS) {
        state[q.id] = "no";
        notes[q.id] = { owner: "", note: "" };
      }

      let activeCategory = "ALL";
      let activeStatus = "all";
      let showAllGaps = false;

      const form = document.getElementById("quiz-form");
      const statusMsg = document.getElementById("status-msg");
      const filterBar = document.getElementById("category-filters");
      const localSaveToggle = document.getElementById("opt-local-save");

      function setStatus(msg, isError) {
        statusMsg.textContent = msg;
        statusMsg.style.color = isError ? "var(--bad)" : "var(--ok)";
      }

      function persistDraftIfEnabled() {
        try {
          if (localSaveToggle.checked) {
            localStorage.setItem(STORAGE_KEY, JSON.stringify({ answers: state, notes: notes }));
          }
        } catch (_err) {
          // Ignore storage quota or private-mode restrictions
        }
      }

      function loadDraftIfPresent() {
        try {
          const raw = localStorage.getItem(STORAGE_KEY);
          if (!raw) return;
          const parsed = JSON.parse(raw);
          if (parsed && parsed.answers) {
            for (const q of QUESTIONS) {
              const v = parsed.answers[q.id];
              if (v && Object.prototype.hasOwnProperty.call(ANSWER_FACTORS, v)) {
                state[q.id] = v;
              }
            }
          }
          if (parsed && parsed.notes) {
            for (const q of QUESTIONS) {
              const n = parsed.notes[q.id];
              if (n && typeof n === "object") {
                notes[q.id] = { owner: String(n.owner || ""), note: String(n.note || "") };
              }
            }
          }
          localSaveToggle.checked = true;
          setStatus("Restored saved browser draft.", false);
        } catch (_err) {
          // Ignore malformed localStorage
        }
      }

      function buildFilters() {
        filterBar.innerHTML = "";
        const lbl = document.createElement("span");
        lbl.className = "group-label";
        lbl.textContent = "Category:";
        filterBar.appendChild(lbl);

        const allCats = ["ALL", ...CATEGORIES];
        for (const cat of allCats) {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "chip";
          btn.textContent = cat === "ALL" ? "All Categories" : cat;
          btn.setAttribute("aria-pressed", cat === activeCategory ? "true" : "false");
          btn.addEventListener("click", () => {
            activeCategory = cat;
            buildFilters();
            applyQuestionVisibility();
          });
          filterBar.appendChild(btn);
        }
      }

      function applyQuestionVisibility() {
        let visibleCount = 0;
        for (const fs of form.querySelectorAll("fieldset[data-category]")) {
          const qid = fs.dataset.qid;
          const ans = state[qid] || "no";
          const catMatch = activeCategory === "ALL" || fs.dataset.category === activeCategory;
          let statusMatch = true;
          if (activeStatus === "gaps") statusMatch = ans === "no" || ans === "partly";
          else if (activeStatus === "no") statusMatch = ans === "no";
          else if (activeStatus === "yes") statusMatch = ans === "yes";
          const show = catMatch && statusMatch;
          fs.classList.toggle("hidden", !show);
          if (show) visibleCount += 1;
        }
        let emptyEl = document.getElementById("filter-empty-msg");
        if (visibleCount === 0) {
          if (!emptyEl) {
            emptyEl = document.createElement("p");
            emptyEl.id = "filter-empty-msg";
            emptyEl.className = "filter-empty";
            emptyEl.textContent = "No questions match the current status and category filter.";
            form.appendChild(emptyEl);
          }
        } else if (emptyEl) {
          emptyEl.remove();
        }
      }

      function syncFormFromState() {
        for (const q of QUESTIONS) {
          const target = form.querySelector(`input[name="${q.id}"][value="${state[q.id]}"]`);
          if (target) target.checked = true;
          const ownerEl = document.getElementById(`owner-${q.id}`);
          const noteEl = document.getElementById(`note-${q.id}`);
          if (ownerEl) ownerEl.value = notes[q.id].owner || "";
          if (noteEl) noteEl.value = notes[q.id].note || "";
        }
      }

      function applyPayload(payload, message) {
        const ansObj = payload && payload.answers && typeof payload.answers === "object" ? payload.answers : payload;
        const notesObj = payload && payload.notes && typeof payload.notes === "object" ? payload.notes : null;
        for (const q of QUESTIONS) {
          const raw = ansObj && ansObj[q.id] ? String(ansObj[q.id]).trim().toLowerCase() : "no";
          const val = raw === "n/a" ? "na" : raw;
          state[q.id] = Object.prototype.hasOwnProperty.call(ANSWER_FACTORS, val) ? val : "no";
          if (notesObj && notesObj[q.id] && typeof notesObj[q.id] === "object") {
            notes[q.id] = {
              owner: String(notesObj[q.id].owner || ""),
              note: String(notesObj[q.id].note || ""),
            };
          }
        }
        syncFormFromState();
        persistDraftIfEnabled();
        render();
        setStatus(message, false);
      }

      const CHOICES = [
        ["yes", "Yes"],
        ["partly", "Partly"],
        ["no", "No"],
        ["na", "N/A"],
      ];

      for (const q of QUESTIONS) {
        const fs = document.createElement("fieldset");
        fs.id = `card-${q.id}`;
        fs.dataset.category = q.category;
        fs.dataset.qid = q.id;
        const legend = document.createElement("legend");
        legend.textContent = `${q.id} [${q.category}] (weight ${q.weight}): ${q.text}`;
        fs.appendChild(legend);

        const why = document.createElement("p");
        why.className = "q-why";
        why.textContent = q.why_it_matters;
        fs.appendChild(why);

        const opts = document.createElement("div");
        opts.className = "options";
        for (const [value, label] of CHOICES) {
          const lbl = document.createElement("label");
          const input = document.createElement("input");
          input.type = "radio";
          input.name = q.id;
          input.value = value;
          input.checked = value === state[q.id];
          input.addEventListener("change", () => {
            state[q.id] = value;
            persistDraftIfEnabled();
            render();
          });
          lbl.appendChild(input);
          lbl.appendChild(document.createTextNode(label));
          opts.appendChild(lbl);
        }
        fs.appendChild(opts);

        const evGrid = document.createElement("div");
        evGrid.className = "evidence-grid";

        const ownerWrap = document.createElement("div");
        const ownerLbl = document.createElement("label");
        ownerLbl.htmlFor = `owner-${q.id}`;
        ownerLbl.textContent = "Owner / team (optional)";
        const ownerIn = document.createElement("input");
        ownerIn.type = "text";
        ownerIn.id = `owner-${q.id}`;
        ownerIn.placeholder = "e.g. Platform Security";
        ownerIn.addEventListener("input", () => {
          notes[q.id].owner = ownerIn.value.trim();
          persistDraftIfEnabled();
          render();
        });
        ownerWrap.append(ownerLbl, ownerIn);

        const noteWrap = document.createElement("div");
        const noteLbl = document.createElement("label");
        noteLbl.htmlFor = `note-${q.id}`;
        noteLbl.textContent = "Evidence / ticket note (optional)";
        const noteIn = document.createElement("input");
        noteIn.type = "text";
        noteIn.id = `note-${q.id}`;
        noteIn.placeholder = "e.g. Verified in PR #42 or Jira ENG-101";
        noteIn.addEventListener("input", () => {
          notes[q.id].note = noteIn.value.trim();
          persistDraftIfEnabled();
          render();
        });
        noteWrap.append(noteLbl, noteIn);

        evGrid.append(ownerWrap, noteWrap);
        fs.appendChild(evGrid);
        form.appendChild(fs);
      }

      loadDraftIfPresent();
      syncFormFromState();
      buildFilters();

      function render() {
        const res = scoreAnswers(state, QUESTIONS);
        document.getElementById("score-value").textContent =
          `${res.score.toFixed(1)} / 100 — ${res.level}`;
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

        const totalGaps = res.all_gaps.length;
        const shownGaps = showAllGaps ? res.all_gaps : res.top_gaps;
        const toggleBtn = document.getElementById("btn-toggle-all-gaps");
        document.getElementById("gaps-heading").textContent = showAllGaps
          ? `Prioritized Action Plan (All ${totalGaps} Gaps)`
          : `Prioritized Action Plan (Top ${Math.min(5, totalGaps)} of ${totalGaps} Gaps)`;
        toggleBtn.textContent = showAllGaps ? "Show top 5 only" : `Show all gaps (${totalGaps})`;
        toggleBtn.style.display = totalGaps > 5 ? "inline-flex" : "none";

        const gapsEl = document.getElementById("gaps-list");
        gapsEl.innerHTML = "";
        if (shownGaps.length === 0) {
          const p = document.createElement("p");
          p.textContent = "No gaps found across applicable questions.";
          gapsEl.appendChild(p);
        } else {
          shownGaps.forEach((gap, idx) => {
            const pr = priorityForShortfall(gap.shortfall);
            const div = document.createElement("div");
            div.className = "gap-card";

            const top = document.createElement("div");
            top.className = "gap-top";

            const left = document.createElement("div");
            const badge = document.createElement("span");
            badge.className = `prio-pill ${pr.cls}`;
            badge.textContent = pr.label;
            const title = document.createElement("strong");
            title.textContent = `${idx + 1}. ${gap.id} (${gap.category}, answer=${gap.answer}, shortfall=${gap.shortfall})`;
            left.append(badge, title);

            const jumpBtn = document.createElement("button");
            jumpBtn.type = "button";
            jumpBtn.className = "secondary small-btn no-print";
            jumpBtn.textContent = "Jump to question";
            jumpBtn.addEventListener("click", () => {
              activeCategory = "ALL";
              activeStatus = "all";
              buildFilters();
              document.querySelectorAll("#status-filters button[data-status]").forEach((b) => {
                b.setAttribute("aria-pressed", b.dataset.status === "all" ? "true" : "false");
              });
              applyQuestionVisibility();
              const card = document.getElementById(`card-${gap.id}`);
              if (card) {
                card.scrollIntoView({ behavior: "smooth", block: "center" });
                const firstRadio = card.querySelector("input[type=radio]");
                if (firstRadio) firstRadio.focus();
              }
            });

            top.append(left, jumpBtn);
            div.appendChild(top);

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

            const entry = notes[gap.id];
            if (entry && (entry.owner || entry.note)) {
              const noteP = document.createElement("p");
              noteP.className = "gap-note";
              const parts = [];
              if (entry.owner) parts.push(`Owner: ${entry.owner}`);
              if (entry.note) parts.push(`Note: ${entry.note}`);
              noteP.textContent = parts.join(" · ");
              div.appendChild(noteP);
            }

            gapsEl.appendChild(div);
          });
        }
        applyQuestionVisibility();
      }

      document.getElementById("btn-toggle-all-gaps").addEventListener("click", () => {
        showAllGaps = !showAllGaps;
        render();
      });

      document.querySelectorAll("#status-filters button[data-status]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeStatus = btn.dataset.status;
          document.querySelectorAll("#status-filters button[data-status]").forEach((b) => {
            b.setAttribute("aria-pressed", b === btn ? "true" : "false");
          });
          applyQuestionVisibility();
        });
      });

      localSaveToggle.addEventListener("change", () => {
        if (localSaveToggle.checked) {
          persistDraftIfEnabled();
          setStatus("Draft saving enabled in this browser (localStorage).", false);
        } else {
          try { localStorage.removeItem(STORAGE_KEY); } catch (_err) {}
          setStatus("Browser draft saving disabled and cleared.", false);
        }
      });

      document.getElementById("btn-clear-draft").addEventListener("click", () => {
        try { localStorage.removeItem(STORAGE_KEY); } catch (_err) {}
        localSaveToggle.checked = false;
        setStatus("Cleared saved browser draft.", false);
      });

      document.getElementById("preset-startup").addEventListener("click", () => {
        applyPayload(PRESETS.startup, "Loaded preset: Early-Stage AI Startup.");
      });
      document.getElementById("preset-rag").addEventListener("click", () => {
        applyPayload(PRESETS.rag, "Loaded preset: Mid-Stage SaaS + RAG.");
      });
      document.getElementById("preset-strong").addEventListener("click", () => {
        applyPayload(PRESETS.strong, "Loaded preset: Strong Baseline.");
      });
      document.getElementById("btn-reset").addEventListener("click", () => {
        const blank = {};
        const blankNotes = {};
        for (const q of QUESTIONS) {
          blank[q.id] = "no";
          blankNotes[q.id] = { owner: "", note: "" };
        }
        applyPayload({ answers: blank, notes: blankNotes }, "Reset all 20 questions to No and cleared notes.");
      });

      document.getElementById("btn-copy-md").addEventListener("click", async () => {
        const md = renderMarkdownSummary(scoreAnswers(state, QUESTIONS), notes, showAllGaps);
        try {
          await navigator.clipboard.writeText(md);
          setStatus("Copied Markdown summary to clipboard.", false);
        } catch (_err) {
          const ta = document.createElement("textarea");
          ta.value = md;
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          document.body.removeChild(ta);
          setStatus("Copied Markdown summary to clipboard.", false);
        }
      });

      document.getElementById("btn-download-md").addEventListener("click", () => {
        const md = renderMarkdownSummary(scoreAnswers(state, QUESTIONS), notes, true);
        const blob = new Blob([md + "\n"], { type: "text/markdown" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "dpdp-readiness-report.md";
        a.click();
        URL.revokeObjectURL(url);
        setStatus("Downloaded dpdp-readiness-report.md.", false);
      });

      document.getElementById("btn-export").addEventListener("click", () => {
        const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "dpdp-answers.json";
        a.click();
        URL.revokeObjectURL(url);
        setStatus("Downloaded CLI-compatible dpdp-answers.json.", false);
      });

      document.getElementById("btn-export-bundle").addEventListener("click", () => {
        const bundle = { answers: state, notes: notes };
        const blob = new Blob([JSON.stringify(bundle, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "dpdp-answers-and-notes.json";
        a.click();
        URL.revokeObjectURL(url);
        setStatus("Downloaded dpdp-answers-and-notes.json.", false);
      });

      document.getElementById("file-import").addEventListener("change", (ev) => {
        const file = ev.target.files && ev.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          try {
            const parsed = JSON.parse(String(reader.result || "{}"));
            if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
              throw new Error("Expected a JSON object mapping Q01..Q20 to answers (or {answers, notes}).");
            }
            applyPayload(parsed, `Imported data from ${file.name}.`);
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
