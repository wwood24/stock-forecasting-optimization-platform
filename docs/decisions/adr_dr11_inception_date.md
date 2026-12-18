# ADR-D11: Inception date changed from 2023-01-31 to 2024-12-31

# Status
Accepted 2026-12-18

# Context
We have specific conflicts based on other decisions.
- min_history_days: 756 trading days for each stock but we have tickers like RIVN and PRL.TO that did not start trading until late 2021 thus would cause a break in on requirements of 756 days with current start date of 2023-01-31

# Decision
Made the decision to change the Inception day to 2024-12-31 

# Alternatives Rejected

- DROP RIVN: did not go with that route as part of the project was to kinda mimic how a approach of high risk growth stocks with rebalance compares to broad EFT weight an hold works.
- lower_min_history_days: rejected as we wanted a min of 3 years of training data to pick up as much paterns in seasonality that could be detected with our forecast model
- dynamic universe: As this is a learning project for learning the MLops and Databricks frameworks over best model wanted to keep things as simple as possible.

# Consequences
- shorter backtest: now we only have about 24 reblances up to now compared to 47.  That has impaces on evaluations peirods for our *rot_flag* and *min_eval_periods*: This is an acceptable risk as this project is not to actually make any stock market decisions.
- Inception now depends on the yougnest ticker: Adding new listed later would fore inception to move again.  Out of scope for this project as there is no plans to add new tickers once up and running Its mean for a close loop projrect.
- there is a thin safety margin of number of trading days for RIVN as were very close to the 788 about 756 based on holdiays and weekends but will need to check once at E4-S3