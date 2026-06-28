# State Geospatial Policy Toolkit

A practical, workflow-driven toolkit that helps officials and analysts **produce a
State/UT geospatial policy**, not just look at charts. It is aligned to India's
National Geospatial Policy, 2022 and a State Geospatial Policy Framework, and it
guides you end-to-end: context → readiness → gaps → plan → draft → compliance →
benchmarking → a complete, exportable policy package.

## The problem it solves
Most states lack a structured, evidence-based way to move from "we should have a
geospatial policy" to an actual draft with a roadmap and a compliance check. This
toolkit turns that journey into discrete, guided tasks, each producing a usable
output — while refusing to fabricate data.

## Who it is for
State IT / e-governance and planning departments, geospatial nodal cells, policy
researchers, and consultants supporting Indian States and UTs.

## Toolkit workflow
The homepage asks **"What do you want to do today?"** and the sidebar is organised
as a workflow. The **Guided Workflow** walks you through 8 steps with a visible
progress indicator ("Step 3 of 8") and a status panel:

1. **Select State/UT** — India Map / State Selector
2. **Build State Context** — State Context Builder
3. **Readiness Assessment** — 24-question scoring → capacity tier
4. **Review Gaps** — Gap Analysis Summary
5. **Generate Roadmap** — Year 1/2/3/5 + KPIs
6. **Draft Policy** — Policy Drafting Tool
7. **Check Compliance** — Legal Compliance Checker
8. **Export Toolkit Package** — Policy Package Exporter

Your selected State/UT and all inputs persist across tools via session state.

## The tools
Every tool follows the same shape: **title → what it helps you do → required input
→ action → output → recommended next step → export (where applicable).**

| Section | Tool | Input → Output |
|---|---|---|
| Context | **State Context Builder** | State/UT → geography, economy, hazards, demographics, focus areas |
| Context | **India Map / State Selector** | metric → interactive map (Street/Satellite/Terrain/Light/Dark) + sets working State/UT |
| Context | **Framework Q&A Assistant / Copilot** | question → grounded answer with cited sources |
| Diagnose | **Readiness Assessment Tool** | 24 responses → composite score, tier, strengths, gaps |
| Diagnose | **Legal Compliance Checker** | components in place → score, checklist, priority gaps |
| Diagnose | **Gap Analysis Summary** | assessment (+compliance) → institutional/data/tech/capacity/legal/implementation gaps |
| Plan | **Roadmap Generator** | tier → Year 1/2/3/5, KPIs, responsible institution types, dependencies, risks |
| Plan | **Best Practices Reference** | — → international cases + lessons |
| Plan | **Citizen Impact Planner** | State/UT → prioritised citizen use cases |
| Plan | **Entrepreneurship Explorer** | State/UT → tailored enterprise opportunities |
| Draft | **Policy Drafting Tool** | State/UT, tier, priorities → 11-section draft policy |
| Compare/Export | **State Benchmarking Tool** | assessed states → like-for-like comparison |
| Compare/Export | **Policy Package Exporter** | everything completed → MD / DOCX / PDF package |

The exported **Policy Toolkit Package** contains: state context summary, readiness
assessment, gap analysis, policy draft, compliance review, implementation roadmap,
best-practice references, and a next-step checklist.

## Authenticity & anti-hallucination guarantees
- **No invented readiness scores.** A score exists only after you complete an
  assessment; it is stamped with who submitted it and when.
- **Comparisons include assessed States/UTs only** — never fabricated scores.
- **Policy drafting never invents** budgets, dates, departments or state-specific
  claims; unknown specifics are written as general enabling language.
- **Copilot answers stay grounded** in the framework documents and cite their
  sources; if the framework lacks an answer it returns
  *"Data not available in the framework."*
- **Missing official statistics show "Data not available"** (e.g. volatile GSDP /
  per-capita / internet figures), with the source portal noted in
  `data/methodology.md`.

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    |    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python build_dataset.py        # (re)builds the seed dataset if needed
streamlit run app.py
```
Boots on just `streamlit + pandas + scikit-learn`. Everything else is an optional
upgrade with graceful fallbacks (charts, map, AI synthesis, DOCX/PDF export).

## Authentication & access control
The toolkit is gated by a login screen. On first open, visitors see a clean
institutional **Sign In / Sign Up** page; nothing in the toolkit is reachable
until they are authenticated. Passwords are hashed with **bcrypt** (never stored
in plain text), emails must be unique and valid, and passwords must be at least
8 characters.

### Create the first user
Two ways:

1. **Sign Up tab** — just open the app and register (works while
   `SIGNUP_ENABLED=true`).
2. **Command line** (recommended for the first admin, and required when sign-up
   is disabled):
   ```bash
   python create_user.py --name "Admin Name" --email admin@example.org \
       --password "a-strong-password" --role admin
   # or run it with no flags to be prompted interactively:
   python create_user.py
   ```

### Disable public sign-up before sharing
Before sending the link to Nithiya sir (or any reviewer), turn off open
registration so only accounts you created can log in:

```bash
# in your .env  (copy from .env.example)
SIGNUP_ENABLED=false
```

With `SIGNUP_ENABLED=false` the **Sign Up tab is hidden** and the sign-up action
is refused server-side — existing users can still log in normally. Create the
reviewer's account first with `create_user.py`, then flip the flag.

### Environment variables
All are optional; defaults are shown.

| Variable | Default | Purpose |
|---|---|---|
| `SIGNUP_ENABLED` | `true` | `false` hides the Sign Up tab; only existing users can log in. |
| `GROQ_API_KEY` | _(empty)_ | Optional AI synthesis; usually supplied per-user in-app instead. |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Optional model override. |
| `ALLOW_SERVER_API_KEY` | `false` | `true` lets a server-side Groq key be used as a fallback. |

### Streamlit Community Cloud
* Deploy the repo and set **`app.py`** as the entry point.
* Add secrets/variables under **App → Settings → Secrets** — at minimum set
  `SIGNUP_ENABLED="false"` before sharing publicly.
* The SQLite file `data/app.db` lives on the app's local disk. On Streamlit Cloud
  this disk is **ephemeral** — it resets on redeploy/restart, so user accounts
  created there are not permanent. For a durable user store, create your accounts
  with `create_user.py` and commit the resulting `data/app.db` **only if your repo
  is private**, or move to a hosted database. `data/app.db` is gitignored by
  default precisely so secrets/credentials are never pushed by accident.

## Run with Docker
```bash
docker build -t geo-policy-toolkit .
docker run -p 8501:8501 --env-file .env geo-policy-toolkit
# open http://localhost:8501
```

## Add your framework PDF (for the Copilot)
Drop your framework / National Geospatial Policy PDFs into **`data/framework/`**
(`.pdf`, `.txt`, `.md`), or upload them in-app at **Framework Q&A → Knowledge base**.
They are chunked and indexed automatically; the index rebuilds when files change.
The structured framework content always works even with no PDF.

## Add boundary GeoJSON (for the map)
Place `india_states.geojson` (and optionally `india_districts.geojson`) in
**`data/geojson/`**. State names are matched automatically, including common
alternate spellings (Orissa→Odisha, Uttaranchal→Uttarakhand, Pondicherry→Puducherry,
etc.). Without a GeoJSON the map degrades to a chart/table view.

## Configure Groq safely
AI synthesis (Policy Drafting Tool, Copilot) is **optional**.
1. `cp .env.example .env`
2. Put your key in `.env`: `GROQ_API_KEY=...` (get one at https://console.groq.com)
3. `.env` is **gitignored** — never commit it. No key is hardcoded anywhere.

Without a key, the app still runs and clearly labels output as framework-grounded
(non-AI).

## Project layout
```
app.py  bootstrap.py  config.py  build_dataset.py  create_user.py
requirements.txt  Dockerfile  .env.example
.streamlit/config.toml        institutional theme
core/        toolkit (workflow + UI), db (incl. users/auth store), data_loader,
             auth + auth_ui (login/sign-up), validators, rag, llm, pdf_ingest,
             framework_content, geojson_loader
services/    scoring, classifier, recommendations, roadmap, compliance,
             policy_builder, gap_analysis, package
pages_modules/   the 15 toolkit pages
exporters/   markdown / docx / pdf (policy + full package)
data/seed/   state_reference.csv + 3 auxiliary CSVs
data/framework/  drop framework PDFs here
data/geojson/    drop boundary GeoJSON here
data/methodology.md
tests/       pytest suite
```

## Tests
```bash
python -m pytest -q
```

## Screenshots
_(Add screenshots of the Toolkit Home, Guided Workflow, Readiness Assessment, and
the exported package here.)_

## Before publishing
1. Replace the text in `core/framework_content.py` with the exact wording of your
   framework PDF (keep the section keys — the tools rely on them).
2. Fill the `NULL` volatile fields and remaining forest/SDG rows from the official
   portals named in `data/methodology.md`.
3. Add an authoritative `data/geojson/india_states.geojson`.
