# "Superseded by docs/design-plan.md"

# Gold Layer Schemas
Outling the different gold table schemas for this project.

## features_for_forcasting

As prophet expects the data to be in this format **ds** for the date column and **y** be the feature were forecasting we will have the following table which comes from **silver.valid_prices_daily**. This will be stored as a feature store in in primary key is **ds, ticker**

| column | data type | description |
| ds | date | date of stock info |
| ticker | string | stock ticker |
| y | float | will either be the closed or adjusted closed price depending what is availble but will update configs with correct one once we pull the raw bronze data |


## forecast_prices_daily

The data from **gold.features_for_forecasting and the features outputed from the 
prophet model. This will only hold predicted values and historical data comes from silver tables as they arrive. The keys will be ds, ticker, run_id

| column | data type | description |
| ds | date | date |
| ticker | string | stock ticker |
| run_date | date | date prediction run |
| run_id | str | pipeline run that genearted forecast |
| yhat | float | predicted closed price |
| yhat_lower | float | lower level confidence intvernal |
| yhat_upper | float | upper leve confidence internval |
| is_forecast | boolean | used for graphing so we know which are true and which are predicted values |
| forecast_horizen_days | int | days ahead of last observed date (always 1-30 )|


What to think about if lower level is negative?

## Expected Returns daily
Here we need to calculate the expected returns of predicted prices this is calculated from our **gold.forecast_prices_daily** and our **silver.feature_returns** we need the silver table to get the last days actual close value to calculate the first daily return.  It will be measured as a percentage to align with our silver.featurns returns.

| column | data_type | description |
| run_id | string | run id for this run |
| run_date | date | date returns calculated |
| date | date | renamed from ds to allign with silver.features_returns |
| ticker | string | stock ticker | 
| is_forecast | boolean | used for graphing so we know which are true and which are predicted values |
| forecast_horizen_days | int | day index in forecast horizin (1,..n) |
| returns | float | the expected daily rate of returned measured by (yhat_t - yhat_{t-1})/yhat_{t-1}|

think about have the price_prev and price_curr in the table representing current price/predicted and previous one


