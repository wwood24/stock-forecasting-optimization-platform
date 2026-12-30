# Build Plan — Stock Forecasting & Portfolio Optimization Platform

Companion to `design-plan.md`. Section references like (§9.1) point there.

## How to use this plan

- **Hierarchy:** Epic (`E#`) → User Story (`E#-S#`) → Tasks (checkboxes) → Acceptance Criteria (AC).
- **One story = one branch = one PR.**
- **Jira is the source of truth for status.** The `TODO` markers in this file are only the starting state; don't maintain status in two places.

### Jira setup (one-time)

Jira "spaces" are what used to be called "projects," and "work items" used to be called "issues."

| Build plan | Jira |
|---|---|
| Whole platform | One dedicated Jira **space**, Kanban software template, key e.g. `SFP` |
| Epic (`E4`) | **Epic**, summary `E4 — Bronze ingestion` |
| Story (`E4-S2`) | **Story** with the epic as parent, summary `E4-S2 Table helpers`. Paste the user story, tasks, and AC into the description |
| Tasks | A **checklist in the story description** (default). Use **sub-tasks** only if you want individual tasks visible on the board |
| Quarter | **Release (Fix Version)** `Q1`–`Q4`, set on each story |

Board setup:

- Columns: To Do → In Progress → In Review → Done.
- WIP limit of **1** on In Progress, which enforces one story at a time.
- Install the GitHub for Jira app and connect the repo.

Automation rules (Jira → Automation):

- Branch created → In Progress
- Pull request opened → In Review
- Pull request merged → Done

**Don't create GitHub issues or milestones.** Jira holds the plan and GitHub holds the code; keeping both would duplicate the backlog.

### Per-story workflow (trunk-based)

`main` is the only long-lived branch and always equals prod. "dev" is a Databricks bundle **target**, not a Git branch.

1. Move the Jira story to In Progress (or let the automation do it when you create the branch).
2. Branch from an up-to-date `main`, with the Jira key first: `git switch -c SFP-23-e4-s2-table-helpers`.
3. Commit with the key in every message: `SFP-23 add merge helper with idempotency test`.
4. Test in Databricks: `databricks bundle deploy -t dev` then `databricks bundle run <job> -t dev`.
5. If `main` moved while you worked, rebase on it: `git fetch && git rebase origin/main`.
6. Open a PR titled `SFP-23 E4-S2 Table helpers` into `main`; CI runs.
7. Merge (squash), delete the branch. `deploy.yml` deploys to prod and Jira moves the story to Done.

The integration links branches, commits, and PRs to the story via the key. Optional smart commits such as `SFP-23 #comment ...` add comments to the story from the commit.

### Definition of Done (applies to every story)

1. Code is in `src/stockopt/` with type hints. Business logic is pure Python with no Spark import.
2. Unit tests are added or updated and pass locally and in CI.
3. `ruff check` and `ruff format --check` are clean.
4. `databricks bundle validate` passes. If the story changes a job, it was deployed to `dev` and run successfully at least once.
5. Docs are updated (design plan, ADR, or CLAUDE.md) if behavior or a contract changed.
6. Merged to `main` via PR (branch and PR carry the Jira key); the deploy workflow succeeded; the Jira story is Done.

## Roadmap

| Quarter | Theme | Epics | Exit criteria |
|---|---|---|---|
| Q1 | Foundations | E0, E1, E2, E3, E4 | Docs consolidated; CI/CD deploys to prod on merge; config validated; Bronze ingesting full history on a schedule |
| Q2 | Data quality + baselines + news | E5, E6, E7 (S1–S2), E13 (S1–S4) | Silver gate blocks bad data; returns features built; baseline forecasts and metrics produced; news and sentiment accumulating daily |
| Q3 | Models + decisions | E7 (S3–S5), E8, E9, E13 (S5) | Prophet in MLflow/UC; sentiment challenger evaluated against Prophet; optimizer produces constrained weights; backfill simulates strategies vs benchmarks |
| Q4 | Serving + hardening | E10, E11, E12 | Performance tables and serving views live; Databricks App deployed via bundle; monitoring and runbook complete |

```text
E0 ─► E1 ─► E2 ─► E3 ─► E4 ─► E5 ─► E6 ─► E7 ─► E8 ─► E9 ─► E10 ─► E11
                         │                  ▲                  └────► E12
                         └─► E13 S1–S4 ─────┘ E13-S5 (needs E7-S3 + 60 sessions of sentiment)
```

E13-S1 to S4 start as soon as E4 is done, because sentiment can't be backfilled. Every week of delay is a week less history for the challenger.

---

## E0 — Documentation consolidation · Q1

**Goal:** one consistent, Airflow-free source of truth.
**Learning focus:** writing design docs and ADRs.

### E0-S1 Archive superseded docs — Done
As the project owner, I want a single authoritative design so that I stop working from contradictory docs.

- [x] Create `docs/` and `docs/archive/`; move the five original `00_*`, `01_*`, `02_*` docs into `archive/`
- [x] Add `docs/design-plan.md`, `docs/build-plan.md`, and root `CLAUDE.md`
- [x] Add a one-line "Superseded by docs/design-plan.md" header to each archived file

**AC**
- No file outside `docs/archive/` mentions Airflow or a DAG.
- Every table name in the design plan appears in the §8.5 mapping or is new.

### E0-S2 Record decisions — Done
As the project owner, I want each key decision recorded with its reasoning so that future-me knows why.

- [x] Create `docs/decisions/0000-template.md` (Context / Decision / Consequences)
- [x] Write ADRs for D1–D10 (§17.1)
- [x] Resolve open items O1–O11 (§17.2); update the design plan and config defaults

**AC**
- 10 ADRs exist.
- Every open item is marked either "confirmed default" or "changed to X" in the design plan.

### E0-S3 Story Checklist
As the project owner, I want a checklist to review at the start of do a story/epic to review what the story/epic is asking to be done to make sure its consistant and sound and if not make any changes prior to proceeding.

- [x] create `docs/story_review_checklist.md`

**AC**
- A completed story_review_checlist file

### E0-S4 Plan reconciliation — In Progress
As the project owner, I want the design plan and build plan to agree with each other and with the code so that I stop building on contradictions.

- [x] Review E3–E13 against the design plan; record decided fixes in both docs and undecided ones as open items O12–O18 (§17.2)
- [x] ADRs for D11 (inception date) and D12 (sector caps)
- [ ] ADR for O10 / R9 (LLM choice and the Agno agent finding from E1-S6), which E1-S6 asked for
- [x] Update `CLAUDE.md` to match: `configs/` (not `config/`), 9 stocks, `v_data_quality` view, R9 resolved (Agno agent; `ai_query` only as contingency), archive location
- [ ] Add a one-line "Open questions" note to each Jira story affected by O12–O18

**AC**
- No contradiction between the design plan, the build plan, and `CLAUDE.md` for anything decided.
- Every undecided item has an O-number and a "decide by" story.

---

## E1 — Workspace and local development environment · Q1

**Goal:** develop locally and run code against Databricks Free Edition. Retire the two biggest platform risks early.
**Learning focus:** Unity Catalog, Databricks CLI, Databricks Connect, serverless.

### E1-S1 Workspace and CLI auth — Done
As a developer, I want my CLI authenticated to my workspace so that I can deploy and run from my laptop.

- [x] Sign up for and open the Free Edition workspace; note the host URL
- [x] Install the Databricks CLI; run `databricks auth login --host <url>` to create profile `dev`
- [x] Run `databricks current-user me` to verify

**AC**
- `databricks current-user me -p dev` returns your user.

### E1-S2 Catalogs and schemas spike — Done
As a developer, I want to confirm how I can isolate dev from prod so that the environment design (§5) holds.

- [x] Try `CREATE CATALOG stock_dev` and `stock_prod` in the SQL editor
- [x] If that's not allowed, implement the fallback (single catalog + schema prefix); update §5 and the ADR for D2
- [x] Record the results in `docs/decisions/`

**AC**
- Two isolated namespaces exist for dev and prod, and the decision is documented.

### E1-S3 Network and library spike (R1, R2) — Done
As a developer, I want to know whether serverless can call Yahoo and run Prophet so that I don't build on a wrong assumption.

- [x] In a serverless notebook: `%pip install yfinance prophet agno`; fetch 1 month of `SPY`; fit Prophet on it; build agent to get ticker news.
- [x] Note the serverless environment version and Python version
- [x] If Yahoo is blocked: prototype the fallback (yfinance runs locally via Databricks Connect, writes to `stock_dev`); update R1
- [x] If Prophet fails: record it and pick the fallback model (R2)

**AC**
- A written finding exists for both risks, with the chosen path.
- The Python version for local development is pinned to match serverless.

### E1-S4 Repository scaffold — Done
As a developer, I want a clean repo layout so that code, config, and bundle resources have obvious homes.

- [x] Create the GitHub repo; clone it locally
- [x] Run `databricks bundle init default-python` in a scratch folder to study the template, then build the §6 layout by hand
- [x] Set up `pyproject.toml` with conda, package `stockopt` under `src/`, dev dependencies (`pytest`, `ruff`), and an optional `connect` group (`databricks-connect` pinned to serverless)
- [x] Set up the two conda envs one for daily work and one for databricks-connect work.
- [x] Add `.gitignore` (`.databricks/`, `.venv/`, `dist/`), `README.md`, and empty `tests/unit`, `tests/integration`
- [x] Add a trivial `stockopt.__version__` and one passing unit test

**AC**
- `conda activate env pytest` passes.
- `python -m build --wheel` produces `dist/stockopt-*.whl`.

### E1-S5 Databricks Connect and VS Code — Done
As a developer, I want to run Spark code from my IDE against serverless so that I can iterate without uploading notebooks.

- [x] setup the conda env for databricks connect
- [x] Install the Databricks VS Code extension; connect it to profile `dev`
- [x] Configure Databricks Connect for serverless (`serverless_compute_id = auto` in the profile)
- [x] Write `tests/integration/test_connect.py`: create a SparkSession and run `spark.sql("select 1")`

**AC**
- `conda run -n evn_name --group connect pytest -m integration` passes from the IDE.

### E1-S6 Agno and LLM access spike (R8, R9) — Done
As a developer, I want to confirm that an LLM-backed Agno agent runs inside a serverless job so that the sentiment design (§10.1) is viable.

- [x] Check the workspace Serving page for Foundation Model API endpoints; if one exists, call it from a notebook
- [x] If none exists: create a secret scope, store an external provider key, and call it from serverless
- [x] Install `agno` plus the news toolkit dependencies (check the current package names in the Agno docs); for one ticker, fetch news with the Yahoo Finance toolkit and score it with an agent using a pydantic output schema
- [x] Run the same code as a one-task job, not just a notebook
- [x] Go/no-go for R9: if the Agno agent can't reliably call the configured Databricks model after a few retries, prototype the same scoring with Databricks `ai_query` and a structured `responseFormat` instead, validated against the same `ArticleSentiment` schema
- [x] Check MLflow tracing of the agent run (autolog if supported, otherwise manual spans)
- [x] Record the LLM choice, quotas, and approximate cost per day in an ADR (O10)

**AC**
- A serverless job run returns a validated `ArticleSentiment` object, via the Agno agent or, if R9 triggers, via `ai_query`.
- Which path was used, and why, is recorded in R9's mitigation and in the O10 ADR.
- The LLM choice and limits are documented.

---

## E2 — Bundles and CI/CD · Q1

**Goal:** every change reaches Databricks through a bundle, and `prod` is deployed only by GitHub Actions.
**Learning focus:** Databricks Declarative Automation Bundles, GitHub Actions, secrets, environments.

### E2-S1 Bundle skeleton with targets — Done
As a developer, I want a `databricks.yml` with dev and prod targets so that one codebase deploys to both safely.

- [x] Write `databricks.yml`: bundle name, `include: resources/*.yml`, `artifacts` (wheel built with conda), variables `catalog`, `notification_email`
- [x] Targets: `dev` (`mode: development`, default, catalog `stock_dev`); `prod` (`mode: production`, catalog `stock_prod`, explicit `root_path`, `run_as` you)
- [x] Add `resources/schemas.yml` declaring `bronze`, `silver`, `gold`, `serving` in `${var.catalog}`
- [x] Add a `hello_job` with one wheel task that prints the resolved catalog and schema names

**AC**
- `databricks bundle validate -t dev` and `-t prod` both pass.
- `databricks bundle deploy -t dev && databricks bundle run hello_job -t dev` succeeds, and the job shows the `[dev <you>]` prefix.
- Schemas exist in `stock_dev`.

### E2-S2 Entry point and parameter pattern — Done
As a developer, I want a standard way for tasks to receive parameters so that every job task looks the same.

- [x] `entrypoints.py`: a shared `parse_args()` for `--as_of_date`, `--mode`, `--config_dir`, `--catalog`, and `--schema_*`, returning a typed `RunContext`
- [x] Register entry points in `pyproject.toml` `[project.scripts]`
- [x] Job-level parameters in `hello_job`: `as_of_date` default `{{job.start_time.iso_date}}`, `config_dir` = `${workspace.file_path}/configs` (the hello job still points at `/config`; fixed in E2-S5)
- [x] Unit test for `parse_args`

**AC**
- A manual run with an overridden `as_of_date` prints that date.
- A default run prints the run start date.

### E2-S3 CI workflow — Done
As a developer, I want every PR checked automatically so that broken code never reaches main.

- [x] Add `.github/workflows/ci.yml` (§14): uv setup, ruff, unit tests, `databricks/setup-cli`, `bundle validate -t prod`
- [x] Add repo secrets `DATABRICKS_HOST` and `DATABRICKS_TOKEN` (PAT)
- [x] Turn on branch protection for `main`: require the CI check and a PR

**AC**
- A PR with a failing test is blocked.
- A PR with a lint error is blocked.
- A clean PR shows green.

### E2-S4 CD workflow — Done
As a developer, I want merges to main to deploy to prod so that prod always equals main.

- [x] Add `.github/workflows/deploy.yml` on push to `main`: tests then `databricks bundle deploy -t prod`
- [x] Create GitHub Environment `prod` with yourself as required reviewer; reference it from the job
- [x] Try to create a service principal with OAuth secret; if Free Edition supports it, switch secrets and document; otherwise document the PAT limitation

**AC**
- Merging a PR deploys to prod after approval.
- The prod job has no `[dev]` prefix and runs as the configured identity.
- The deploy log shows the git SHA.

### E2-S5 Entry-point layout refactor — Done
As a developer, I want job entry points laid out the way the design intends so that every later story adds tasks the same way.

E2-S2 put the shared plumbing in `entrypoints.py` and the first task in `scripts/`. The design (§6, D8) intends the opposite: `entrypoints.py` holds one function per job task, each registered in `[project.scripts]`.

- [x] Move `RunContext`, `create_args`, `parse_args` and `validate_date` from `entrypoints.py` to `runtime.py`; update imports and `tests/unit/test_create_parser.py`
- [x] Move `hello_world` from `scripts/hello_world_job.py` into `entrypoints.py`; delete the `scripts/` package
- [x] Update `[project.scripts]` to point at `stockopt.entrypoints:hello_world`, and the hello job YAML's `entry_point` if the name changes
- [x] Remove the `notebook_task` from the hello job (hard rule 10: jobs never call notebooks)
- [x] Fix the hello job's `config_dir` default to `${workspace.file_path}/configs` (moved here from E3-S1, since this story already edits that file)
- [x] Add a unit test that every `[project.scripts]` target in `pyproject.toml` imports and is callable, so a typo fails in CI rather than in a job run
- [x] ADRs: add the rejected `spark_python_task` alternative to D8's Context; write D13 (entry-point layout: single `entrypoints.py` vs a `jobs/` subpackage vs `scripts/`)

**AC**
- `databricks bundle deploy -t dev && databricks bundle run hello-world-job -t dev` succeeds and prints the overridden `as_of_date`.
- `src/stockopt/scripts/` no longer exists, and no job task is a `notebook_task`.
- CI passes, and the merge deploys to prod through `deploy.yml`.

---

## E3 — Configuration contract · Q1

**Goal:** business parameters are typed, validated, and versioned (§7).
**Learning focus:** feature/config contracts (AI Engineering).

### E3-S1 Reconcile existing YAML — InProgress
As a developer, I want my existing config files aligned to the contract so that there is one config shape.

- [x] Map your current `base.yml`, `environment.yml`, `forecasting.yml`, `allocation.yml`, `capital.yml` (and `runtime.yml` if it exists) to the §7 shapes using the §7 reconciling rule: every old key is moved, deleted (name the rule or decision), or deliberately added to §7
- [x] Create the two new files, `data.yml` and `sentiment.yml` (model endpoint from the E1-S6 finding)
- [x] Split `environment.yml` and delete it: data window → `data.yml`; environment-specific values → bundle variables; `run_id` is a runtime value, not config (§7 runtime parameters; wired into `RunContext` in E4-S3)
- [x] Rename `balance` → `balanced` everywhere
- [x] Restructure `allocation.yml` to `risk_levels: {level: {risk_aversion, max_asset_weight, sector_caps}}` with caps that add up to more than 1 per level (D12); pick the values (O18)
- [x] Remove keys that conflict with decisions: `benchmark_capital_split` (O5), fractional shares and transaction cost (C1, C2), `minimum_assets_held` (D12 already guarantees one stock per sector), the single `portfolio.risk_level` (D6), `execution.environment`
- [x] `base.yml` universe as one record per ticker with `sector` and `exchange` (9 stocks, O1); `inception_date: 2024-12-31` (D11); `min_history_days` only in `data.yml`

**AC**
- `configs/` contains exactly the six files from §6.
- No value in `configs/` differs between dev and prod.
- The PR description has the mapping table: old key → new file and key, or "deleted because …".

### E3-S2 Typed loader with validation — TODO
As a developer, I want config validated at task start so that bad config fails before touching data.

- [ ] Add `pydantic` and `pyyaml` to `pyproject.toml` dependencies
- [ ] `config.py`: pydantic models per file, plus `load_config(config_dir) -> ProjectConfig`
- [ ] Cross-file validators: sectors in `sector_caps` cover every universe sector; risk levels are exactly the three; weights in (0, 1]; benchmark tickers are not in the universe; exchanges ∈ {XNYS, XTSE}; caps feasible with slack per D12 (Σ over sectors of min(cap, n × `max_asset_weight`) > 1)
- [ ] Add `config_hash()` (stable hash for the decision log). Open question: hash the raw file bytes or the validated model? They differ when only a comment or whitespace changes
- [ ] Unit tests: one valid fixture and one invalid fixture per rule
- Note: pydantic errors don't know which file a value came from, and cross-file validators don't belong to one file. Design how the loader adds that context to meet the AC.
- Note: the `inception_date` rebalance-day validator needs `calendars.py`, so it lives in E3-S3.

**AC**
- Every invalid fixture raises a clear `ValidationError` naming the file and field.
- The real `configs/` loads cleanly.

### E3-S3 Calendar helpers — TODO
As a developer, I want trading-day helpers so that weekends, holidays, and mixed exchanges are handled in one place (C5, C6).

- [ ] Add `pandas_market_calendars` (or `exchange_calendars`) as a dependency
- [ ] `calendars.py`: `sessions(exchange, start, end)`, `is_session(exchange, date)`, `next_sessions(exchange, date, n)`, `is_last_session_of_month(exchange, date)`, `session_close(exchange, date)` (UTC timestamp, including early closes)
- [ ] `effective_session_date(published_at, exchange)` per C8 lives here (moved from E13-S3 so the news stories can use it, and so the close time comes from the calendar rather than a hardcoded 16:00 ET)
- [ ] Config validator: `inception_date` satisfies `rebalance_rule` on `primary_calendar` (D11)
- [ ] Unit tests covering Canada Day, US Thanksgiving, the day after US Thanksgiving (13:00 ET close), and Good Friday
- [ ] Unit tests for `effective_session_date`: an article at 15:59 ET vs 16:01 ET; an article at 13:30 ET on an early-close day; a Friday-evening article; a Canada Day article for an XTSE ticker

**AC**
- July 1 is a session on XNYS and not on XTSE in a non-weekend year.
- `next_sessions` skips weekends and holidays.
- 2024-12-31 passes the inception validator; 2025-01-02 fails it.

---

## E4 — Bronze ingestion · Q1

**Goal:** raw daily prices land in `bronze.prices_daily` on a schedule (§8.1, §9.1).
**Learning focus:** ingestion patterns (batch, incremental, full refresh, idempotency).

### E4-S1 Yahoo adapter — TODO
As a developer, I want a thin source adapter so that the data source can be swapped (R5).

- [ ] Define the Bronze prices schema constant in `tables.py` here (E4-S2 adds the read/write helpers), since this story's AC checks against it
- [ ] `ingestion/yahoo.py`: `fetch_prices(tickers, start, end) -> pd.DataFrame` in the Bronze column shape; retries with backoff; `auto_adjust=False` so both `close` and `adj_close` are kept
- [ ] Unit tests with a mocked yfinance response, including an empty response and a missing ticker

**AC**
- Output columns and dtypes match the Bronze schema contract in `tables.py`.
- The empty-response case returns an empty, correctly typed frame.

### E4-S2 Table helpers — TODO
As a developer, I want central table read/write helpers so that names, schemas, and `as_of_date` filtering are enforced in one place.

- [ ] `tables.py`: `TableRef` built from `RunContext`; schema definitions per table, each naming its date column (`trade_date`, `as_of_date`, `event_date`, `valuation_date`, `effective_session_date`); `append()`, `merge(keys)`, `read(as_of_date=...)` that always applies `<date column> <= as_of_date`
- [ ] Decide O16 (who creates tables and how schemas evolve) before writing the helpers
- [ ] Integration test: create a temp table in `stock_dev`, then append, merge twice, and assert no duplicates

**AC**
- Merging the same data twice leaves row counts unchanged.
- `read()` without `as_of_date` is impossible for date-keyed tables (it raises an error).

### E4-S3 Ingestion task and daily job — TODO
As a developer, I want a scheduled job that ingests incremental and full history so that data arrives without manual work.

- [ ] Decide O12 (`RunContext` shape), then add `run_id`, passed as `--run_id {{job.run_id}}` in each task's parameters (not a job parameter)
- [ ] `ingest_prices` entry point: `incremental` (from `max(trade_date) − fetch_overlap_days`; falls back to `full_refresh` when the table is empty) and `full_refresh` (from `history_start_date`); skip only on days that are not a session on any universe exchange; add metadata columns
- [ ] `resources/daily_market_data.job.yml` with only `ingest_prices` for now; schedule `0 0 18 ? * MON-FRI` America/Toronto; retries 2; failure email
- [ ] Run `full_refresh` in dev, then `incremental`

**AC**
- After `full_refresh`, every ticker has rows from `history_start_date`, or from its first trading day if it listed later.
- A query of first `trade_date` per ticker confirms which ticker is youngest and that every ticker has at least `min_history_days` sessions by `inception_date` (D11).
- An incremental run on a session day appends only the overlap window plus new days.
- The schedule is paused in dev and active in prod.

---

## E5 — Silver validation and data quality gate · Q2

**Goal:** only valid, deduplicated, calendar-correct rows reach Silver, and failures stop the pipeline (§8.2).
**Learning focus:** data contracts, DQ metrics, fail-fast design.

### E5-S1 Row validation rules — TODO
As a developer, I want each invalid-row rule as a pure function so that rules are tested and explainable.

- [ ] `quality/rules.py`: one function per rule in the §8.2 table, returning a boolean mask and a reason string
- [ ] `apply_rules(df) -> (valid_df, rejected_df_with_reasons)`
- [ ] Unit tests for each rule, including a row that fails multiple rules

**AC**
- Rejected rows carry every applicable reason.
- Valid + rejected row counts equal the input count.

### E5-S2 Silver merge and rejects — TODO
As a developer, I want Silver updated incrementally so that I don't rebuild daily (your answer to Q4).

- [ ] `validate_prices` entry point: read new Bronze rows since the last Silver `source_ingested_at`; dedupe by latest `ingested_at` per key; apply rules; MERGE valid rows into `prices_daily_valid`; append rejected rows
- [ ] Add `sector` from config
- [ ] Decide O17 first: "append rejected rows" as written breaks idempotency (hard rule 4), so rejected rows need a key and a MERGE

**AC**
- Re-running for the same `as_of_date` changes nothing, in both the valid and the rejected tables.
- No duplicate `(ticker, trade_date)` exists.

### E5-S3 Job-level DQ checks and fail-fast — TODO
As the system owner, I want the job to stop on bad data so that downstream models never train on garbage.

- [ ] `quality/checks.py`: min history, uniqueness, missing sessions, reject rate (§8.2); each returns a metrics row
- [ ] Add `max_reject_rate` to `data.yml` and §7 (no hardcoded 5%)
- [ ] Write all checks to `silver.data_quality_metrics`; raise if any has `status = fail`
- [ ] Wire `validate_prices` after `ingest_prices` in the daily job

**AC**
- Injecting a duplicate row into a dev table makes the task fail and the downstream task show "Upstream failed."
- The metrics table records the failing check.
- A repair run after the fix succeeds.

---

## E6 — Silver features · Q2

**Goal:** returns and volatility features per ticker (§8.2).
**Learning focus:** time-series preprocessing (Hands-On ML).

### E6-S1 Returns and volatility — TODO
As a modeler, I want returns and rolling volatility so that the optimizer and diagnostics have inputs.

- [ ] `features/returns.py`: simple and log returns per ticker on its own sessions; `vol_21d`, `vol_63d` annualized
- [ ] `build_features` entry point: recompute for affected tickers over a lookback window (at least the longest volatility window) and MERGE into `silver.returns_daily`
- [ ] Volatility window lengths in config (add the key to §7)
- [ ] Wire `build_features` after `validate_prices` in the daily job, so `returns_daily` stays current from Q2 onward
- [ ] Unit tests with hand-computed values; first row return is null

**AC**
- Values match the hand calculation to 1e-9.
- No return spans a gap larger than one session.

### E6-S2 Common-date returns matrix — TODO
As a modeler, I want an aligned returns matrix so that covariance is valid across US and Canadian tickers (C6).

- [ ] `features/matrix.py`: `returns_matrix(returns_long, tickers, end_date, lookback)`, an inner join on dates all tickers traded
- [ ] Unit test with one ticker missing a holiday

**AC**
- The matrix has no NaNs.
- The row count equals the number of common sessions in the window.

---

## E7 — Forecasting · Q2–Q3

**Goal:** baselines and Prophet forecasts with tracked models and accuracy metrics (§10).
**Learning focus:** forecasting evaluation (Hands-On ML); model lifecycle and registry (AI Engineering).

### E7-S1 Baseline forecasts — TODO · Q2
As a modeler, I want naive and drift baselines so that every model has a bar to beat.

- [ ] `forecasting/baselines.py`: `naive`, `drift` over `next_sessions(exchange, as_of_date, horizon)`
- [ ] `forecast_baselines` entry point → MERGE into `gold.forecasts`
- [ ] Create `resources/portfolio_rebalance.job.yml` with this task and parameters per §9.2: `as_of_date` defaults to `""` and the entry point raises if it is empty; plus `config_dir`, `catalog`, schemas
- [ ] Decide O15 (log or price space for `yhat`) before writing the first forecast rows

**AC**
- Each stock has `horizon_trading_days` rows per model per `as_of_date`, with target dates on valid sessions only.

### E7-S2 Forecast evaluation and rot flags — TODO · Q2
As a modeler, I want past forecasts scored against actuals so that I can see whether any model beats naive.

- [ ] `forecasting/metrics.py`: MAPE, sMAPE, MASE (vs naive), interval coverage
- [ ] `evaluate_forecasts` entry point: score forecasts whose targets are ≤ `as_of_date`; compute `rot_flag` per §10
- [ ] Decide O14 (MASE definition; interval coverage for baselines) and update §10
- [ ] Unit tests: perfect forecast MAPE = 0; a MASE test that matches the O14 definition ("naive vs itself = 1" holds only for relative MAE against naive on the same window)

**AC**
- `gold.forecast_metrics` is populated for every model and ticker that has matured forecasts.
- No metric uses data after `as_of_date`.

### E7-S3 Prophet training and forecasting — TODO · Q3
As a modeler, I want one Prophet model per stock forecasting log prices over trading days.

- [ ] `forecasting/prophet_model.py`: train on `log(adj_close)` ≤ `as_of_date` using config params; predict on `next_sessions` dates; return `yhat` and intervals in the space chosen in O15
- [ ] Unit test on a synthetic trend+seasonality series (small and fast)

**AC**
- The forecast contains no weekend or holiday dates.
- Intervals satisfy `lower ≤ yhat ≤ upper`.

### E7-S4 MLflow tracking and UC registry — TODO · Q3
As an ML engineer, I want every model run tracked and versioned so that each forecast can be traced to the model that made it.

- [ ] MLflow experiment per bundle target from a bundle variable or `experiments` resource (no hardcoded user path); verify on Free Edition
- [ ] `forecast_prophet` entry point: one MLflow run per ticker (params, training window, metrics, `mlflow.prophet` model with signature and input example)
- [ ] Register as `<catalog>.gold.prophet_<ticker_slug>` (`ticker_slug()` from §8.3: `PRL.TO` is not a valid UC name); set alias `champion` on success. Decide whether "champion = latest successful" is what you want
- [ ] Check Free Edition limits on model versions (about one per ticker per rebalance in a backfill)
- [ ] Write `mlflow_run_id` and `model_version` to `gold.forecasts`
- [ ] Add the task in parallel with `forecast_baselines`, both feeding `evaluate_forecasts`

**AC**
- The UC Models UI shows 9 models with a `champion` alias.
- Any `gold.forecasts` row links to an MLflow run.
- A failed ticker does not block the others (it's logged, and that ticker uses the baseline).

### E7-S5 Expected returns for the optimizer — TODO · Q3
As the optimizer, I want an expected return per stock with automatic fallback so that rotten models aren't trusted.

- [ ] `forecasting/expected_returns.py`: `exp(yhat[h] − log(last)) − 1`; use drift when `rot_flag` is set or Prophet is missing
- [ ] Unit tests for the fallback

**AC**
- The output has one row per stock, with a `source` column of `prophet` or `drift`.

---

## E8 — Portfolio optimization · Q3

**Goal:** constrained target weights per risk level, run in parallel (§11, §9.2).
**Learning focus:** constrained optimization, for-each tasks.

### E8-S1 Optimizer — TODO
As the strategy, I want mean–variance weights within sector and asset caps so that each risk level behaves differently.

- [ ] `optimization/mean_variance.py`: SLSQP with the §11 constraints (sector caps as upper limits adding up to more than 1, D12); Σ from `returns_matrix` scaled to horizon
- [ ] Fallback chain: equal-weight projection (itself a small optimization problem) → previous weights; return status and `binding_constraint` per asset
- [ ] Unit tests: weights sum to 1; caps respected; higher λ gives lower portfolio variance; an infeasible config triggers the fallback; when every Technology forecast is negative, the aggressive Technology weight is below its cap and other sectors absorb the difference (D12)

**AC**
- All tests pass.
- Conservative weights have lower ex-ante variance than aggressive weights on the same inputs.

### E8-S2 Weights to whole-share trades — TODO
As the ledger, I want trades in whole shares so that constraint C2 holds.

- [ ] `optimization/trades.py`: target shares via floor; sells before buys; residual cash
- [ ] Unit tests: cash never negative; no fractional shares; zero-change rebalance gives `hold` actions

**AC**
- Post-trade value equals pre-trade value (no costs, C1).

### E8-S3 Allocate-and-rebalance task with for-each — TODO
As the system owner, I want all three risk levels simulated in parallel so that I can compare them (D6).

- [ ] Add `risk_level` (validated against the config's `risk_levels` keys) and `git_sha` (`${bundle.git.commit}`) to `RunContext` per §7 runtime parameters
- [ ] `allocate_and_rebalance` entry point taking `--risk_level`: optimizer → `gold.target_allocations`; trades → `gold.portfolio_ledger`; record → `gold.allocation_decision_log` (config hash, git SHA, model versions, fallback)
- [ ] Day 0 (D11): with no prior ledger rows and `as_of_date == inception_date`, the strategy starts from `initial_capital` in cash (moved here from E9-S1, because the first rebalance needs it)
- [ ] Add a `for_each_task` over `risk_levels` (concurrency 3) after `evaluate_forecasts`

**AC**
- One rebalance run produces allocations, ledger rows, and decision-log rows for all three `strategy_*` portfolios.
- Re-running the same `as_of_date` is idempotent (MERGE by key).

---

## E9 — Ledgers, benchmarks, and simulation · Q3

**Goal:** daily portfolio valuation and a backfilled history of strategies vs benchmarks (§8.3, §9.3).
**Learning focus:** stateful pipelines, condition / run-job / for-each tasks, repair runs.

### E9-S1 Benchmark initialization — TODO
As an evaluator, I want buy-and-hold benchmarks so that strategies have a fair comparison.

- [ ] `ensure_benchmarks_initialized`: on the run where `as_of_date == inception_date` (D11), buy whole shares of each benchmark with `initial_capital`; write `initial` ledger rows
- [ ] History guard (§9.2 Day 0): the day-0 run fails with a clear message if any universe ticker has fewer than `min_history_days` valid rows up to `inception_date`

**AC**
- Exactly one `initial` event per benchmark exists, no matter how many times the task runs.

### E9-S2 Daily mark-to-market — TODO
As an evaluator, I want daily portfolio values so that I can chart performance between rebalances.

- [ ] `ledger/valuation.py`: positions as of each date (from ledger) × `adj_close` + cash; daily and cumulative returns; realized and unrealized PnL using average cost
- [ ] Decide O13 (which dates get a valuation across XNYS/XTSE holidays, and how that fits hard rule 8)
- [ ] `mark_to_market` entry point with optional `--start_date` for range recompute (add `start_date` to `RunContext`); replace-by-key writes
- [ ] Unit tests on a 3-day hand-worked example including a rebalance, plus a day when only one exchange is open

**AC**
- Values match the hand example.
- Recomputing a range is idempotent.

### E9-S3 Wire the daily job end to end — TODO
As the system owner, I want the daily job to trigger rebalances automatically on rebalance days.

- [ ] Add tasks `check_rebalance_day` (sets task value; `run_if: ALL_DONE` with the price-freshness check from §9.1.1; depends on `build_features` and, if E13-S3 is done, `build_sentiment_features`), `is_rebalance_day` (`condition_task`), `run_portfolio_rebalance` (`run_job_task` passing `as_of_date`), `mark_to_market` (`run_if: NONE_FAILED`). `build_features` is already wired by E6-S1
- [ ] Test in dev by running with `as_of_date` set to a rebalance day and to a non-rebalance day

**AC**
- On a rebalance day the child job runs and the ledger updates.
- On other days the child task shows "Excluded" and valuation still runs.

### E9-S4 Historical backfill job — TODO
As the system owner, I want to simulate the strategy from inception to today so that I have history to evaluate before going forward live.

- [ ] `list_rebalance_dates` entry point → task value JSON list
- [ ] `resources/portfolio_backfill.job.yml` with `start_date` / `end_date` parameters (a full backfill starts at `inception_date`): for-each (concurrency 1) `run_job_task` → `portfolio_rebalance`, then `mark_to_market` over the range. Verify on Free Edition that `for_each_task` can wrap a `run_job_task`
- [ ] Run in dev on a 6-month window; then on the full range
- [ ] Deliberately fail one iteration and recover with a repair run

**AC**
- Every rebalance date in range has ledger rows for all strategies.
- Valuation is continuous with no gaps on the sessions chosen in O13.
- The repair run completes the remaining iterations.

---

## E10 — Evaluation and publishing · Q4

**Goal:** comparison metrics and a stable serving contract (§12, §8.4).

### E10-S1 Performance comparison — TODO
As an evaluator, I want MTD, YTD, and since-inception returns vs each benchmark so that I can answer "does the strategy beat buy-and-hold?"

- [ ] `evaluation/performance.py` + `compute_performance` entry point → `gold.performance_comparison`
- [ ] Unit tests on a known valuation series

**AC**
- Results match the hand calculation.
- Every strategy × benchmark × period combination is present for the latest date.

### E10-S2 Serving views — TODO
As the app, I want stable views so that dashboard queries don't break when gold tables evolve.

- [ ] `publish_serving` entry point: `CREATE OR REPLACE VIEW` for every §8.4 view, including `v_data_quality` for the Data health page
- [ ] Contract test: the column list of each view matches a checked-in spec

**AC**
- The views exist in dev and prod and return data.
- A gold column rename fails the contract test, not the app.

---

## E11 — Streamlit Databricks App · Q4

**Goal:** a dashboard deployed with the bundle (§13).
**Learning focus:** Databricks Apps, app resources and permissions.

### E11-S1 App skeleton deployed by bundle — TODO
As a user, I want the dashboard deployed like everything else so that it's versioned and reproducible.

- [ ] `app/app.py`, `app/app.yaml`, `app/requirements.txt` (streamlit, databricks-sql-connector, databricks-sdk)
- [ ] `resources/dashboard.app.yml`: app resource with a SQL warehouse resource binding; warehouse ID passed via env
- [ ] Grant the app's identity `SELECT` on the `serving` schema only

**AC**
- `bundle deploy` + `bundle run dashboard` starts the app.
- The app can query `serving` and is denied on `gold`.

### E11-S2 Dashboard pages — TODO
As a user, I want to compare strategies with benchmarks and inspect allocations and data health.

- [ ] Pages per §13; risk-level dropdown filters views
- [ ] Cache queries (`st.cache_data`, TTL 1 hour)

**AC**
- All five pages (§13) render from prod data.
- Changing the dropdown re-filters without running any job.

---

## E12 — Monitoring and hardening · Q4

**Goal:** the system runs unattended, and problems are visible and recoverable.

### E12-S1 Alerts and runbook — TODO
- [ ] Failure notifications on all jobs (verify that they arrive)
- [ ] Add `docs/runbook.md`: failed daily run, bad data / `full_refresh`, failed backfill iteration, rotating the CI token
- [ ] Monthly `full_refresh` handling for adj_close restatements (R3), as a scheduled parameterized run or a step before rebalance

**AC**
- Each runbook scenario has been executed once in dev.

### E12-S2 Staging smoke test in CI (stretch) — TODO
- [ ] `staging` target + catalog; the CI job deploys and runs the daily job on a fixed historical `as_of_date` window, then asserts DQ pass and row counts

**AC**
- The PR pipeline includes a passing end-to-end smoke stage.

---

## E13 — News and sentiment, scored by an Agno agent or ai_query (R9) · Q2–Q3

**Goal:** daily, point-in-time sentiment features from news, tested as a forecasting challenger (§10.1, §8.2.1).
**Learning focus:** Agno toolkits, agent or ai_query scoring, structured outputs, prompt versioning, LLM evaluation and tracing (AI Engineering).

### E13-S1 News collection with Agno toolkits — TODO · Q2
As a modeler, I want recent news per ticker collected daily so that sentiment history starts accumulating.

- [ ] `ingestion/news.py`: call the Agno Yahoo Finance news function and the DuckDuckGo news toolkit directly per ticker; normalize to the `bronze.news_articles` shape; `article_id` = hash of normalized URL
- [ ] Respect `max_articles_per_ticker` and `lookback_hours`; handle empty results and tool errors per ticker without failing the whole task
- [ ] `ingest_news` entry point → append to Bronze; add it to `daily_market_data` in parallel with `ingest_prices`
- [ ] Unit tests with recorded tool responses (no network)

**AC**
- After a daily run, each universe ticker has its news rows (or a logged "no news").
- The same article fetched twice gets the same `article_id` (Bronze is append-only; dedupe is tested in E13-S2).
- Until E9-S3 exists, `build_sentiment_features` (E13-S3) is the last task of its branch; nothing downstream depends on it yet.

### E13-S2 Sentiment agent with structured output (R9) — TODO · Q2
As a modeler, I want each article scored consistently so that the scores can become features.

- [ ] `agents/schemas.py`: pydantic `ArticleSentiment` (score, label, relevance, confidence, rationale)
- [ ] `agents/prompts/sentiment_v1.md`: the scoring rubric (what counts as positive or negative *for this ticker*, how to rate relevance)
- [ ] `agents/sentiment.py`: an Agno `Agent` with the configured model, temperature 0, and the output schema, scoring plain Python article data (R9 resolved in E1-S6; `ai_query` only as contingency); batch scoring with retry; invalid outputs are logged and skipped
    - the model to connect needs to use DatabricksOpenAI and set *use_ai_gateway* to true
- [ ] Set `effective_session_date` with `calendars.effective_session_date()` (E3-S3)
- [ ] `score_sentiment` entry point: score only articles not yet scored for the current `prompt_version`; MERGE into `silver.news_sentiment`
- [ ] Unit tests with a mocked model/endpoint returning fixed outputs, including one invalid output

**AC**
- Every stored row passes schema validation and carries `model_name` and `prompt_version`, regardless of which scorer path was used.
- Re-running the same day makes zero LLM calls.
- Re-running doesn't create duplicate `(article_id, ticker, prompt_version)` rows in Silver.

### E13-S3 Daily sentiment features — TODO · Q2
As a modeler, I want sentiment aligned to trading sessions without look-ahead so that it can be a model input.

- [ ] `features/sentiment.py`: uses `calendars.effective_session_date()` (built and tested in E3-S3)
- [ ] Relevance-weighted daily mean, `article_count`, 3- and 7-session rolling means; no-news sessions → count 0, neutral 0
- [ ] `build_sentiment_features` entry point → MERGE into `silver.sentiment_daily`
- [ ] Wire the branch into the daily job, parallel to the price branch. If `check_rebalance_day` already exists (E9-S3 done), make it depend on `build_sentiment_features`; otherwise E9-S3 does that
- [ ] Add a coverage `warn` check to `silver.data_quality_metrics`
- [ ] Unit tests: rolling windows over sessions; no-news sessions; relevance weighting (session-mapping tests live in E3-S3)

**AC**
- Feature values match a hand-worked example.
- Making `score_sentiment` fail in dev still lets valuation run, and the run is marked failed with a notification.

### E13-S4 Agent evaluation and tracing — TODO · Q2
As an ML engineer, I want to measure the agent's scoring quality so that I can trust it and compare prompt or model changes.

- [ ] Label about 100 real headlines from Bronze → `tests/fixtures/sentiment_eval.jsonl`
- [ ] `agents/eval.py`: score the set, then compute label accuracy, score correlation, and consistency (re-score 20 articles); log to an MLflow experiment tagged with model and prompt version
- [ ] Enable MLflow tracing for agent runs (from the E1-S6 findings)
- [ ] Write a `sentiment_v2` prompt and compare it against v1 with the eval

**AC**
- MLflow shows eval runs for v1 and v2 side by side.
- The adopted prompt version is recorded in `sentiment.yml` with the reason in an ADR.

### E13-S5 Prophet + sentiment challenger — TODO · Q3
As a modeler, I want to test whether sentiment improves forecasts so that I only use it if it actually helps.

- [ ] `forecasting/prophet_sentiment.py`: Prophet with `sentiment_3d` and `article_count` regressors; future regressor values per `future_regressor_policy`; skip a ticker if it has fewer than `min_sentiment_sessions` of history
- [ ] `forecast_prophet_sentiment` task in `portfolio_rebalance`, parallel to `forecast_prophet`; separate UC models `<catalog>.gold.prophet_sentiment_<ticker>`
- [ ] Model selection in `expected_returns.py`: use `prophet_sentiment` for a ticker only after it beats `prophet` on MASE for `min_eval_periods` consecutive rebalances; record the chosen model in the decision log
- [ ] Unit tests: regressor decay; skip when history is short; selection logic

**AC**
- `gold.forecast_metrics` compares `prophet` and `prophet_sentiment` per ticker.
- The decision log shows which model fed each allocation.
- The forecast-quality page shows the comparison.

---

## Stretch backlog (only after Q4 exit criteria)

- Agentic news research mode: the agent picks queries and sources, with a grounding check that keeps only URLs returned by tool calls
- Sentiment tilt in the optimizer (adjust μ by recent sentiment) as an alternative to the Prophet regressor
- A lexicon or FinBERT baseline scorer to compare against the LLM agent

- Sharpe ratio, max drawdown, turnover metrics (O9)
- Lakeflow Declarative Pipelines with expectations as an alternative Bronze→Silver implementation (to compare with E5)
- Additional model (ETS / statsforecast) competing with Prophet for the `champion` alias
- An app button that triggers a dev rebalance via the Jobs API
- Corporate actions table if `adj_close` proves insufficient
