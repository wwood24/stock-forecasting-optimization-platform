# Design Plan — Stock Forecasting & Portfolio Optimization Platform

| | |
|---|---|
| Status | Draft v1.0 — supersedes `00_job_dependency_graph.md`, `00_system_depency_graph.md`, `00_system_overview.md`, `01_data_architecture.md`, `02_forecasting_design.md` (move these to `docs/archive/`) |
| Owner | You (ML Engineer / builder) |
| Platform | Databricks Free Edition (serverless, Unity Catalog), local IDE, GitHub + GitHub Actions |
| Orchestration | Databricks Lakeflow Jobs defined in Databricks Declarative Automation Bundles. **No Airflow.** |
| Companion docs | `build-plan.md` (epics, stories, tasks), `CLAUDE.md` (assistant/dev conventions) |

Items marked **[ASSUMED]** are defaults I chose where the old docs were silent or contradictory. Each one is listed in §17 so you can confirm or change it.

---

## 1. Purpose

This is a year-long learning project to build ML Engineering skills. You will build an end-to-end system that:

1. ingests daily market data for a small stock universe and two benchmark ETFs,
2. collects company news with **Agno** toolkits and scores it into sentiment features with an Agno agent,
3. validates and engineers features from prices and sentiment,
4. forecasts prices per ticker (baselines, Prophet, and a Prophet + sentiment challenger), tracked in MLflow,
5. turns forecasts into risk-level-constrained target allocations,
6. simulates a paper-trading portfolio forward in time against buy-and-hold benchmarks,
7. serves results in a Streamlit app running as a Databricks App.

The project optimizes for learning: everything is developed in a local IDE and deployed with bundles through CI/CD.

### 1.1 Learning goals

| Area | What you'll practice |
|---|---|
| Databricks platform | Unity Catalog, Delta tables, serverless jobs, task values, condition/for-each/run-job tasks, repair runs, MLflow on Databricks, Databricks Apps |
| Software engineering | Python packaging (wheel), `src/` layout, config contracts, unit vs integration testing, idempotent jobs |
| DevOps | Databricks Declarative Automation Bundles (targets, variables, resources), GitHub Actions CI/CD, secrets, branch protection |
| ML (Hands-On ML tie-in) | Time-series preprocessing, baselines, rolling-origin backtesting, forecast evaluation |
| ML Eng (AI Engineering tie-in) | Model lifecycle, model registry and aliases, monitoring for forecast rot, feature contracts |
| Agentic AI (AI Engineering tie-in) | Agno agents and toolkits, structured outputs, prompt versioning, LLM evaluation, tracing, cost and determinism controls |

## 2. Scope

**In scope:** daily batch ingestion, news collection and LLM sentiment scoring with Agno, medallion layers, per-ticker forecasting, constrained optimization, ledger simulation, benchmark comparison, dashboard, CI/CD.

**Out of scope (non-goals):** real trading or broker integration, intraday or streaming data, transaction costs, taxes, currency conversion, fractional shares, Airflow or any external scheduler, agents making allocation or trade decisions, LLMs producing price data, backfilling historical news beyond what sources return.

## 3. Constraints and domain rules

These come from the original overview.

| # | Rule | Design consequence |
|---|---|---|
| C1 | No transaction costs; trades execute at that day's close | Trade value = shares × `adj_close` on the trade date |
| C2 | No fractional shares | Target weights are converted to whole shares (floor); leftover stays as cash |
| C3 | Three risk levels: `conservative`, `balanced`, `aggressive` | `risk_level` is a switch that maps to numeric optimizer parameters in `allocation.yml` (§7) |
| C4 | No CAD/USD conversion | Prices are treated as one unit of account. This is documented as a known simplification. |
| C5 | Markets are closed weekends and holidays | Only real trading days exist in Silver. Nothing is forward-filled or zero-filled. |
| C6 | US and Canadian exchanges have different holidays | Each ticker is validated against its own exchange calendar (`XNYS` / `XTSE`). Cross-asset matrices use only dates where all assets traded. |
| C7 | No look-ahead | Every job takes an `as_of_date` and reads only data with `trade_date <= as_of_date` |
| C8 | News is point-in-time | Each article is assigned to the first session whose close comes after `published_at` (§8.2.1), so a feature for `trade_date` t only uses news known before t's close |

## 4. Architecture overview

```mermaid
flowchart LR
  subgraph Local["Local IDE (VS Code)"]
    code[src/stockopt + tests] --> git[(GitHub)]
  end
  git -->|PR: CI| ci[GitHub Actions: lint, unit tests, bundle validate]
  git -->|merge to main: CD| cd[GitHub Actions: bundle deploy -t prod]
  subgraph DBX["Databricks Free Edition workspace"]
    jobs[Lakeflow Jobs] --> bronze[(bronze)] --> silver[(silver)] --> gold[(gold)] --> serving[(serving views)]
    jobs --> mlflow[MLflow + UC model registry]
    serving --> app[Databricks App: Streamlit]
  end
  cd --> DBX
  yahoo[Yahoo Finance via yfinance] --> jobs
  news[News via Agno toolkits] --> jobs
  jobs <--> llm[LLM endpoint: Agno agent or ai_query fallback]
```

Design principles:

1. **Every task is restartable and idempotent.** Re-running a task for the same `as_of_date` produces the same result (MERGE or replace-by-key, never blind append beyond Bronze).
2. **Config is a contract.** Business parameters live in versioned YAML, validated at task start. Runtime parameters (`as_of_date`, `mode`) are job parameters.
3. **Spark at the edges, pure Python in the core.** The data is tiny (about 10 tickers × daily rows). Reads and writes use Spark and Delta. Transformation, forecasting, optimization, and ledger logic are pure pandas or NumPy functions so they unit-test in milliseconds without a cluster.
4. **Fail fast at the Silver gate.** If validation fails, nothing downstream runs.
5. **Consumers read only `serving`.** The app never touches Bronze or Silver or runs model logic.
6. **Agents produce data, not decisions.** News is gathered by Agno toolkits and scored by an agent — an Agno `Agent` by default, or Databricks `ai_query` as a fallback (R9). Their outputs follow pydantic schemas, are validated, are versioned by prompt and model, and are stored like any other data. Deterministic code makes every forecast, allocation, and trade.
7. **LLMs never touch prices.** OHLCV comes from the deterministic yfinance adapter. An LLM in that path would add cost, run-to-run variation, and hallucination risk to the table everything else depends on.

## 5. Environments and deployment

Free Edition gives you one workspace, so environments are separated by **catalog**, not by workspace.

| Bundle target | Mode | Catalog | Who deploys | Schedules |
|---|---|---|---|---|
| `dev` (default) | `development` | `stock_dev` | You, from the local CLI | Paused automatically by development mode |
| `prod` | `production` | `stock_prod` | GitHub Actions only, on merge to `main` | Active |

Catalog-per-environment is **[ASSUMED]**. If Free Edition won't let you create catalogs, fall back to one catalog with schema prefixes. Because table locations always come from bundle variables, that change touches only `databricks.yml`. Verifying this is the first spike in the build plan.

Schemas (`bronze`, `silver`, `gold`, `serving`) are declared as bundle resources. Jobs receive the resolved names via `${resources.schemas.<name>.name}` and never hardcode them. Development mode prefixes dev resource names, and this design handles that automatically.

### 5.1 Free Edition considerations (verify early)

- **Serverless compute only.** All jobs use serverless environments with dependencies declared in the bundle. No cluster configs.
- **Outbound internet.** Confirm that serverless can reach Yahoo Finance. If it can't, the fallback is to run ingestion locally through Databricks Connect (the Python runs locally and writes to Unity Catalog) or land CSVs in a UC volume. Either way the Bronze contract stays the same.
- **Library installs.** Confirm `prophet` installs and runs in the serverless environment.
- **Quotas.** Expect limits on concurrent tasks, compute, and apps. Keep for-each concurrency low (≤3).
- **Auth for CI.** Start with a personal access token stored as a GitHub secret. Upgrade to a service principal with OAuth if Free Edition allows it.
- **LLM access for agents.** Check whether Free Edition offers a Foundation Model API endpoint (Agno can call it through its OpenAI-compatible model class). If not, use an external provider with the API key in a Databricks secret scope; that also requires outbound access to the provider.
- **News egress.** Confirm serverless can reach the news sources (Yahoo news, DuckDuckGo).

## 6. Repository layout

```text
stock-forecast-platform/
├── CLAUDE.md
├── README.md
├── databricks.yml                 # bundle root: variables, targets, artifacts
├── pyproject.toml                 # setuptools manage; builds the stockopt wheel
├── configs/                        # business config (versioned, validated)
│   ├── base.yml                   # universe: tickers, sectors, exchanges, benchmarks
│   ├── data.yml                   # history start, min history, fetch overlap
│   ├── forecasting.yml            # horizon, Prophet params, rot thresholds
│   ├── allocation.yml             # risk_level -> optimizer params, sector caps
│   ├── capital.yml                # initial capital, inception date, rebalance rule
│   └── sentiment.yml              # news sources, LLM settings, prompt version, feature windows
├── resources/                     # bundle resource definitions
│   ├── schemas.yml
│   ├── daily_market_data.job.yml
│   ├── portfolio_rebalance.job.yml
│   ├── portfolio_backfill.job.yml
│   └── dashboard.app.yml
├── src/stockopt/
│   ├── config.py                  # pydantic models + loader
│   ├── tables.py                  # table name resolution + read/write helpers (enforces as_of_date)
│   ├── calendars.py               # exchange calendars, trading-day helpers
│   ├── ingestion/                 # prices (yfinance adapter) + news (Agno toolkits)
│   ├── agents/                    # Agno agents, pydantic output schemas, prompts/ (versioned)
│   ├── quality/
│   ├── features/
│   ├── forecasting/
│   ├── optimization/
│   ├── ledger/
│   ├── evaluation/
│   └── entrypoints.py             # one function per job task (wheel entry points)
├── app/                           # Streamlit Databricks App
│   ├── app.py
│   ├── app.yaml
│   └── requirements.txt
├── notebooks/                     # exploration only, never called by jobs
├── tests/
│   ├── unit/                      # pure Python, run in CI
│   ├── integration/               # Databricks Connect, run locally against dev
│   └── fixtures/
├── docs/
│   ├── design-plan.md
│   ├── build-plan.md
│   ├── decisions/                 # ADRs: one file per decision
│   └── archive/                   # superseded original docs
└── .github/workflows/
    ├── ci.yml
    └── deploy.yml
```

The deployed bundle syncs `configs/` to the workspace. Jobs receive `--config_dir=${workspace.file_path}/configs`; locally it defaults to `./configs`. Changing configs therefore goes through PR and CI/CD like code.

## 7. Configuration contract

Your existing YAML files must be reconciled against this contract (build plan E3). The `environment.yml` responsibilities are split up: environment differences move to bundle targets, `run_id` comes from Databricks (`{{job.run_id}}`), and data-window settings move to `data.yml`. `runtime.yml` is retired; its values become job parameters.

```yaml
# base.yml
universe:
  - {ticker: "AAPL", sector: "Technology", exchange: "XNYS", asset_type: "stock"}   # example
  # ... 8 stocks total
benchmarks:
  - {ticker: "SPY",    exchange: "XNYS", asset_type: "benchmark", name: "S&P 500"}
  - {ticker: "XFN.TO", exchange: "XTSE", asset_type: "benchmark", name: "Canadian Financials"}
primary_calendar: "XNYS"            # used for rebalance-day logic [ASSUMED]

# data.yml
history_start_date: "2015-01-01"
min_history_days: 756               # ~3 trading years [ASSUMED]
fetch_overlap_days: 5               # re-fetch window to catch late corrections

# forecasting.yml
horizon_trading_days: 21            # ~1 month, matches rebalance cadence [ASSUMED]
target: "log_adj_close"
prophet: {yearly_seasonality: true, weekly_seasonality: false, daily_seasonality: false,
          changepoint_prior_scale: 0.05, interval_width: 0.8}
baselines: ["naive", "drift"]
rot: {mase_threshold: 1.0, consecutive_periods: 2, min_interval_coverage: 0.6}

# allocation.yml
risk_levels:
  conservative: {risk_aversion: 10.0, max_asset_weight: 0.20, sector_caps: {Technology: 0.25, ...}}
  balanced:     {risk_aversion: 5.0,  max_asset_weight: 0.25, sector_caps: {...}}
  aggressive:   {risk_aversion: 2.0,  max_asset_weight: 0.35, sector_caps: {...}}
covariance_lookback_days: 252

# capital.yml
initial_capital: 100000
inception_date: "2023-01-31"        # first simulated rebalance [ASSUMED]
rebalance_rule: "last_trading_day_of_month"

# sentiment.yml
news_sources: ["yfinance", "duckduckgo"]
max_articles_per_ticker: 20
lookback_hours: 48
model: {provider: "databricks", endpoint: "<foundation-model-endpoint>", temperature: 0.0}  # O10
prompt_version: "v1"
min_relevance: 0.3                  # articles below this don't count toward features
rolling_windows: [3, 7]
min_sentiment_sessions: 60          # history needed before the challenger trains
future_regressor_policy: "decay_to_neutral"
decay_half_life_sessions: 3
min_eval_periods: 3                 # rebalances the challenger must win before it's used
```

**Validation:** `config.py` loads all files into pydantic models at task start. It checks that every ticker has a sector and exchange, that sector caps exist for every sector present, that `risk_level` is one of the three values, and that weights are in (0, 1]. An invalid config fails the task before any data is touched. This answers original question Q14 for the backend as well as the UI.

**Job parameters (runtime):** `as_of_date` (default `{{job.start_time.iso_date}}`), `mode` (`incremental` | `full_refresh`), `config_dir`, catalog and schema names.

## 8. Data model

All tables are Delta in Unity Catalog under `<catalog>.<schema>.<table>`. Names are snake_case with no layer prefix (the schema is the layer). Primary keys are logical and enforced by MERGE plus a uniqueness DQ check.

### 8.1 Bronze — raw, append-only

**`bronze.prices_daily`** holds stocks and benchmarks in one table.

| Column | Type | Notes |
|---|---|---|
| ticker | string | |
| trade_date | date | |
| open, high, low, close, adj_close | double | As returned by source |
| volume | bigint | |
| asset_type | string | `stock` / `benchmark` (from base.yml) |
| exchange | string | `XNYS` / `XTSE` |
| source | string | `yfinance` |
| ingestion_run_id | string | `{{job.run_id}}` |
| ingested_at | timestamp | |
| request_start, request_end | date | Fetch window |

Bronze is append-only. Re-ingesting is safe because Silver deduplicates by taking the latest `ingested_at` per `(ticker, trade_date)`. This passes the bronze checklist: it's raw, safely re-ingestable, a single concept, and useful without ML.

**`bronze.news_articles`** holds raw news as returned by the tools. It is append-only.

| Column | Type | Notes |
|---|---|---|
| article_id | string | Hash of normalized URL |
| ticker | string | Ticker the article was collected for |
| published_at | timestamp | UTC |
| title, publisher, url | string | |
| summary | string | Source-provided snippet only (no full-text scraping) |
| source_tool | string | `yfinance_news` / `duckduckgo_news` |
| ingestion_run_id, ingested_at | string, timestamp | |

### 8.2 Silver — validated, conformed, incremental

**`silver.prices_daily_valid`** has key `(ticker, trade_date)` and is updated incrementally via MERGE. Columns are the Bronze price columns plus `sector`, `source_ingested_at`, and `updated_at`.

**Row validity rules** (from your answers, with one fix and some additions). A row is rejected if any of these hold:

| Rule | Severity |
|---|---|
| `open <= 0` or `close <= 0` | reject |
| `high < low` | reject |
| `high < max(open, close)` or `low > min(open, close)` | reject |
| `adj_close IS NULL` (the old doc said "not null"; that was inverted) | reject |
| `volume <= 0` | reject [ASSUMED; could be downgraded to warn for thin ETFs] |
| `trade_date` is not a trading session on the ticker's exchange calendar | reject |

**`silver.prices_daily_rejected`** stores rejected rows with `rejection_reasons array<string>` and `run_id`, so nothing disappears silently.

**`silver.data_quality_metrics`** has columns `run_id, as_of_date, ticker, check_name, status (pass|warn|fail), observed_value, threshold, checked_at`. These job-level checks **fail the task** (blocking downstream):

- a ticker has fewer than `min_history_days` valid rows,
- duplicate `(ticker, trade_date)` rows in Silver,
- a missing expected session (a trading day per calendar with no row) older than the overlap window,
- reject rate above 5% in a run [ASSUMED].

**`silver.returns_daily`** has key `(ticker, trade_date)`. Columns: `adj_close`, `simple_return`, `log_return`, `vol_21d`, `vol_63d` (annualized rolling std of log returns). It is computed per ticker on its own trading days.

**Wide returns matrix:** this is not persisted. The optimizer pivots `returns_daily` in memory and inner-joins on dates where all universe tickers traded (C6). This replaces the old `silver.feature_returns_wide` table and avoids a Delta table whose columns change whenever the universe does.

#### 8.2.1 Sentiment tables

**`silver.news_sentiment`** has key `(article_id, ticker, prompt_version)`. It stores one scored row per article, ticker, and prompt version. Columns:

- `published_at`
- `effective_session_date`: the first session on the ticker's exchange whose 16:00 ET close is after `published_at` (C8)
- `sentiment_score` (−1 to 1), `sentiment_label`, `relevance` (0–1), `confidence`, `rationale` (25 words or fewer)
- `model_name`, `prompt_version`, `scored_at`, `run_id`

**`silver.sentiment_daily`** has key `(ticker, trade_date)`. Columns: `article_count`, `sentiment_mean` (relevance-weighted, only articles with `relevance ≥ min_relevance`), `sentiment_3d`, `sentiment_7d` (rolling over sessions), and `has_news`. Sessions with no news get `article_count = 0` and neutral `0.0`. That's a real feature value ("no news"), not a price fill, so it doesn't conflict with C5.

### 8.3 Gold — models, decisions, ledgers

| Table | Key | Purpose |
|---|---|---|
| `gold.forecasts` | (model_type, ticker, as_of_date, target_date) | Point forecasts and intervals for `naive`, `drift`, `prophet`, `prophet_sentiment`. Also `horizon_step`, `yhat`, `yhat_lower`, `yhat_upper`, `mlflow_run_id`, `model_version` |
| `gold.forecast_metrics` | (model_type, ticker, as_of_date) | Realized accuracy of past forecasts whose targets are now ≤ as_of_date: `mape`, `smape`, `mase`, `interval_coverage`, `beats_naive`, `rot_flag` |
| `gold.target_allocations` | (portfolio_id, as_of_date, ticker) | `risk_level`, `sector`, `expected_return`, `target_weight`, `binding_constraint`, `optimizer_status`, `fallback_used` |
| `gold.allocation_decision_log` | (portfolio_id, as_of_date) | Audit record: config hash, git SHA, model versions used, rot flags, optimizer status, summary |
| `gold.portfolio_ledger` | (portfolio_id, event_date, ticker) | Trade events: `portfolio_type` (strategy/benchmark), `risk_level`, `action` (initial/buy/sell/hold), `shares_before`, `shares_delta`, `shares_after`, `price`, `trade_value`, `avg_cost_after`, `realized_pnl`, `cash_after`, `run_id` |
| `gold.portfolio_valuation_daily` | (portfolio_id, valuation_date) | `holdings_value`, `cash`, `total_value`, `daily_return`, `cumulative_return`, `unrealized_pnl`, `realized_pnl_to_date` |
| `gold.performance_comparison` | (portfolio_id, benchmark_id, as_of_date, period) | `period` ∈ MTD/YTD/since_inception; `portfolio_return`, `benchmark_return`, `excess_return`; later `sharpe`, `max_drawdown` |

**Unified ledger:** benchmarks are modelled as portfolios (`portfolio_type = 'benchmark'`) in the same ledger and valuation tables, rather than a separate `benchmark_ledger`. One code path computes valuation for both, which makes comparisons fair by construction. Portfolio IDs are `strategy_conservative`, `strategy_balanced`, `strategy_aggressive`, `benchmark_spy`, and `benchmark_xfn`.

### 8.4 Serving — stable contract for the app

These are views only, re-created idempotently by the `publish_serving` task:

- `serving.v_portfolio_performance` — daily value series for all portfolios
- `serving.v_current_allocations` — latest target vs actual weights per strategy
- `serving.v_forecast_quality` — latest forecast metrics per ticker and model
- `serving.v_performance_summary` — headline comparison per period
- `serving.v_news_sentiment` — recent scored headlines and daily sentiment per ticker

### 8.5 Mapping from the old documents

| Old name(s) | New name |
|---|---|
| `bronze.prices_daily`, `bronze_prices`, `raw_prices`, `bronze.market_daily_prices`, `bronze_volume`, `benchmarks_daily` | `bronze.prices_daily` |
| `bronze_metadata` | Columns on `bronze.prices_daily` + `base.yml` |
| `silver.valid_prices_daily`, `silver_prices_daily`, `silver.asset_time_series` | `silver.prices_daily_valid` |
| `silver.feature_returns`, `silver_returns`, `silver_volatlity_features` | `silver.returns_daily` |
| `silver.feature_returns_wide` | In-memory matrix (not persisted) |
| `silver.gold_features_for_forcasting` | Removed (forecasting reads `silver.prices_daily_valid`) |
| `gold.forecast_prices_daily`, `gold_forecats` | `gold.forecasts` |
| `gold_risk_scores`, "Risk Scoring & Constraints" step | Folded into the optimizer (`binding_constraint`, decision log) |
| `gold.target_allocations`, `gold_target_weights` | `gold.target_allocations` |
| `gold.portfolio_ledger`, `silver.portfolio_holdings(_snapshot)` | `gold.portfolio_ledger` + `gold.portfolio_valuation_daily` |
| `gold.benchmark_ledger`, `silver.benchmark_ledger`, `bench_mark_initial_purchase` | Benchmark rows in the unified ledger tables |
| `gold.performance_comparision` | `gold.performance_comparison` |
| Corporate actions step | Deferred: `adj_close` covers splits and dividends (see risk R3) |

## 9. Orchestration — Databricks jobs

Three jobs, all defined in `resources/*.job.yml`. Every task is a `python_wheel_task` calling an entry point in `stockopt.entrypoints`. Job parameters are passed to each task as `--name=value` arguments.

```mermaid
flowchart TD
  subgraph J1["Job: daily_market_data — Mon–Fri 18:00 America/Toronto"]
    a[ingest_prices] --> b[validate_prices] --> c[build_features] --> d[check_rebalance_day]
    n1[ingest_news] --> n2[score_sentiment] --> n3[build_sentiment_features] --> d
    d --> e{is_rebalance_day?}
    e -- true --> f[[run_job: portfolio_rebalance]]
    c --> g[mark_to_market]
    f -.-> g
    g --> h[compute_performance] --> i[publish_serving]
  end
  subgraph J2["Job: portfolio_rebalance — triggered or manual"]
    k[forecast_baselines] --> m[evaluate_forecasts]
    l[forecast_prophet] --> m
    l2[forecast_prophet_sentiment] --> m
    m --> n[["for_each risk_level: allocate_and_rebalance"]] --> o[ensure_benchmarks_initialized]
  end
  subgraph J3["Job: portfolio_backfill — manual"]
    p[list_rebalance_dates] --> q[["for_each date (concurrency 1): run_job portfolio_rebalance"]] --> r[mark_to_market range] --> s[compute_performance] --> t[publish_serving]
  end
```

### 9.1 `daily_market_data`

| Task | Reads | Writes | Notes |
|---|---|---|---|
| `ingest_prices` | base.yml, data.yml, Yahoo | `bronze.prices_daily` | `incremental`: fetch `[last_loaded - overlap, as_of_date]`; `full_refresh`: from `history_start_date` |
| `validate_prices` | bronze | `silver.prices_daily_valid`, `silver.prices_daily_rejected`, `silver.data_quality_metrics` | Fails the job on any `fail` check (replaces old "terminate DAG" rule) |
| `build_features` | silver.prices_daily_valid | `silver.returns_daily` | MERGE on key |
| `ingest_news` | base.yml, sentiment.yml, news tools | `bronze.news_articles` | Parallel to the price branch; calls Agno toolkit functions directly (§10.1) |
| `score_sentiment` | bronze.news_articles | `silver.news_sentiment` | Agno agent with structured output; scores only articles not yet scored for the current prompt version |
| `build_sentiment_features` | silver.news_sentiment | `silver.sentiment_daily` | Session mapping (C8) and rolling windows |
| `check_rebalance_day` | calendars, capital.yml, silver freshness | task value `is_rebalance_day` | `run_if: ALL_DONE`; fails if price features aren't fresh for `as_of_date`, but tolerates a failed sentiment branch (§9.1.1). Sets `dbutils.jobs.taskValues` |
| `is_rebalance_day` | task value | — | `condition_task` |
| `run_portfolio_rebalance` | — | — | `run_job_task` passing `as_of_date` |
| `mark_to_market` | ledger, silver prices | `gold.portfolio_valuation_daily` | `run_if: NONE_FAILED` so it runs whether or not a rebalance happened |
| `compute_performance` | valuation | `gold.performance_comparison` | |
| `publish_serving` | — | `serving.*` views | Idempotent `CREATE OR REPLACE VIEW` |

Schedule: Quartz cron `0 0 18 ? * MON-FRI`, timezone `America/Toronto` (after both exchanges close). Holidays are handled in code: on a non-session day, `ingest_prices` returns early, and validation treats "no new rows" as pass. Retries are 2 per task with backoff. On failure, an email notification goes to you.

#### 9.1.1 The sentiment branch is non-blocking

Prices are required; sentiment is optional. `check_rebalance_day` uses `run_if: ALL_DONE` so it runs whether or not the news branch succeeded. It then checks freshness itself: it fails if `silver.returns_daily` has no rows for `as_of_date`, which keeps the price gate strict. A news-branch failure still marks the run failed, so you're notified, but pricing, rebalancing, and valuation continue. The `prophet_sentiment` challenger uses whatever sentiment exists up to `as_of_date` and records its coverage.

### 9.2 `portfolio_rebalance`

Job parameters: `as_of_date` (required), `risk_levels` (default `["conservative","balanced","aggressive"]`).

Running all three risk levels in parallel via `for_each_task` answers your open question Q12 and changes Q13. Instead of the user choosing one risk level that drives the pipeline, all three strategies are simulated side by side, and the Streamlit dropdown chooses which to *view*. This avoids re-running history whenever the user changes their mind, and the comparison is more instructive.

| Task | Notes |
|---|---|
| `forecast_baselines` | naive + drift per stock → `gold.forecasts` |
| `forecast_prophet` | One Prophet model per stock, logged to MLflow, registered in UC → `gold.forecasts` |
| `forecast_prophet_sentiment` | Challenger: Prophet with sentiment regressors (§10.1). Skipped per ticker until `min_sentiment_sessions` of history exist |
| `evaluate_forecasts` | Scores past forecasts with targets ≤ as_of_date → `gold.forecast_metrics`, sets `rot_flag` |
| `allocate_and_rebalance` (for each risk_level) | Optimizer → `gold.target_allocations`, `gold.allocation_decision_log`; trades → `gold.portfolio_ledger` |
| `ensure_benchmarks_initialized` | On the first run at or after `inception_date`, buy-and-hold purchase for each benchmark |

### 9.3 `portfolio_backfill`

Simulates history. Parameters are `start_date` and `end_date`. `list_rebalance_dates` emits the rebalance dates as a task value list. A `for_each_task` with **concurrency 1** (the ledger is sequential) runs `portfolio_rebalance` per date, then valuation and performance are computed over the range. This is how the "pull history, then go forward in time" plan from the overview is executed.

Run the backfill only in `dev` while developing. In `prod`, run it once after the first deployment, then let the daily job carry the simulation forward.

### 9.4 Airflow → Databricks mapping (for your learning notes)

| Airflow concept | Databricks equivalent used here |
|---|---|
| DAG | Job (in a bundle resource file) |
| Task / operator | Task (`python_wheel_task`, `condition_task`, `run_job_task`, `for_each_task`) |
| `>>` dependencies | `depends_on` |
| `trigger_rule` | `run_if` |
| XCom | Task values |
| DAG params / conf | Job parameters + dynamic value references (`{{job.run_id}}`, `{{job.start_time.iso_date}}`) |
| Schedule interval | `schedule.quartz_cron_expression` |
| Retry a failed task | Task `max_retries` + **repair run** (re-run only failed tasks) |
| TriggerDagRunOperator | `run_job_task` |
| Dynamic task mapping | `for_each_task` |
| Connections / Variables | Bundle variables + secrets |

## 10. Forecasting design

This answers the four open questions in the old `02_forecasting_design.md`.

**Why Prophet?** It handles trend changepoints and yearly seasonality and tolerates irregular dates (non-trading days need no imputation). Its components are interpretable, it fits 8 series in seconds, and it has a native MLflow flavor. It was chosen as a **learning vehicle with a known lifecycle**, not because it's expected to beat the market.

**Why baselines exist.** Daily stock prices are close to a random walk, so the naive forecast (tomorrow = today) is hard to beat. Every model must justify itself against it. Baselines are `naive` (last value) and `drift` (last value + average historical change). MASE relative to naive is the headline metric: MASE < 1 means the model beats naive. Baselines also serve as the fallback when Prophet fails or rots.

**What Prophet is bad at.** It has no autoregressive structure, so it ignores the most recent momentum and shocks. It assumes stable additive components, so regime changes and volatility clustering hurt it. It extrapolates trends linearly. Its intervals are often miscalibrated for financial data. It also assumes continuous calendars unless you supply trading-day future dates.

**Early failure signals (forecast rot).** `rot_flag = true` for a ticker when either of these holds:
- rolling MASE vs naive > `rot.mase_threshold` for `rot.consecutive_periods` evaluation periods, or
- 80% interval coverage < `rot.min_interval_coverage`.

Watch-only signals (logged, not acted on): 21-day volatility above 2× its one-year median (regime shift) and a changepoint detected in the final 10% of the series.

**Modeling specifics:**
- Target is `log(adj_close)` per stock, trained on all valid history up to `as_of_date`.
- Future dates are generated from the exchange calendar (next 21 sessions), **not** `make_future_dataframe(freq="D")`.
- Expected return for the optimizer = `exp(yhat[h] − log(last_adj_close)) − 1`.
- Backtesting uses rolling origins at each past rebalance date (that is exactly what `evaluate_forecasts` accumulates over the backfill).

**MLflow:**
- Experiment: `/Users/<you>/stock-forecast/<target>`.
- One run per ticker per `as_of_date`, logging params, training window, and in-sample metrics, plus the model via the `mlflow.prophet` flavor with a signature.
- Registered model: `<catalog>.gold.prophet_<ticker>`. The latest successful version gets alias `champion`.
- `gold.forecasts.model_version` links each forecast to the version that produced it.

### 10.1 Sentiment features with an Agno agent or ai_query fallback

The design has three stages. Each stage is a separate task so it can fail, retry, and be tested on its own.

**1. Collection (`ingest_news`).** For each ticker, code calls Agno's Yahoo Finance news function and a news search toolkit (DuckDuckGo) **directly**, rather than letting an agent decide which tools to call. This keeps collection deterministic and testable while you learn the toolkit layer. A fully agentic "news research" mode, where the agent picks queries and sources, is a stretch story. It requires a grounding check: only URLs that actually appeared in a tool result are kept, so the agent can't invent articles.

**2. Scoring (`score_sentiment`).** An Agno `Agent` scores batches of articles. If E1-S6 finds the Agno agent can't reliably call the configured Databricks model (R9), scoring falls back to Databricks `ai_query` with a structured JSON response instead — called via the SQL Statement Execution API rather than Spark SQL, so `agents/sentiment.py` stays free of a `pyspark` import and the pure-core rule (design principle 3) still holds [ASSUMED — confirm the calling mechanism once E1-S6 resolves R9]. Either way, the structured output schema is a pydantic `ArticleSentiment` model with these fields: score (−1 to 1), label, relevance to the ticker (0–1), confidence, and a rationale of 25 words or fewer.

- Temperature is 0.
- The prompt lives in `agents/prompts/sentiment_<version>.md`; `prompt_version` and `model_name` are stored on every row.
- Each article is scored once per prompt version. A new prompt version re-scores articles and is compared against the old one before it's adopted.

**3. Aggregation (`build_sentiment_features`).** Builds `silver.sentiment_daily` (§8.2.1) usingAirflow the point-in-time session mapping (C8).

**How sentiment enters forecasting:**
- `prophet_sentiment` adds `sentiment_3d` and `article_count` as Prophet extra regressors.
- Prophet needs regressor values for every future date in the horizon, and future sentiment is unknown. The configured policy decays the last observed value toward neutral (`decay_half_life_sessions`). As a result, sentiment can mainly influence the early part of the horizon.
- It's a **challenger**, not a replacement. Its forecasts land in `gold.forecasts` and are scored in `gold.forecast_metrics` like every other model. It becomes the optimizer's input only after beating plain `prophet` on MASE for `min_eval_periods` consecutive rebalances. This ablation answers the real learning question: does sentiment help?
- **No history:** news sources return only recent articles, so sentiment can't be backfilled. The challenger starts once `min_sentiment_sessions` have accumulated. That's why news ingestion is scheduled for Q2 even though the challenger model is built in Q3. Backfilled periods before that simply have no sentiment.

**Evaluating the agent:**
- **Labeled set:** about 100 headlines you label yourself, stored in `tests/fixtures/sentiment_eval.jsonl`. Label accuracy and score correlation are logged to MLflow per prompt and model version.
- **Consistency:** a sample of articles is re-scored, and a drop in agreement is flagged.
- **Tracing:** agent runs are traced in MLflow with tokens and latency for cost tracking. Use Agno autolog if MLflow supports it (verify in E1-S6); otherwise add manual spans.

## 11. Portfolio optimization

**Method [ASSUMED]:** long-only mean–variance, solved per risk level:

maximize `wᵀμ − λ · wᵀΣw` subject to `Σw = 1`, `0 ≤ wᵢ ≤ max_asset_weight`, and `Σ_{i∈sector} wᵢ ≤ sector_caps[sector]` for every sector.

- μ: expected return per stock from the selected forecast model, or from the drift baseline when that ticker's `rot_flag` is set. The selected model is `prophet` by default, or `prophet_sentiment` once it has beaten `prophet` per §10.1.
- Σ: sample covariance of daily log returns over `covariance_lookback_days` on common trading dates (C6), scaled to the 21-day horizon.
- λ: `risk_aversion` from `allocation.yml` for the risk level.
- Solver: `scipy.optimize.minimize` (SLSQP).

**Fallbacks:** if the solver is infeasible or fails, use the equal-weight portfolio projected onto the constraints. If that also fails, keep the previous weights. The fallback used is recorded in `fallback_used` and the decision log.

**Weights → trades (C1, C2):** total value = holdings at today's `adj_close` + cash. Target shares = `floor(target_weight × total_value / price)`. Execute sells first, then buys. The remainder stays as cash.

**Benchmarks [ASSUMED]:** each ETF is a separate buy-and-hold portfolio starting with `initial_capital` on `inception_date` (whole shares, residual cash), never rebalanced.

## 12. Evaluation

- **Forecast quality:** MAPE, sMAPE, MASE vs naive, and interval coverage per ticker and model (`gold.forecast_metrics`).
- **Strategy performance:** MTD, YTD, and since-inception returns per portfolio, and excess return vs each benchmark (`gold.performance_comparison`).
- **Later (Q4):** Sharpe ratio, max drawdown, turnover.

The old doc said max drawdown is "currently not allowed"; that's recorded as open decision D9.

## 13. Serving — Databricks App

The Streamlit app lives in `app/` and is deployed as a bundle `apps` resource. It reads only `serving.*` views via a SQL warehouse using `databricks-sql-connector`, with the warehouse granted to the app as a resource. Pages:

1. **Performance** — value curves for the strategies vs the benchmarks.
2. **Allocations** — current target vs actual weights and sector exposure per risk level.
3. **Forecast quality** — metrics and rot flags per ticker.
4. **Data health** — latest DQ results, including sentiment coverage.
5. **News & sentiment** — recent scored headlines with source links, and the daily sentiment series per ticker.

The risk-level dropdown filters views and never triggers jobs.

## 14. CI/CD (GitHub Actions)

| Workflow | Trigger | Steps |
|---|---|---|
| `ci.yml` | Pull request to `main` | Checkout → set up uv → `uv sync` → `ruff check` + `ruff format --check` → `pytest tests/unit` → set up Databricks CLI → `databricks bundle validate -t prod` |
| `deploy.yml` | Push to `main` | Repeat lint and tests → `databricks bundle deploy -t prod` (GitHub Environment `prod` with you as required reviewer) |

- **Secrets:** `DATABRICKS_HOST` and `DATABRICKS_TOKEN` to start. Later, `DATABRICKS_CLIENT_ID` and `DATABRICKS_CLIENT_SECRET` for a service principal.
- **Branch protection on `main`:** CI must pass; no direct pushes.
- **Rule:** nobody deploys `prod` from a laptop. Local deploys go to `dev` only.

### 14.1 Branching and work tracking

The branching model is **trunk-based (GitHub Flow)**. `main` is the only long-lived branch and always reflects prod. Each Jira story gets a short-lived branch off `main`, named `<JIRA-KEY>-<story-id>-<slug>` (e.g. `SFP-23-e4-s2-table-helpers`). The branch is tested by deploying it to the `dev` bundle target, then merged back to `main` by PR.

There is no `dev` Git branch: "dev" is a deployment target. Jira is the system of record for planning (epics, stories, releases per quarter), and the GitHub for Jira integration links work via the key in branch names, commits, and PR titles. The full workflow is in `build-plan.md` under "How to use this plan." If a `staging` target is added later, it is promoted through CI stages, not an extra long-lived branch.
- **Later (stretch):** a `staging` target and catalog where CI deploys and runs the daily job against a fixture date range as an end-to-end smoke test.

## 15. Testing strategy

| Level | What | Where it runs |
|---|---|---|
| Unit | Pure functions: validation rules, returns, baselines, optimizer, share conversion, ledger math, calendar helpers, config validation | CI + local; no Spark, no network |
| Contract | Output DataFrame schemas match table definitions in `tables.py` | CI |
| Agent (unit) | Sentiment agent with a mocked model returning fixed structured output; schema validation; session mapping; grounding check | CI |
| Agent (eval) | Labeled headline set scored by the real model; agreement logged to MLflow | Local or manual, on every prompt or model change |
| Integration | Read/write helpers, MERGE idempotency, Prophet + MLflow logging | Local via Databricks Connect (serverless) against `stock_dev`; marked `@pytest.mark.integration` |
| End-to-end | Deploy to `dev`, run `daily_market_data` and `portfolio_backfill` on a short window, assert row counts and no DQ failures | Local `databricks bundle run`; later `staging` in CI |

`databricks-connect` and `pyspark` must not be installed in the same environment. Unit tests must not import Spark.

## 16. Observability and operations

- Job failure email notifications on all jobs.
- Agent runs are traced in MLflow (prompt version, model, tokens, latency). Daily sentiment coverage (articles scored ÷ collected) is written to `silver.data_quality_metrics` as a `warn`-level check, never `fail`.
- Results are visible in `silver.data_quality_metrics`, `gold.forecast_metrics` (rot flags), and `gold.allocation_decision_log` (fallbacks), and surfaced on the app's Data health page.
- **Runbook:** for a failed daily run, inspect the failed task, fix, then use **repair run**. For bad data, re-run with `mode=full_refresh`; MERGE keys keep it idempotent.

## 17. Decisions

### 17.1 Decided in this plan

| ID | Decision |
|---|---|
| D1 | Airflow removed. All orchestration is Lakeflow Jobs in bundles. |
| D2 | Environments separated by catalog in one Free Edition workspace |
| D3 | One Bronze price table for stocks and benchmarks |
| D4 | Wide returns matrix computed in memory, not persisted |
| D5 | Unified ledger and valuation tables for strategies and benchmarks |
| D6 | All risk levels simulated in parallel; app selects which to view |
| D7 | Business logic in pure Python, Spark only for I/O |
| D8 | Python wheel tasks, not notebooks, for jobs |
| D9 | Agno for news collection (toolkits) and sentiment scoring (agent with structured output); prices stay on the deterministic yfinance adapter |
| D10 | Agents produce data, not decisions; sentiment enters forecasting only as a challenger that must beat plain Prophet |

Write a short ADR in `docs/decisions/` for each.

### 17.2 Open — confirm or change (defaults are in place)

| ID | Question | Default | outcome |
|---|---|---| ------ |
| O1 | The 8 stock tickers and their sectors | Pull from your `base.yml` | confirmed default |
| O2 | Rebalance day | Last NYSE trading day of the month | confirmed default | 
| O3 | Forecast horizon | 21 trading days | confirmed default |
| O4 | Optimizer | Mean–variance with λ per risk level | confirmed default |
| O5 | Benchmarks | Two separate buy-and-hold portfolios | confirmed default |
| O6 | `volume <= 0` | Reject (vs warn) | confirmed default |
| O7 | Initial capital and inception date | 100,000; 2023-01-31 |  change to 100,000; 2025-01-02 |
| O8 | Minimum history | 756 trading days | confirmed default |
| O9 | Max drawdown | "Not allowed" — is this a constraint or just a metric? | confirmed default |
| O10 | LLM for the sentiment agent | A Databricks Foundation Model endpoint if Free Edition provides one; otherwise an external provider via secret scope | confirmed default |
| O11 | News sources | Yahoo Finance news + DuckDuckGo news | confirmed default |

## 18. Risks

| ID | Risk | Mitigation |
|---|---|---|
| R1 | Free Edition serverless can't reach Yahoo | Resolved: reached Yahoo and pulled ticker info using the yfinance package |
| R2 | Prophet doesn't install on serverless | Resolved: installed and ran Prophet within the Databricks environment |
| R3 | Yahoo restates `adj_close` history after dividends, so incremental loads mix adjustment bases, and backfills carry slight look-ahead | Monthly `full_refresh` before rebalance [ASSUMED]; document the residual look-ahead as a known limitation |
| R4 | Free Edition quotas (compute, concurrency, apps) | Small universe, concurrency ≤3, short dev windows |
| R5 | yfinance is an unofficial API and may break or rate-limit | Thin adapter (`ingestion/yahoo.py`) so the source can be swapped; retries |
| R6 | Scope creep over a year | Quarterly milestones in the build plan; stretch items held separately |
| R7 | No historical news, so sentiment can't be backfilled | Start news ingestion in Q2; the challenger waits for `min_sentiment_sessions` |
| R8 | LLM unavailable, rate-limited, or costly on Free Edition | Spike E1-S6; small batches, score only new articles, non-blocking branch |
| R9 | Agno `Agent` doesn't reliably call Databricks models | Spike E1-S6; if it doesn't work, fall back to Databricks `ai_query` for scoring (toolkits for collection are unaffected — they already work without an agent) Toolkit calls do not work with an agent using the supplied databricks llms as they add additional key fields to the json defination of the tools that those models do not allow but the agent does work with databricks llm api and custom user tools. having the dataframe as per python with custom tool function to get news can use agno agent to perform sentinement analysis and produce data with correct pydantic output |
| R10 | LLM scores vary across runs, models, or prompts | Temperature 0, structured output, versioned prompts, labeled eval set, re-score only on a version change |
| R11 | Look-ahead through news timestamps (or timezone bugs) | Session mapping in one tested function (C8); all times stored in UTC |
| R12 | News source terms of use | Store headlines, snippets, and links only, for personal non-commercial use; no full-text scraping |
