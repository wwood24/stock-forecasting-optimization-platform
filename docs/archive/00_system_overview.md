# Superseded by docs/design-plan.md
# Stock Forecasting Optimization Platform Overview

This will be a year long project.

## Problem Statement
As a year long project the goal is to improve my ML Engineer skills by building an end to end Stock forecasting optimzation system.

## Contraints 
For this project we will have the following contraints 

- No transaction cost when mimimicing buy stocks what every is the price at time of buying is the stocks we will buy
- no fractional stock so closest whole number
- will use a risk_level rating when it comes to the opitmazation portion.  It will be three opttions
  - conservative
  - balance
  - aggressive
- Will not worry about currency conversion when dealing with stocks from Canada and the US.
- the stock exchange is closed on holidays so no trades would happend on those days thus need model to be aware
- stock exchange is also closed in weekends thus will need to have the model aware of weekends would not be in the data

## What is Success 
Here we will define what is success for each quarter of the year.

### Quarter 1

- to have the main document plans created 
- have the config file created


#### Base Config

Questions:

10. Is risk_level a label or a switch that maps to numeric behavior elsewhere?
11. Where is the mapping defined between risk_level and actual model / optimizer parameters?
12. Can the same DAG run multiple risk levels in parallel for comparison?
13. Is risk_level chosen by the user (Streamlit) or by the scheduler (Airflow)?
14. What happens if an invalid risk_level is passed at runtime?

Answers:
10. risk_level values are mentioned within the allocation.yml file as part of the sector_caps key which contains a nested dictionary where the the keys of that paramater are the risk_levels. As a result I say it smore of a switch but currently not mentioned in any of the other config files.
11. As mentioned in 10 its currently be mapped in the allocation.yml as part of the sector_caps indicating if they whoose one of these risk_levels what sector break down weights should be used.
12. I haven't thought about that yet
13. Once the streamlit is full designed it will be set by user in streamlit once all the historical data is pulled and we can start the actual process of going forward in time and make forecasts and rebalancing.
14. We will need to add some errors but since it will be a drop down menu in streamlit an invalid value would not be passed.

# Bronze Schema checklist
When building a bronze layer some key things to think about:
Bronze schema checklist (burn this into memory)

Before writing any code, ask:

1. Is this raw or derived?
2. Can this data be re-ingested safely?
3. Am I mixing concepts unnecessarily?
4. Am I future-proofing without over-engineering?
5. Is this table useful without ML?

# Silver Layer break down and overview

## valid_prices_daily 

What I want you to do next (before we proceed)

As your PM-coach, here’s your next action, no coding yet:

👉 Answer these five questions in your docs (1–2 lines each):

1. What makes a price row “invalid”?
  - if opening was zero
  - if high was less than low
  - if volume was 0
  - adjusted_close not null
2. Are non-trading days dropped or filtered?
  - we will not adjust weekends and holidays by having the data filled in with zeros or the previous closing values as that can affect forecasting and as such data will only be days of trading which is monday-friday except for holidays
3. Can the same (ticker, date) appear more than once?
 - No
4. Is Silver rebuilt or incrementally updated?
 - Incrementaly added goal is new data from bronze should be added to the silver table as we don't want to rebuild every day.
5. Is (ticker, date) your canonical key?
 - yes






