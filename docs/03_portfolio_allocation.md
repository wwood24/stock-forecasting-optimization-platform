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
