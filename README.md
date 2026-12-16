# dpdp-readiness-check

This is an engineering tool, not legal advice. Check the Act and Rules text and talk to a privacy or legal professional before relying on it.

`dpdp-readiness-check` is a zero-dependency Python package, CLI, and offline single-file HTML self-check with 20 engineering questions for teams preparing systems for India's DPDP Act, 2023 and DPDP Rules, 2025 (most main obligations apply from 13 May 2027).

**Try it online:** [https://ashishdhillon.github.io/dpdp-readiness-check/](https://ashishdhillon.github.io/dpdp-readiness-check/) — runs locally in your browser; nothing is sent anywhere.

## What the score means and what it does not

- **What it means:** A weighted 0 to 100 engineering summary (`yes` = 1.0, `partly` = 0.5, `no` = 0.0, `na` excluded and re-weighted) grouped into four working stages: `Not started` (0 to 24.9), `Early` (25 to 49.9), `Developing` (50 to 79.9), and `Ready to review with a professional` (80 to 100). Gaps are ranked by `weight * shortfall` so high-impact missing controls surface first.
- **What it does not mean:** It is not a legal opinion, audit sign-off, or guarantee of meeting statutory obligations. You still need to verify your exact scope and controls with qualified legal or privacy counsel.

## DPDP terms used

- **Data Principal:** The individual to whom the personal data relates.
- **Data Fiduciary:** Any person or organisation that determines the purpose and means of processing personal data.
- **Data Processor:** Any person or vendor who processes personal data on behalf of a Data Fiduciary.
- **Data Protection Board:** The Data Protection Board of India established under the DPDP Act, 2023.
- **Significant Data Fiduciary:** A Data Fiduciary notified by the Central Government based on factors such as volume and sensitivity of personal data processed.

## Install and quickstart

Install from a local clone (not published on PyPI):

```bash
pip install .
```

Run the interactive CLI, print all 20 questions, or score a JSON answers file:

```bash
dpdp-check questions
dpdp-check run
dpdp-check run --answers answers.json --format text
dpdp-check run --answers answers.json --format markdown
dpdp-check run --answers answers.json --format json
```

Or open `web/index.html` directly in a browser. It works offline with no external scripts, fonts, cookies, analytics, or network requests.

## Sample report

Output copied from `dpdp-check run --answers answers.json`:

```text
DPDP Readiness Self-Check Report
Engineering self-check only, not legal advice.

Score: 55.3 / 100  (Developing)
Applicable questions: 20 / 20 (yes=7, partly=7, no=6, na=0)

Category Breakdown:
  - Notice and consent       56.2%   (4.5/8.0)
  - Data principal rights    57.1%   (4.0/7.0)
  - Security safeguards      56.2%   (4.5/8.0)
  - Breach readiness         80.0%   (4.0/5.0)
  - Vendors and processors   50.0%   (3.0/6.0)
  - Retention and erasure    40.0%   (2.0/5.0)
  - AI-specific              50.0%   (4.0/8.0)

Top Gaps (ranked by weight x shortfall):
  1. Q18 (AI-specific, answer=no, weight=3, shortfall=3.0) [DPDP Act 2023 Sec. 8(7)]
     Question: Can you delete one user's data from your vector database, answer caches, and prompt logs, not just the main database?
     Next step: Tag chunks and cache entries by internal principal ID and run verified multi-store erasure across vectors, caches, and logs.
     Tool: forget-me (https://github.com/ashishdhillon/forget-me)
  2. Q03 (Notice and consent, answer=no, weight=2, shortfall=2.0) [DPDP Act 2023 Sec. 6(10)]
     Question: Can you prove which notice version a user saw and when they granted or withdrew consent?
     Next step: Log append-only consent events storing the user's internal ID, notice version hash, purpose, channel, and timestamp.
     Tool: consent-ledger (https://github.com/ashishdhillon/consent-ledger)
  3. Q06 (Data principal rights, answer=no, weight=2, shortfall=2.0) [DPDP Rules 2025 Rule 3]
     Question: Is a grievance contact or intake mechanism reachable from your app and privacy notice with tracked response times?
     Next step: Publish a dedicated privacy contact in your notice and route requests into a tracked ticket queue.
     Tool: consent-ledger (https://github.com/ashishdhillon/consent-ledger)
  4. Q09 (Security safeguards, answer=no, weight=2, shortfall=2.0) [DPDP Rules 2025 Rule 6]
     Question: Do you retain access and security logs for at least one year without storing raw personal data inside log lines?
     Next step: Set security log retention to at least one year and redact Indian IDs, emails, and phone numbers before writing logs.
     Tool: bharatid (https://github.com/ashishdhillon/bharatid)
  5. Q12 (Vendors and processors, answer=no, weight=2, shortfall=2.0)
     Question: Do you maintain an up-to-date inventory of every third-party processor, cloud host, and LLM API that receives personal data?
     Next step: List every cloud, analytics, support, and LLM vendor in version control with the data fields each one receives.
     Tool: dpdp-rag-audit (https://github.com/ashishdhillon/dpdp-rag-audit)
```

## Categories (20 questions)

| Category | Questions | Focus |
|---|---|---|
| Notice and consent | Q01 to Q03 | Versioned notices, per-purpose consent, proof of consent |
| Data principal rights | Q04 to Q06 | Withdrawal, access/correction/erasure, grievance intake |
| Security safeguards | Q07 to Q09 | Encryption, least privilege with MFA, 1-year redacted logs |
| Breach readiness | Q10 to Q11 | On-call owner, Board/user notices, 72-hour tracking |
| Vendors and processors | Q12 to Q14 | Vendor inventory, training opt-out, downstream erasure |
| Retention and erasure | Q15 to Q17 | Retention limits, pre-erasure notices, zero-PII receipts |
| AI-specific | Q18 to Q20 | Vector/cache/log erasure, RAG PII scanning, LLM guardrails |

## Related tools

- [consent-ledger](https://github.com/ashishdhillon/consent-ledger): consent state and withdrawal
- [forget-me](https://github.com/ashishdhillon/forget-me): erasure across vector DB, caches, and logs with a receipt
- [breach-72](https://github.com/ashishdhillon/breach-72): breach clock and drafts
- [dpdp-rag-audit](https://github.com/ashishdhillon/dpdp-rag-audit): scan a RAG knowledge base for personal data risks
- [bharatid](https://github.com/ashishdhillon/bharatid): find and redact Indian IDs
- [guardkit](https://github.com/ashishdhillon/guardkit): guardrails for LLM apps

## How to add or change a question

1. Edit `src/dpdp_readiness_check/questions.json` (keep `id`, `category`, `text`, `why_it_matters`, `weight`, `reference`, `next_step`, and `tool`).
2. Rebuild the offline HTML file:

```bash
python3 scripts/build_web.py
```

3. Run `pytest -q` to validate the schema, scoring, and Python-to-JavaScript parity.

## Limitations

- Self-reported answers are only as accurate as the team's verification of each control.
- Questions cover common web and AI engineering controls and do not cover sector-specific rules or Significant Data Fiduciary assessments.
- `web/index.html` keeps answers in browser memory only and discards them on reload unless you download the JSON file.

## Privacy

Runs locally; nothing is sent anywhere. No telemetry, cookies, analytics, or email collection exist in the CLI or `web/index.html`.

## License

MIT
