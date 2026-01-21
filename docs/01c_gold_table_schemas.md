# Gold Layer Schemas
Outling the different gold table schemas for this project.

## features_for_forcasting

As prophet expects the data to be in this format **ds** for the date column and **y** be the feature were forecasting we will have the following table which comes from **silver.valid_prices_daily**. This will be stored as a feature store in in primary key is **ds, ticker**

| column | data type | description |
| ds | date | date of stock info |
| ticker | string | stock ticker |
| y | float | will either be the closed or adjusted closed price depending what is availble but will update configs with correct one once we pull the raw bronze data |


## price_forecasts

The data from **gold.features_for_forecasting and the features outputed from the 
prophet model.

| column | data type | description |
| ds | date | date |
| ticker | string | stock ticker |
| yhat | float | predicted closed price |
| yhat_lower | float | lower level confidence intvernal |
| yhat_upper | float | upper leve confidence internval


What to think about if lower level is negative?  