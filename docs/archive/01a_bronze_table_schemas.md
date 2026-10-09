# "Superseded by docs/design-plan.md"

## Bronze Layer Schema
Even though our system will have benchmark tickers and the main portfolio tickers they will all sit in one bronze table with a binary column the can be use for down stream filtering

## Bronze - price daily
Here we will outline the schema layout for the **bronze.prices_daily** table that will be in the bronze schema.

| Column | Data Type | Description |
| ------- | -------- | ----------- |
| data_source| string | where data comes from yfinance |
| ingestion_timestamp | datetime | date and time data was gathered |
| ingestion_run_id | string | run id for the given run/job. |
| ticker | string | ticker symbol |
| currency | string | currency stock price is in (CAD, USD) |
| date | date | date of stock info |
| open | float | opening price of stock |
| high | float | high the price reached that day |
| close | float | closing price of stock |
| adjusted_close | float | adjusted closing price |
| volume | int | number of shares traded that day |
| is_benchmark_ticker | binary | 1 if the ticker is one of the benchmark tickers else 0 |

