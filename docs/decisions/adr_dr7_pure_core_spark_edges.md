# ADR-D7: Business logic in pure Python, Spark only for I/O

# Status
Accepted 2026-10-23

# Context
Business logic (data quality rules, returns, forecasting, optimization, ledger math, evaluation) could be written directly against Spark DataFrames, which is the default style on Databricks since Spark is already there. We need to decide whether that logic is allowed to depend on Spark, or whether it must be isolated from it.

# Decisiion
`src/stockopt/**` business logic (`quality/ features/ forecasting/ optimization/ ledger/ evaluation/`) takes and returns pandas or NumPy objects and must never import `pyspark`. Only `tables.py` (read/write helpers) and `entrypoints.py` (wheel task entry points) touch Spark. Every entry point follows the same shape: parse args → `load_config` → read via `tables` (Spark to pandas) → call pure functions (pandas in, pandas out) → write via `tables` (pandas to Spark).

# Consequences
- Business logic becomes trivially unit-testable with no cluster, no Spark session, and no network — matches the testing split already defined in §15 (pure-function unit tests run in CI; only the `tables.py` boundary needs Databricks Connect integration tests).
- Avoids hidden full-collects (`.toPandas()`) buried inside optimizer/forecasting code, which would otherwise be a surprising, hard-to-spot performance cliff.
- Libraries this project depends on (`scipy.optimize`, `prophet`) are pandas/NumPy-native anyway, so this isn't fighting the libraries, it's matching them.
- The explicit cost accepted: this design doesn't scale past what fits in driver memory. Given the small, fixed universe (8 stocks + 2 benchmark ETFs), this is not a real constraint for this project, but it would need revisiting if the universe grew substantially.
