# Stock Forecasting & Portfolio Optimization Platform

A year-long learning project to build an end-to-end ML engineering system on **Databricks Free Edition**.

Daily prices for 8 stocks and 2 benchmark ETFs (SPY, XFN.TO) flow through bronze → silver → gold Delta tables in Unity Catalog. [Agno](https://github.com/agno-agi/agno) toolkits collect daily company news, and an Agno agent scores it into point-in-time sentiment features. Prophet, a Prophet + sentiment challenger, and simple baselines feed a mean–variance optimizer that runs for three risk levels (`conservative`, `balanced`, `aggressive`). A whole-share paper-trading ledger is compared against buy-and-hold benchmarks, and results are served in a Streamlit Databricks App.

Everything is written in a local IDE and deployed only through **Databricks Declarative Automation Bundles (DABs)** and **GitHub Actions** — there is no Airflow or other external scheduler; orchestration is Databricks Lakeflow Jobs.

The goal is learning (ML engineering, Databricks, agentic AI), not alpha generation.

## Project status

This project is in **Q1 — Foundations** (see `docs/build-plan.md`). Nothing is deployed yet:

- Design is consolidated in [`docs/design-plan.md`](docs/design-plan.md); older numbered docs under `docs/` are pre-consolidation drafts awaiting archival (build-plan epic **E0**).
- `configs/` holds early draft YAML that predates the current config contract (design-plan §7) and still references Airflow-era concepts (e.g. `execution_date`); it will be reconciled under epic **E3**.
- No `src/`, bundle (`databricks.yml`/`resources/`), or CI/CD exists yet — that scaffolding is epics **E1** and **E2**.

Track real-time progress in Jira; `docs/build-plan.md` is the backlog (epics, stories, acceptance criteria) and is not duplicated here.

## Documentation map

| Doc | Purpose |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Hard rules, repo conventions, coding standards, and common commands for anyone (human or AI) working in this repo |
| [`docs/design-plan.md`](docs/design-plan.md) | Architecture, table schemas, job graphs, config contract, and decisions — **the source of truth** |
| [`docs/build-plan.md`](docs/build-plan.md) | Epics, user stories, tasks, and acceptance criteria; one story = one branch = one PR |
| [`CHANGELOG.md`](CHANGELOG.md) | One entry per merged story/PR, in the order it shipped to `prod` |
| [`docs/decisions/`](docs/decisions/) | ADRs for individual decisions not fully covered by the design plan |
| [`docs/archive/`](docs/archive/) | Superseded docs (old Airflow-based design) — not a reference for current behavior |

## Stack

- Python, managed with [uv](https://docs.astral.sh/uv/) for CI/CD and conda envs locally
- Databricks Free Edition: serverless Lakeflow Jobs, Unity Catalog, MLflow, Databricks Apps
- pandas, numpy, scipy, prophet, yfinance, pandas_market_calendars, pydantic, mlflow, agno
- Testing: pytest (unit) + Databricks Connect (integration)
- Lint/format: ruff
- CI/CD: GitHub Actions with the Databricks CLI

See `CLAUDE.md` for the full stack, repository map, and the day-to-day commands once the scaffold lands.

## License

[MIT](LICENSE)
