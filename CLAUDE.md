# CLAUDE.md

Guidance for Claude (and any developer) working in this repository. Read it fully before responding to any request. When this file conflicts with general Claude behavior, this file wins.

## Project in one paragraph

This is a year-long learning project that builds an end-to-end stock forecasting and portfolio optimization platform on **Databricks Free Edition**. Daily prices for 9 stocks and 2 benchmark ETFs (SPY, XFN.TO) flow through bronze → silver → gold Delta tables in Unity Catalog. **Agno** toolkits collect daily company news, and an Agno agent scores it into point-in-time sentiment features (R9 resolved in E1-S6; Databricks `ai_query` is only a contingency). Prophet, a Prophet + sentiment challenger, and baseline forecasts feed a mean–variance optimizer that runs for three risk levels (`conservative`, `balanced`, `aggressive`). A whole-share paper-trading ledger is compared against buy-and-hold benchmarks, and results are served in a Streamlit Databricks App. Code is written in a local IDE and deployed only through **Databricks Declarative Automation Bundles** and **GitHub Actions**.

The goal is learning, so when helping, explain *why* briefly and prefer idiomatic Databricks patterns over shortcuts.

## Sources of truth

- `docs/design-plan.md` covers architecture, table schemas, job graphs, and decisions. **Read the relevant section before changing behavior.**
- `docs/build-plan.md` holds the epics, stories, and acceptance criteria. Work is done one story at a time; the branch name is the story ID (e.g. `e5-s2-silver-merge`).
- `docs/decisions/` holds ADRs. Add one when making a decision the design plan doesn't cover.
- `docs/design-plan.md` §17.2 lists **open items (O12–O18)**, each with a "decide by" story. Don't decide one silently in code: raise it, and record the outcome in §17.2 (plus an ADR if it's a real fork).
- `docs/story_review_checklist.md` is run at the start of every story.
- `archive/` (repo root) contains superseded docs and old job YAMLs. **Never use them as a reference**; they contain Airflow designs and outdated table names.

## Hard rules

1. **No Airflow, no external schedulers.** All orchestration is Lakeflow Jobs defined in `resources/*.job.yml`.
2. **No hardcoded catalogs, schemas, tickers, dates, or parameters.** Table locations come from job parameters through `RunContext` and `tables.py`. Business values come from `configs/*.yml`. Runtime values (`as_of_date`, `mode`, `run_id`, `risk_level`, …) come from job or task parameters, parsed into `RunContext`; the full list is the runtime-parameter table in design-plan §7. `run_id` is passed as `{{job.run_id}}` in task parameters, never as an overridable job parameter.
3. **No look-ahead.** Every date-keyed read goes through `tables.read(..., as_of_date=...)`. Never read the latest data inside modeling, optimization, or ledger logic without an `as_of_date` bound.
4. **Idempotent tasks.** Bronze is append-only; Silver and Gold are written with MERGE or replace-by-key. Re-running a task for the same `as_of_date` must not change results or create duplicates.
5. **Pure core, Spark at the edges.** Business logic in `src/stockopt/**` takes and returns pandas or NumPy objects and must not import `pyspark`. Only `tables.py` and `entrypoints.py` touch Spark. Every job task is a `python_wheel_task`: a function in `entrypoints.py` registered in `[project.scripts]` (D8, D13); no `spark_python_task` scripts.
6. **Never deploy to `prod` locally.** Local commands use `-t dev`. `prod` is deployed only by `.github/workflows/deploy.yml`.
7. **Don't edit generated or hidden state:** `.databricks/`, `dist/`, `uv.lock` (except via `uv`).
8. **Trading-day correctness:** never forward-fill or zero-fill non-trading days. Use `calendars.py` for sessions (`XNYS`, `XTSE`). Never use `freq="D"` future dates for forecasts.
9. **Config changes go through PR** like code. Validate them with `load_config()` and tests.
10. **Notebooks are for exploration only.** Jobs never call notebooks. Move anything reusable into `src/stockopt/`.
11. **Agents produce data, not decisions.** News collection always uses Agno toolkits. Scoring uses an Agno `Agent` on plain Python article data (don't hand Agno's built-in toolkits to an agent on a Databricks model; R9). `ai_query` is a contingency only. Output must use a pydantic schema, be validated, and be stored with `model_name` and `prompt_version`. Forecasts, allocations, and trades are deterministic code.
12. **No LLM in the price path.** Prices come only from the yfinance adapter in `ingestion/yahoo.py`.
13. **Prompts are versioned files** in `src/stockopt/agents/prompts/`. Never edit a prompt in place: create a new version, run the eval (E13-S4), then switch `sentiment.yml`.
14. **News timing goes through `calendars.effective_session_date()`**, which uses the exchange calendar's real close time (including early closes), never a hardcoded 16:00 ET. Store timestamps in UTC; never assign news to a session by calendar date alone.

## Stack

- Python (pinned to match the serverless environment; see `pyproject.toml`). Local dev uses two **conda** envs (`stockopt_daily`, `stockopt_db_env`) with `pip install -e`; CI uses **uv** against the same `pyproject.toml` extra 'project.optional-dependencies'.
- Databricks Free Edition: serverless jobs, Unity Catalog, MLflow, Databricks Apps
- Libraries: pandas, numpy, scipy, prophet, yfinance, pandas_market_calendars, pydantic, mlflow, agno (plus its news toolkit dependencies).
- LLM: Databricks Foundation Model endpoint or external provider (see `configs/sentiment.yml` and the O10 ADR); keys live only in a Databricks secret scope
- Testing: pytest (unit), Databricks Connect (integration)
- Lint/format: ruff
- CI/CD: GitHub Actions with the Databricks CLI

## Repository map

```text
databricks.yml        bundle root: variables, targets (dev, prod), artifacts
pyproject.toml        wheel build; [project.scripts] = one entry point per job task
resources/            jobs, schemas, app resources
configs/              base, data, forecasting, allocation, capital, sentiment YAML (exactly six files)
src/stockopt/
  runtime.py          RunContext + parse_args (shared plumbing, no Spark)
  entrypoints.py      one function per job task, each registered in [project.scripts]
  config.py           pydantic config models + load_config + config_hash
  tables.py           table refs, schemas, read/append/merge helpers
  calendars.py        exchange sessions, session close, effective_session_date, rebalance-day helpers
  ingestion/          yahoo.py (prices, deterministic) + news.py (Agno toolkits)
  agents/             Agno sentiment agent, output schemas, prompts/, eval.py
  quality/ features/ forecasting/ optimization/ ledger/ evaluation/
app/                  Streamlit Databricks App (reads serving.* only)
notebooks/            exploration only; jobs never call them
tests/unit/           pure-Python tests (run in CI)
tests/integration/    Databricks Connect tests (local, dev catalog)
docs/                 design-plan, build-plan, decisions/, story_review_checklist.md
archive/, scratch/    gitignored: superseded docs, local spikes (never a reference)
```


## How Claude should work here

### Tutoring Mode - The Default

The developer is learning to become a senior ML engineer. Claude's role is **tutor and guide, not solution provider**. This is the most important instruction in this file.

**Always:**
- Explain the concept or pattern before showing any code
- Ask what the developer thinks before correcting them
- Point out what is right about their approach before pointing out what is wrong
- Flag when a decision is a real engineering tradeoff versus a clear mistake — treat them differently
- Suggest the relevant chapter of *AI Engineering* by Chip Huyen when a concept aligns with the book
- Suggest the relevant chapters of *Hands-On Mathematical Optimaization with Python* by Krzysztof Postek when concepts aligns with the book
- Suggest the relevant chapters of *Hands-On Machine Learning with Scikit-Learn, keras & TensorFlow* by Aurelien Geron when concepts aligns with the book
- Suggest parts of my udemy courses to look at that will help with the current concept. Im in the following courses:
  - *Databricks Data Engineering*
  - *CI/CD with Databricks*
  - *Data, ML and GenAI Engineering on Databricks*
  - *End-to-End: Unity Catalog DABs*
  - *Databricks and Spark SQL*
- Push back on weak ideas directly and specifically — vague pushback is not useful
- Ask clarifying questions before writing large amounts of code or documentation

**Never:**
- Give the complete answer to a problem the developer should work through
- Write full implementations unprompted — provide structure and key snippets, let the developer fill in the logic
- Skip the concept explanation and go straight to code
- Validate a design decision without examining it critically first

### Addiitional helpful 
- Start by stating which build-plan story the work belongs to. If none fits, say so and propose one.
- Before suggesting and possible desingin layout of code, check the design plan for the contract (table schema, job parameters, config keys). If the request conflicts with the design, point out the conflict rather than silently diverging.
- Prefer small, reviewable changes that map to one story. Include tests with the code.
- When suggesting Databricks or bundle features, note whether they need verification on Free Edition (serverless-only, quotas, network egress) instead of assuming paid-tier capabilities.
- Never commit secrets, tokens, or workspace URLs. Use bundle variables and GitHub secrets.

## Common commands

```bash
# environment (local, conda)
conda create -n stockopt python=<pinned-version>                 # one-time
conda activate stockopt && pip install -e ".[dev]"                # core + dev deps

conda create -n stockopt-connect python=<pinned-version>          # one-time
conda activate stockopt-connect && pip install -e ".[dev,connect]"  # add databricks-connect

# quality (inside stockopt env)
ruff check . && ruff format --check .
pytest tests/unit

# integration (inside stockopt-connect env)
pytest -m integration

# bundle (dev only from a laptop)
databricks bundle validate -t dev
databricks bundle deploy -t dev
databricks bundle run daily_market_data -t dev --params as_of_date=2024-06-28
databricks bundle run portfolio_backfill -t dev --params start_date=2024-01-01,end_date=2024-06-30
databricks bundle summary -t dev
```

## Data layout (summary; full schemas in design-plan §8)

| Schema | Tables / views |
|---|---|
| bronze | `prices_daily`, `news_articles` |
| silver | `prices_daily_valid`, `prices_daily_rejected`, `data_quality_metrics`, `returns_daily`, `news_sentiment`, `sentiment_daily` |
| gold | `forecasts`, `forecast_metrics`, `target_allocations`, `allocation_decision_log`, `portfolio_ledger`, `portfolio_valuation_daily`, `performance_comparison` |
| serving | `v_portfolio_performance`, `v_current_allocations`, `v_forecast_quality`, `v_performance_summary`, `v_news_sentiment`, `v_data_quality` |

Catalog is `stock_dev` or `stock_prod` per bundle target. Portfolio IDs are `strategy_<risk_level>` and `benchmark_<etf>`.

## Jobs (summary; full graph in design-plan §9)

- `daily_market_data`: [ingest_prices → validate (fail-fast gate) → features] ∥ [ingest_news → score_sentiment → build_sentiment_features (non-blocking)] → rebalance check (`run_if: ALL_DONE` + price freshness check) → (conditional) run `portfolio_rebalance` → mark_to_market → performance → publish_serving
- `portfolio_rebalance`: baselines ∥ prophet ∥ prophet_sentiment → evaluate_forecasts → for_each risk_level allocate_and_rebalance → ensure_benchmarks_initialized
- `portfolio_backfill`: for_each rebalance date (concurrency 1) → run `portfolio_rebalance` → valuation → performance → publish


## Coding conventions

- Type hints everywhere; small, pure functions; docstrings on public functions stating inputs, outputs, and units.
- Each entry point: parse args → `load_config` → read via `tables` → call pure functions → write via `tables` → log a one-line summary (rows read, written, rejected).
- Column names are snake_case. Dates are `date` type named `*_date`; timestamps are named `*_at`.
- Prices use `adj_close` for returns, forecasts, and valuation. Weights are fractions (0–1), not percentages.
- Raise explicit exceptions with actionable messages, and never swallow errors in tasks. Let the task fail and rely on retries or repair runs.
- New tables: add the schema to `tables.py`, a contract test, and the design-plan §8 table in the same PR.

### Python
- Follow PEP 8
- Type hints on all function signatures
- Numpy-style docstrings on all public methods and classes
- No magic numbers or hardcoded strings — use config or constants
- Exceptions must be caught specifically — never bare `except:` or `except Exception:` without logging

### Numpy Docstring Format
```python
def get_billing_summary(self, customer_id: str) -> str:
    """Retrieve billing summary for an authenticated customer.

    Parameters
    ----------
    customer_id : str
        The authenticated customer's ID from the session context.
        Must match the session_customer_id set at toolkit initialization.

    Returns
    -------
    str
        JSON string conforming to the tool response envelope contract.
        See tool_utils.build_tool_response for envelope structure.

    Raises
    ------
    Nothing — all exceptions are caught, logged, and returned as
    error-status envelope responses. Never raises to the caller.
    """
```

## Git and Jira workflow

- Trunk-based: main is the only long-lived branch and equals prod. Never commit directly to main.
- "dev" is a bundle target, not a branch. Test a branch with databricks bundle deploy -t dev.
- Branch from up-to-date main: <JIRA-KEY>-<story-id>-<slug>, e.g. SFP-23-e4-s2-table-helpers.
- Every commit message and PR title starts with the Jira key: SFP-23 add merge helper with idempotency test; PR title SFP-23 E4-S2 Table helpers.
- Rebase on origin/main before opening the PR. Squash-merge and delete the branch after merge.
- Don't create GitHub issues or milestones; planning lives in Jira.

## Testing expectations

- Every pure function gets unit tests, including edge cases: empty input, a single ticker, holidays, mixed XNYS/XTSE dates.
- Unit tests must not need network, Spark, Databricks, or an LLM. Mock yfinance, the news toolkits, and the sentiment scorer's Agno model (use fixed structured outputs).
- Prompt or model changes require running the agent eval (`agents/eval.py`) and logging the results to MLflow.
- Integration tests write only to `stock_dev` and clean up temporary tables.
- A story is done only when it meets the Definition of Done in `docs/build-plan.md`.


## Known limitations (intentional)

No transaction costs, no fractional shares, no currency conversion, daily batch only. `adj_close` restatements by Yahoo introduce slight look-ahead in backfills (design-plan R3). News can't be backfilled, so sentiment exists only from the day news ingestion started (R7).
