# Superseded by docs/design-plan.md
# Bronze Layer

- raw_prices
- bench_mark_initial_purchase

# Silver Layer

- benchmark_ledger
- portfolio_holdings

# Gold Layer

- portfolio_ledger
- performance_comparision


# Orchestration: Airflow  -> DataBricks

We will need 4 Dags

## DAG 1 - Market Data Ingestion

 - Purpose:
    - Bring raw data into Bronze
 - Ownership:
    -  Airflow: scheduling & retries
    - Databricks: ingestion logic
 - DAG Name:
    - **injest_daily_market_data_dag**
 - Schedule:
    - Daily or manual (not markets closed on weekend thus if do daily need to be 1-5)
 - Steps:
    1. Airflow Task: trigger Databricks Job
    2. Databricks job:
        - Fetches OHLCV(opening, high,low,close,volume) for:
            - 8 stocks
            - 2 ETFS (benchmark)
        - append to bronze price tables
 - Writes:
    - **bronze.market_daily_prices**
## DAG 2  - Feature & Time-Series Prepartion

 - Purpose:
    - Turn the raw prices into modeling-ready data
 - DAG Name:
    - **prepare_time_series_dag**
 - Trigger:
    - after **inject_daily_market_data_dag** runs successfully
 - Steps:
    1. Airflow triggers Databricks job
    2. Databricks job:
        - Build Silver tables:
            - adjusted prices
            - returns
            - volatility
        - no forecasting yet
 - Writes:
    - **silver.asset_time_series**
 - terminate:
  - if this dag fails need to completly stop we can't fix this downstream
  - need to report error and investigate
## DAG 3 - Forecasting & Allocation Decisions
 - Purpose:
    - Create decisions not just predictions of the price
 - DAG Name:
    - **forecast_and_allocate_dag**
 - Schedule:
    - Monthly
    - Manual trigger is allowed (for learning if required)
 - Inputs:
    - silver time series
    - risk_level parameter
 - Steps:
    1. Airflow triggers Databricks Job
    2. Databricks Job:
        - run baseline forecasts
        - run prophet
        - detect forecast rot signals
        - apply allocation logic
        - produce decisions
 - Writes:
    - **gold.allocation_decision_log**
    - **gold.portfolio_ledger**
## DAG 4 - Capital & Benchmark Update
 - Purpose:
    - Update protfolio state and benchmarks after decisions
 - DAG Name:
    - **update_capital_and_benchmarks_dag**
 - Trigger:
    - after **forecast_and_allocate_dag**
 - Steps:
    1. Airflow triggers Databricks Job
    2. Databricks job:
        - Update holdings snapshot
        - recompute benchmark ledger
        - generate performance comparision
 - Writes:
    - **silver.porfolio_holdings_snapshot**
    - **silver.benchmark_ledger**
    - **gold.performance_comparision**
    
