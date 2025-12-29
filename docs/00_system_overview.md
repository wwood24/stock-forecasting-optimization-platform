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





