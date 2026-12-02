<div align="center">

# 🧠 CITE — Content Intelligence, Tracking & Extraction

### Rank on Google. Get cited by AI. Be the answer everywhere.

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![CI](https://github.com/dipakjad1993/Full-Time-Content-Assistant-2026/actions/workflows/ci.yml/badge.svg)](https://github.com/dipakjad1993/Full-Time-Content-Assistant-2026/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/Version-v3.0.0--enterprise-6d4ff0?style=for-the-badge)](https://github.com/dipakjad1993/Full-Time-Content-Assistant-2026)
[![Tests](https://img.shields.io/badge/Tests-44%2F44%20passing-059669?style=for-the-badge)](https://docs.pytest.org/)
[![Lint](https://img.shields.io/badge/Ruff-critical%20rules-059669?style=for-the-badge)](https://docs.astral.sh/ruff/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-0078D6?style=for-the-badge)](https://www.python.org/)

**CITE** is a self-hosted, real-time SEO + GEO/AEO analyzer. Paste a URL (or a seed keyword + entity) and CITE runs **22 analysis modules against live web data**, then produces 5 ready-to-execute blueprints. No stale templates, no fabricated numbers.

</div>

---

## ⚡ What you get in one run

| You want… | You get |
|---|---|
| See the **live SERP landscape** | Real rankings, PAA and winnable features for your query (M01) |
| Know if **AI engines can cite you** | Extractability score + live citation tests across ChatGPT, Gemini, Perplexity and Claude, with share-of-voice history (M02/M22) |
| Catch **technical blockers now** | Live robots.txt, `llms.txt`, sitemap, headers, CDN and schema checks (M13/M16/M18) |
| Spot **content decay** | Wayback Machine history + a section-by-section refresh brief (M15) |
| Stop guessing **what to write** | SERP-driven brief: outline, word targets, questions, schema and E-E-A-T targets (`/api/brief`) |
| Turn findings into **shipped work** | Every recommendation as an assignable task → CSV / Jira / Linear |
| **Prove** the change worked | Power-math A/B designs (M17), nightly tracking cron, and a calibration loop for heuristic scores |

Every value is tagged **`live_measurement`** (computed this run), **`heuristic estimate`** (disclosed guess), or **`cited_research`** (sourced third-party study). Unsourced or stale research is downgraded to `unverified_context` — it is never sold as measured data.

---

## 🚀 Quickstart (2 minutes)

```bash
git clone https://github.com/dipakjad1993/Full-Time-Content-Assistant-2026.git
cd Full-Time-Content-Assistant-2026
pip install -r requirements.txt
python -m intent_entity_platform.ops init-db   # create/upgrade SQLite schema
python server.py                               # → http://localhost:5000
```

One-command production:

```bash
docker compose up --build   # → http://localhost:5000, non-root + read-only + resource limits
```

Optional background analysis (keeps web workers free):

```bash
python -m intent_entity_platform.jobs_worker
# POST /api/analyze_async → job_id → poll /api/jobs/<job_id>
```

**Two input modes:** paste a published URL, or enter a seed keyword + primary entity. Everything else has working defaults. Optional keys: `SERPER_API_KEY` (localized Google SERP), `OPENAI/ANTHROPIC/GEMINI/PERPLEXITY_API_KEY` (live LLM citation tests), `PSI_API_KEY` (Core Web Vitals), GSC OAuth. Without keys, CITE falls back honestly instead of inventing data.

---

## 🆕 What changed in v3.0 (enterprise hardening)

- **One product name, one version, one module count** — `intent_entity_platform/constants.py`; no more competing names or `21/22/1.0.0` drift.
- **Auth is real** — a global guard enforces `X-API-Key` on every non-public endpoint when `ENTERPRISE_API_KEYS` is set; workspaces get their own quotas and an audit trail.
- **Multi-worker correctness** — OTP, rate limits, jobs and history are SQLite-backed; OTP no longer breaks across gunicorn workers.
- **SSRF rebinding fix** — each redirect is re-validated and the validated IP is pinned at connect time while TLS SNI stays on the original host.
- **Research registry** — all 2026 third-party claims live in `data/research_claims.yml` with URLs, dates, sample sizes and caveats; freshness is checkable via `/api/research/status` and `python -m intent_entity_platform.ops check-research`.
- **One shared intelligence context** — competitive benchmarks, live statistics and research are emitted once and referenced by ID instead of being copied into all 22 modules.
- **Non-blocking runs** — `/api/analyze_async` + a SQLite job queue; `/api/metrics` exposes Prometheus metrics.
- **Locale is a real parameter** — Serper/DataForSEO receive `hl`/`gl`; the keyless DDG fallback explicitly reports `effective_locale: global/undisclosed`.
- **Mention coverage** — first-class KPI in M20 and `/api/offsite_authority`, labeled as a proxy, never a probability.
- **Calibration** — heuristic modules log predictions; recorded outcomes produce a least-squares correction once 3 pairs exist.
- **Monolith split** — `server.py` is ~1,070 lines; PDF, SMTP and the UI template are separate modules; routes live in an API blueprint.
- **Dead code and heavy deps removed** — unreachable engine branches, 22× duplicated bundles, and unused `numpy`/`scikit-learn`/`sentence-transformers`.

---

## 🖥️ The UI

| Page | What's on it |
|---|---|
| **Analyzer** | Inputs only: URL mode + manual form + live progress dots |
| **About** | What CITE is and why it exists |
| **Required Inputs** | Every field explained: required vs optional, how it's used |
| **Features & Functions** | The 3 output layers, platform functions, all 22 modules |
| **Outputs** | The 5 blueprints + everything a run produces |
| **Business Impact** | How findings convert to rankings, citations and shipped work |

Results open in their own view (executive summary + 5 blueprints + 22 module tabs + Raw JSON) with a **← New Analysis** button. Dark/light themes included.

---

## 🧩 The 22 modules

Full reference: [`docs/MODULES.md`](docs/MODULES.md) · Screenshots: [`docs/SCREENSHOTS.md`](docs/SCREENSHOTS.md)

| # | Module | Live check | You get |
|---|---|---|---|
| M01 | SERP & Knowledge Graph | DDG SERP + PAA, Wikidata Q-ID | Winnable features, entity gaps |
| M02 | GEO & AEO Simulator | Page-signal scan | Per-engine readiness + fixes |
| M03 | Semantic Structure | Headings/schema/answer bands | Hierarchy + extractability fixes |
| M04 | E-E-A-T Gap Profiler | Trust signals, consensus phrases | Weakest pillar + gap ranking |
| M05 | Internal Links & Cannibalization | Live link-health checks | Link blueprint, cannibal flags |
| M06 | Fluff & Cliché Decoder | Real text statistics | Rewrite priority list |
| M07 | Citation Verifier | Live URL verification | Hallucination-risk score |
| M08 | Multimodal Blueprint | Image/alt audit | Asset plan + video/transcript audit |
| M09 | GEO Tracker | Live SERP snapshot + history DB | Monitoring + alert config |
| M10 | CSR Simulator | Content-availability checks | Bot-visibility risk + prerender fixes |
| M11 | RAG Tester | Real chunking of your text | Retrievability score + chunk plan |
| M12 | Brand Compliance | Voice/claim scan | Violations + required disclaimers |
| M13 | Schema Generator | Page-signal suitability | Copy-ready JSON-LD (10+ types) |
| M14 | Intent & Bounce | Depth/read-time signals | Bounce risk + above-fold fixes |
| M15 | Decay Engine | Wayback CDX snapshots | Freshness score + refresh brief |
| M16 | CDN Edge Previewer | Live headers + CDN detect | Edge worker + deploy guide |
| M17 | A/B Testing Engine | Real power math | Sample sizes, durations, guardrails |
| M18 | Indexing Sentinel | Live robots/sitemap + `llms.txt`, 9-bot audit | Crawl-block fixes |
| M19 | Localization Sync | Locale/currency signals | hreflang set + rollout priority |
| M20 | Digital PR Engine | Outlet discovery + Wikidata + mention coverage | Pitch angles + off-site gap plan |
| M21 | DOM Inspector | Resource/lazy-load audit | CLS + weight optimization list |
| M22 | Live LLM Citation Tester | Real provider transcripts (or honest mock) | Share-of-voice + sentiment trend |

Each module returns stat boxes, priority-tagged recommendations, ordered implementation steps, placement guidance and a collapsible deep-dive. Problem values (`MISSING`, `NOT_CONFIGURED`, …) highlight red. M02/M10/M14/M17 carry explicit `method_note: heuristic estimate` and are logged for calibration.

---

## 🗂 Blueprints and exports

- **5 blueprints:** Editorial & Writing · GEO/AEO Optimization · Technical Payload · CDN & Edge Deployment · Post-Publish Sentinel Brief
- **PDF:** full report or slim narrative-only, timestamped and page-numbered, with a dedicated shared Intelligence Context section
- **JSON artifact** (`/api/download_json`), **versioned share links** (`/api/share`), **OTP-verified email** (6-digit, single-use, 10-min TTL, SQLite-backed)
- **Action Center:** tasks with priority/effort/owner → CSV / Jira / Linear

---

## 🔌 API cheat sheet

Spec: [`openapi.yaml`](openapi.yaml) · Live index: `/api/docs` · Agent endpoint: `/api/mcp` (`tools/list`, `tools/call`) · Full examples: [`docs/API.md`](docs/API.md)

| Call | Purpose |
|---|---|
| `POST /api/analyze`, `POST /api/analyze-url` | Full 22-module run (20/hr/IP, SSRF-guarded) |
| `POST /api/analyze_async`, `GET /api/jobs/<id>`, `GET /api/jobs` | Non-blocking run on the shared SQLite queue |
| `POST /api/score`, `/api/brief`, `/api/gsc_quick_wins` | Draft score · SERP brief · GSC quick wins |
| `POST /api/llm_test`, `GET /api/llm_history` | Live LLM citation run + SOV trend |
| `POST /api/pagespeed`, `/api/ai_crawl_audit`, `/api/extractability`, `/api/offsite_authority`, `/api/multimodal_audit` | Vitals · AI-bot audit · answer blocks · off-site graph · video audit |
| `POST /api/action_center` | Tasks (+ `format=csv/jira/linear`) |
| `POST /api/download_pdf?narrative_only=1`, `/api/download_json`, `/api/share` | Exports and sharing |
| `GET /api/research/status`, `/api/metrics` | Research freshness · Prometheus metrics |
| `GET /api/calibration/<module>?score=82`, `POST /api/calibration/prediction`, `POST /api/calibration/outcome` | Calibrated heuristic scores |
| `GET /api/health`, `/api/serp_status`, `/api/gsc_oauth_status`, `/api/auth/status` | Ops and capability probes |

```bash
curl -X POST http://localhost:5000/api/analyze -H "Content-Type: application/json" \
  -d '{"seed":"best enterprise accounting software","entity":"multi-currency accounting software",
       "locale":"en-GB"}'
```

Every analysis response includes one `intelligence_context` with `research`, `competitive_benchmark` and `live_verified_statistics`; each module carries only `intelligence_context_id`.

---

## 📚 Research behind the 2026 guidance

Registry: [`intent_entity_platform/data/research_claims.yml`](intent_entity_platform/data/research_claims.yml). Each claim carries a source URL, verification date, sample size and caveats.

| Claim | Source |
|---|---|
| 68.01% US zero-click (Jan–Apr 2026); competing 13.1B-event panel reports 46.96% | [SparkToro/Similarweb](https://sparktoro.com/blog/in-2026-less-than-one-third-of-google-searches-still-send-a-click/), [ipullrank](https://ipullrank.com/zero-click-behavior-analysis-q3-2026) |
| ~38% of AI Overview cited URLs appear in top 10 (863K SERPs) | [Ahrefs](https://ahrefs.com/blog/ai-overview-citations-top-10/) |
| Brand mentions r=0.664 vs backlinks r=0.218; Reddit mentions 0.75 (260M prompts) | [Ahrefs](https://ahrefs.com/blog/ai-overview-brand-correlation/), [Ahrefs](https://ahrefs.com/blog/mention-types-ai-visibility/) |
| Brand named in 74.6% of answers when 7+ cited pages mention it vs 8.5% when none | [sourcesignal](https://www.sourcesignal.ai/research/backlinks-are-not-mentions/) |
| No evidence `llms.txt` lifts citations | [SE Ranking / 300K domains](https://www.searchenginejournal.com/llms-txt-shows-no-clear-effect-on-ai-citations-based-on-300k-domains/561542/), [Cyrus Shepard synthesis](https://signal.zyppy.com/p/ai-citation-ranking-factors) |
| AI search exposure expanded from 7 to 229 countries in one year | [arXiv 243-country study](https://www.arxiv.org/pdf/2602.13415v2) |
| AI-assistant adoption varies sharply by market (India 89%, US 48%) | [YouGov / Connective3](https://connective3.com/insights/global-ai-search-adoption-report/) |

These are context, not claims about your page. Correlations are not causation.

---

## 🌐 Live data

DuckDuckGo SERP + PAA (locale-disclaimed) · Wikidata entities · Wayback CDX · live robots/sitemap/headers/CDN/link checks · optional Serper/DataForSEO (30-day SQLite cache), PSI/CrUX, GSC OAuth and LLM providers. Timeouts, UA rotation, retries and graceful fallbacks throughout; M04–M22 run in an 8-worker pool.

---

## 🚀 Deploy

Localhost by default (`HOST`/`PORT` override). Production: `wsgi.py` + gunicorn (Linux) / waitress (Windows) behind nginx with TLS; keep `APP_DEBUG=false`; enforce `X-API-Key` via `ENTERPRISE_API_KEYS`; set `TRUSTED_PROXIES=1` only behind a trusted proxy; restrict `CORS_ALLOWED_ORIGINS`. SMTP via `mail_config.json` (git-ignored) or `SMTP_*` env vars — without it everything works except email OTP.

---

## 🧫 Testing and CI

```bash
python -m pytest test_api.py test_enterprise.py -q   # 44 tests, mocked network
python -m compileall -q .
ruff check --select E9,F63,F7,F82 .
```

Covers the API contract, SSRF bypass matrix (IPv4-mapped IPv6, 6to4/Teredo, redirect re-validation), OTP lockout/windows, PDF overflow and slim mode, all-22-module error paths, SERP cache, auth enforcement and every enterprise endpoint. GitHub Actions runs tests, compile, Ruff, mypy, pip-audit and a Docker build on every push/PR.

---

## 🔒 Security snapshot

Enforced API-key auth with workspaces and audit log · SQLite-backed OTP (single-use, 5-try lockout, 3-per-10-min window) and shared rate limits · IP-pinned fetches with re-validated redirects and size caps · nonce-based script CSP · `ProxyFix`-aware client IP · CORS allowlist · HSTS/nosniff/SAMEORIGIN · 6MB body cap, JSON depth and item limits · no traceback leaks · escaped rendering · non-root, read-only Docker image · localhost-by-default bind.

---

## 📁 Structure

```
server.py                       app assembly, auth guard, metrics, API blueprint (~1,070 lines)
intent_entity_platform/
  constants.py                  one name (CITE), one version, one module count
  services/{mail,pdf}.py        SMTP + ReportLab, moved out of server.py
  ui/index_template.py          single-page template (CSP nonce placeholder)
  utils/research.py             registry loader + freshness/verification
  utils/{jobs,observability,calibration,db_migrations}.py
  data/research_claims.yml      sourced 2026 claims with caveats
  core/, modules/module_01…module_22.py, utils/ (SSRF, GSC, SERP, …)
  ops.py, jobs_worker.py
scripts/nightly_tracker_cron.py   .github/workflows/ci.yml
docs/{MODULES.md, API.md, SCREENSHOTS.md}   screenshots/
```

---

## ❓ FAQ

**Do I need API keys or to pay?** No — free public endpoints cover everything; keys only upgrade precision and locale targeting.

**Cloud-hosted?** No — runs on your machine; data leaves only for the live queries and emails you trigger.

**Offline?** Partially — live-data modules need internet; the rest analyze local content.

**Which SERP source?** `SERP_PROVIDER=serper|dataforseo|ddg_fallback` (DDG default, 30-day cache). Locale is passed to Serper/DataForSEO; DDG reports `effective_locale: global/undisclosed`.

**Where do SMTP secrets live?** `mail_config.json` — git-ignored, never committed.

**How do I calibrate heuristic scores?** Record an outcome for a logged prediction via `/api/calibration/outcome`; after 3 pairs, `/api/calibration/<module>` returns a fitted correction.

**Why "CITE"?** It is the outcome you sell — being cited by AI — and it stays meaningful on a resume: *"Built CITE, a 22-module SEO/AEO intelligence platform with enforced auth, live citation testing and a sourced research registry."*

---

## 📄 License

MIT — see [LICENSE](LICENSE). Built for the search + generative-AI era: *rank on Google, get cited by AI, be the answer.*
