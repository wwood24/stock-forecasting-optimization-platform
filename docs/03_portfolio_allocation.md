# Portfolio Allocation

- Forecasts will inform decisions
- Risk Level will govern behavior
- Capital history constrains actions (how much money we have at play and what we might gain or loose between runs)

## Inputs to Allocation (What the Engine will see)

At each reablance date, for each asset:

1. Expected return
  - From Prophet forecast (mean)
2. Uncertainty
  - Forecast interval width 
3. Recent forecast performance
  - Rolling error vs baseline
4. Sector
  - Tech, Financials, Energy, Healthcare
5. Current Holdings
  - Weight
  - Cost basis
  - Captial Tied Up
6. Global inputs
  - Total cacpital
  - risk_level

## Allocation Stages (Decision Pipeline)

1. Stage 1 - Asseet Eligibilty 

Before any allocation logic, An asset is eligible only if:

- Forecast uncertanity is below a threshold for that risk level
- forecast error has not deteriorated materially vs baseline
- no data quality flags this period

| Risk Level | Uncertainity Tolerance | 
| ---- | ----- |
| Conservative | Low |
| Balanced | Medium |
| Aggressive | High |

2. Stage 2 - Expected Return Scoring

For eligible assets:
 - Compute a risk-adjusted score

Risk Level controls:
 - How harsh uncertainty penalty is?
 - Whertere wide intevals disquality the asset or just reduce weight?

3. Stage 3 - Sector Balancing
Apply caps after scoring:

| Risk Level |  Sector Behavior |
| ------- | --------- |
| Conservative | Strong diversification |
| Balanced | Moderate diversification |
| Aggressive | Allows concentration |

This helps prevents the follow:
 - All in on Tech
 - Energy dominates due to regime

4. Stage 4 - Captital Normalization

Weights are normlaized to:
 - Sum to <=100%
 - respect min cash buffer

Cash is a position, not a leftover.

5. Stage 5 - Change Dampening

To prevent thrashing:
 - Limit max weight change per rebalance
 - especially strict for conservative mode


## Example Outcome

| Asset | Forecast | Uncertainty | Conservative | Aggressive |
| ------ | ------- | ---------- | ----------- | ----------- |
| RIVN | High | Very High | 0% | 15% |
| NXE.TO | Medium | High | 0 % | 10% |
| JNJ | Low | Low | 25% | 5% |

## ALLOCATION CONFIG

Asset universe & constraints questions to answer:
1. What is your rule if a ticker belongs to more than one sector (e.g., conglomerates or reclassification over time)?
2. How will the system behave if a sector has only 1 valid ticker after filtering (data gaps, delistings, missing history)?
3. What should happen if sector caps don’t sum to 1.0?
4. Do you want the allocation to be “hard caps” or “soft preferences” (penalty-based)?
5. What is the minimum number of assets the portfolio must hold?
6. Should risk_level affect sector caps, max asset weight, or both?
7. If the user chooses “aggressive,” which constraint relaxes first?
8. What is your fallback if a ticker has insufficient historical data for forecasting?
9. How will you handle corporate actions (splits, ticker changes) — ignore, adjust, or flag?

Answers: 
1. None as chose the set to tickers to avoid this as there busines are distinct and don't cross over.
2. this one happen as choose tickers that have more than 2 years of operations
3. It can't sum past 1 but during a reblancing process its allowed to have cash on hand if it doesn't fully sum to 1.
4. soft preferences
5. have the min assets being held any any one time be 5.
6. should affect both. I.e if its aggresssive should be more weighted to tech and allow higher allocation for single assets.
7. sector_cap first followed by max_weight_asset.
8. None for this project as all have been in business for many years but good point.
9. ignore splits. for ticker changes shouldn't happen but will adjust thus will need a give paramater that will be empty to be able to handle that so that we can if need link the old ticker with new ticker so data can still be used.

### Allocation Config Break down
Based on our project will we have the following key value pairs in our allocations config:

#### Sectors:
This will be a list and for this project it has 4 values:
  - Technology
  - Financials
  - Energy
  - Healthcare
The tickers we use for this project will be companies in these sectors.

#### Tickers:
This is also a list and its the list of tickers that will be used for this project which are:
  - RIVN
  - NVDA
  - PRL.TO
  - BB
  - NXE
  - JPM
  - WCP.TO
  - JNJ
  - PFE
#### Sector Caps
This will be a nested dictionary that based on the risk leve one selects of **aggressive**, **balance**, or **conservative** will have a different sector weight breakdown.

- aggressive:
  - Tech: 0.60
  - Financial: 0.25
  - Energy: 0.10
  - Healthcare: 0.05
- balance:
  - Tech: 0.45
  - Financial: 0.25
  - Energy: 0.15
  - Healthcare: 0.15
- Conservative:
  - Tech: 0.25
  - Financial: 0.20
  - Energy: 0.15
  - Healthcare: 0.40

This is so that we can map risk level choice to sector threshold levels.

#### Data Requirements
Currently we only have one the **minimum_history_days** of 730 that need a min of 2 years of history data for each ticker.

#### Portfolio Contraints
Here we want to have constraints on the system when it come the optimation section which will be the following:

- max_weight_asst: 20% is the max weight a single asset can hold in the portfolio
- minimum_assets_held: 5 is the mininum number of assets to be held in portfolio at any given rebalancing.

This is to help ensure diversification as much as possible.

#### Tickers by sector
A nested dictionary so that we can known which ticker belongs to which sector.



