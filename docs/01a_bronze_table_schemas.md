# Bronze - price daily
Here we will outline the schema layout for the **bronze.price_daily** table that will be in the bronze schema.

| Column | Data Type | Description |
| ------- | -------- | ----------- |
| ticker | string | ticker symbol |
| date | datetime | date of stock info |
| open | float | opening price of stock |
| high | float | high the price reached that day |
| close | float | closing price of stock |
| adjusted_close | float | adjusted closing price |
| Volume | int | number of shares traded that day |

# bronze - benchmark daily
Here we will outlie the schema layout for the **bronze.benchmark_daily** table.


| Column | Data Type | Description |
| ------- | -------- | ----------- |
| ticker | string | ticker symbol |
| date | datetime | date of stock info |
| open | float | opening price of stock |
| high | float | high the price reach that day |
| close | float | closing price of stock |
| adjusted_close | float | adjusted closing price |
| Volume | int | number of shares traded that day |