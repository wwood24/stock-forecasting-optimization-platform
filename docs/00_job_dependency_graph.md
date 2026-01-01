# Full Job dependency graph
The authoritative exection flow of my project.

This document will answer the following:

- What jobs exist?
- What date does each job consume?
- What data does each job produce?
- What layer (Bronze/Silver/Gold) does it touch?
- What triggers the next job?



## Level 0 - External Triggers
Here as airflow resides outside of databricks on my local machine.  Its and external airflow scheduler that will be used to call and run databricks jobs

```yml
[ Airflow Scheduler ]
        |
        v

```

## Level 1 - Data ingestion zone (Bronze)

```yml
job_stock_market_data_ingestion
    Inputs:
        - environment.yml (dates, run_id)
        - base.yml (tickers)
    Outputs:
        - bronze.prices_daily
        - bronze.benchmark_daily
```
Here we will gather our ticker market data for the data from yahoo finance band break the data up into our prices_daily table (this will hold our main tickers) and the benchmarks_daily table which houses the market data for the two etfs we are using as a benchmark.

Purpose:
 - Fetch historical + incremental stock & ETF prices (need the historical to create the forecasting models and incrmental as we want this to go foward in time to see how well it does)
 - NO transformations are done at this layer all were adding is key bronze meta data from the the config files possible and the raw daily data from yahoo fiance for the period in question.

## Level 2 - Data Validation & Quality (Bronze - Silver gate)

```yml
job_data_validation
    Inputs:
        - bronze.prices_daily
        - bronze.benchmark_daily
    Ouputs:
        - silver.valid_prices_daily
        - silver.valid_benchmark_daily
        - silver.data_quality_metrics
```

Purpose:
 - Enforce minimum history (ensure we have up to the mininum period of data outline in config files)
 - Detect Missing days / nulls (holidays and weekends)
 - Fail fast before modeling (before modeling ensure everything up to this point is working if not fixed before moving on)

## Level 3 - Feature Engineering (Silver)

```yml
job_feature_engineering
    Inputs:
        - siliver.valid_prices_daily
    Outputs:
        - silver.feature_returns
        - silver.feature_returns_wide
```

Purpose:
 - Compute returns
 - have returns in wide format to measure volity for the covarance of the asset buddle.


## Level 4 - Forecasting (Gold - Modeling)

```yml
job_prophet_forecasting
    Inputs:
        - silver.features_*
        - forecasting.yml
        - environment.yml
    Outputs:
        - gold.price_forecasts
        - mlflow.prophet_models
```
Purpose:
 - One model per ticker
 - Logged into Mlflow (one databricks)
 - No portfolio logic yet (no rebalanceing or check sector weights)

Learning tie in:
 - Hands-On ML (time series concepts)
 - AI Engeering (model lifecyle and logging)

## Level 5 - Portfolio Optimization (Gold)

```yml
job_portfolio_optimization
    Inputs:
        - gold.price_forecasts
        - allocation.yml
        - capital.yml
        - base.yml
    Outputs:
        - gold.target_allocations
    

```

Purpose:
 - Apply risk-level sector caps
 - enforce max asset weight
 - produce target weights

 ## Level 6 - Capital Ledger Update (Gold)

```yml
job_capital_ledger_upate
    Inputs:
        - gold.target_allocations
        - gold.price_forecasts
        - capital.yml
    Outputs:
        - gold.portfolio_ledger
        - gold.benchmark_ledger
```

Purpose:
 - Track:
   - shares
   - market value
   - P&L
 - Compare vs Benchmark Portfolio

 This is where we can see if the rebalance every internval and updating risk level is does better then the buy and weight etf route.

 ## Level 7 - Publish for Consumption

 ```yml
 job_publish_outputs:
    - Inputs:
        gold.portfolio_ledger
        gold.benchmark_ledger
    - Outputs:
        - tables and graphs for Streamlit
```
Purpose:
 - Stable schemas
 - read-only consumer tables
 - No ML Logic

# Visual Summary

```yml
Airflow
  |
  v
Ingest → Validate → Features → Forecast → Optimize → Ledger → Publish
 Bronze      Bronze        Silver        Gold        Gold       Gold

```

