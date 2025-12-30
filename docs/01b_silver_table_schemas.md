# Silver Valid Price Daily

This is just the clean version of bronze.prices_daily
- remove weekends and holidays (days exchange is closed)
- ensure price columns are valid values
- ensure volume is valid value
- ensure date column is in date format (don't need time as our forcasting and analysis is per day values )

| Column | Data Type | Description |
| ------- | -------- | ----------- |
| ticker | string | ticker symbol |
| date | datetime | date of stock info |
| open | float | opening price of stock |
| high | float | high the price reached that day |
| close | float | closing price of stock |
| Volume | int | number of shares traded that day |


# Silver data quality metrics

This is just a table indicating quality checks from the **silver.valid_prices_daily**

