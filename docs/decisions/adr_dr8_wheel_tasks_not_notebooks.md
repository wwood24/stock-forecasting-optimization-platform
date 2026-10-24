# ADR-D8: Python wheel tasks, not notebooks, for jobs

# Status
Accepted 2026-10-23

# Context
Databricks jobs can run tasks as either a `notebook_task` (fast to iterate on directly in the Databricks UI, no build step) or a `python_wheel_task` calling a function in a packaged, version-controlled library. We need to decide which one every job task in `resources/*.job.yml` uses.

# Decisiion
Every job task is a `python_wheel_task` calling a named entry point in `stockopt.entrypoints` (e.g. `ingest_prices`, `allocate_and_rebalance`, `mark_to_market`). Notebooks are for exploration only; jobs never call notebooks, and anything reusable is moved into `src/stockopt/`.

# Consequences
- Business logic lives in version-controlled, importable, unit-testable modules instead of notebook cells, which avoids the hidden execution-order state and poor testability notebooks are known for.
- Same code path runs whether called from a deployed job task, a unit test, or locally via Databricks Connect.
- Costs the fast notebook iteration loop: every change needs a package build and bundle deploy before a task run reflects it, rather than re-running a single cell in the UI.
- This fits the project's explicit goal of practicing idiomatic CI/CD and full-scale packaging (bundles, GitHub Actions, wheel builds) rather than optimizing for fastest local iteration.
