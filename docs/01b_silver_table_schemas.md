
# Silver Layer Schemas
Outling the different silver table schemas for this project.

## valid_prices_daily

This is just the clean version of bronze.prices_daily
- remove weekends and holidays (days exchange is closed as only forecasting and need days the stock exchange is opened)
- ensure price columns are valid values
  - is open = 0 valid?
  - is high < low  valid ?
  - is volume = 0 a concern?
  - can adjusted_closed by null?
- ensure date column is in date format (don't need time as our forcasting and analysis is per day values )
- append to data

| Column | Data Type | Description |
| ------- | -------- | ----------- |
| data_source| string | where data comes from **bronze.prices_daily** |
| ingestion_run_id | string | run id for the given run/job. |
| ticker | string | ticker symbol |
| date | date | date of stock info |
| open | float | opening price of stock |
| high | float | high the price reached that day |
| close | float | closing price of stock |
| adjusted_close | float | adjusted closing price |
| volume | int | number of shares traded that day |
| is_benchmark_ticker | binary | 1 if the ticker is one of the benchmark tickers else 0 |


## data_quality_metrics

This is just a table indicating quality checks from the **silver.valid_prices_daily**

| Column | Data Type | Description |
| ------- | -------- | ----------- |
| data_source| string | where data comes from calculated from changes made from brozne data that went into valid_prices_daily |
| ingestion_run_id | string | run id for the given run/job. |
| ticker | string | ticker  symbol |
| start_date | datetime | start date of period |
| end_date | datetime | end date of period |
| expected_nrows | int | expected number of observations within peirod |
| actual_nrows | int | the actual number of observations within period |
| prop_missing | float | proportion of missing |
| nerror_rows | int | number of rows in which price columns have issues |

The reason we have periods is for back pulling history data we will do that in chunkcs so it will have more data then a normal pull which would normally just be a single day for each ticker.

## feature_returns

This table will measure the daily Returns as a percentage. The close price might be the adjusted close price if that is availiable as that price adjust for any splits and or divivideds.

| column | data type | Description | 
| ------ | ---------- | ---------- |
| data_source | string | silver.valid_prices_daily |
| ingestion_run_id | string | run_id for this run |
| date | date | date of stock info |
| ticker | string | ticker were dealing with |
| returns | float | the daily rate of return measured by (close_price_t - close_price{t-1})/close_price_{t-1} | 

first trading daying in our database will have returns as NULL


## feature_returns_wide

This takes the table from **features_returns** and converts it into wide format to be used in the volility measure of risk for the optimazation algorithm.  This will be saved as a feature store with key as date

| column | data type | description |
| date | date | date of stock info | 
| returns_RIVN | float | Returns over this day |
| returns_NVDA | float | returns over this day |
| returns_BB   | float | returns over this day |
| returns_PRL.TO | float | returns over this day |
| returns_JPM | float | returns over this day |
| returns_NXE | float | returns over this day |
| returns_WCP.TO| float | returns over this day |
| returns_JNJ | float | returns over this day |
| returns_PFE| float | returns over this day |

## features_for_forcasting (might move this to gold layer)

As prophet expects the data to be in this format **ds** for the date column and **y** be the feature were forecasting we will have the following table which comes from **silver.valid_prices_daily**. This will be stored as a feature store in in primary key is **ds, ticker**

| column | data type | description |
| ds | date | date of stock info |
| ticker | string | stock ticker |
| y | float | will either be the closed or adjusted closed price depending what is availble but will update configs with correct one once we pull the raw bronze data |





todo: think about having a table for the rows that were drop for being invalid?