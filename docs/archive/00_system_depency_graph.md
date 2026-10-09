# Superseded by docs/design-plan.md

##  High level system flow

The main idea here is that each box is restartable, auditable job that has a clear contract with some yaml config files.

```yaml
Airflow DAG
   |
   v
Databricks Job (parameterized)
   |
   v
Bronze → Silver → Gold → Simulation → Benchmarks → Serving
```

# Full Job Dependency Graph

This is our stock forecast end to end graph.
```yaml
[START]
   |
   v
────────────────────────────────────
1. Load Runtime Config
────────────────────────────────────
   |
   v
────────────────────────────────────
2. Bronze – Market Data Ingestion
────────────────────────────────────
   |
   v
────────────────────────────────────
3. Bronze – Corporate Actions (optional)
────────────────────────────────────
   |
   v
────────────────────────────────────
4. Silver – Clean & Align Time Series
────────────────────────────────────
   |
   v
────────────────────────────────────
5. Silver – Feature Engineering
────────────────────────────────────
   |
   v
────────────────────────────────────
6. Gold – Forecasting (Prophet)
────────────────────────────────────
   |
   v
────────────────────────────────────
7. Gold – Risk Scoring & Constraints
────────────────────────────────────
   |
   v
────────────────────────────────────
8. Gold – Portfolio Optimization
────────────────────────────────────
   |
   v
────────────────────────────────────
9. Capital Ledger Update
────────────────────────────────────
   |
   v
────────────────────────────────────
10. Benchmark Ledger Update
────────────────────────────────────
   |
   v
────────────────────────────────────
11. Evaluation & Metrics
────────────────────────────────────
   |
   v
────────────────────────────────────
12. Serving Tables (Streamlit)
────────────────────────────────────
   |
   v
[END]

```
# Dependency maping bronze / Silver / Gold

## Bronze Layer

```yaml
(1) Load Runtime Config
        |
        v
(2) Ingest Market Data
        |
        v
(3) Corporate Actions / Ticker Mapping

```

The output will have:
 - bronze_prices
 - bronze_volume
 - bronze_metadata

(Study data pipelines and ingestion patters (batch, streaming, etc))

## Silver Layer
```yml
(2) Bronze Data
        |
        v
(4) Time Alignment & Cleaning
        |
        v
(5) Feature Engineering

```
outputs:
 - silver_prices_daily
 - silver_returns
 - silver_volatlity_features

 Learning time ins:
  - Hands-On Ml: time series preprocessing
  - AI Engineering: feature contracts

## Gold Layer

```yml
(5) Silver Features
        |
        v
(6) Forecasting (Prophet)
        |
        v
(7) Risk Scoring & Constraints
        |
        v
(8) Portfolio Optimization

```

Outputs:
 - gold_forecats
 - gold_risk_scores
 - gold_target_weights

Learning tie-n:
 - Hands-On ML: forecasting evaluation
 - AI Engineering: model orchestration

# Capital & Benchmark sub-DAG

1. Capital Ledger

```mathematica
(8) Target Weights
        |
        v
(9) Capital Ledger Update

```

Track:
 - shares
 - market value
 - cash
 - realized/unrealized PnL

2. Benchmark Ledger

```yml
(1) Runtime Config
        |
        v
(10) Benchmark Ledger Update

```
Benchmarks:
 - SPY(S&P 500)
 - XFN.TO (Canadian Banks)

# Evaluation and Serving

```yml
(9) Capital Ledger
(10) Benchmark Ledger
        |
        v
(11) Evaluation & Metrics
        |
        v
(12) Serving Tables

```
Evaluation examples:
 - Portfolio vs benchmark returns
 - sharpe ratio (maybe later)
 - max drawdown (maybe later currently not allowed)

Serving:
 - Streamlit reads only Gold + Serving Tables
 - No direct notebook logic

# Airflow - Databricks Job mapping

1. Airflow DAG Tasks

```nginx
load_config
   ↓
run_bronze_job
   ↓
run_silver_job
   ↓
run_gold_job
   ↓
run_ledger_job
   ↓
run_evaluation_job

```

Each task:
 - Calls one Databricks Job
 - passes runtime.yml paramaters
 - can be retried idependently



