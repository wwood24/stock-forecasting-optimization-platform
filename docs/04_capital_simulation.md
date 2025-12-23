# Capital Simulation

- We will start with $100,000 to invest
- Rebalance cadnce will be done once monthly at the end of each month.
- What is allowed
 - dropping a position in a month to go more in on another if the person is more aggressive risk level
- What is not allowed
  - introducing a new stock into the party
- Simulation will not proceed if we loose all money.
- Good perfmance means that are gains are comparable with following the following EFT
  - to check at end we will track one S&P 500 etf and one ETF in Canada around their banks
  - this will not affect chooses but used just to compare how the system is behaviing comparing if a person just allocated there $100k to those two etfs and never changed.

  ## Ledger Tables (Conceptual)

  1. Core Ledger Table

  A  **portfolio_ledger** one row per rebalance date

  | Field | Meaning |
  | ---- | ---- |
  | date | reblance date |
  | risk_level | Convservative/Balanced/Aggressive |
  | total_capital_before | capital at start |
  | total_captial_after | capital after reblance | 
  | cash_weight | % held as cash (what didn't get used) |
  | notes | high level commentary |

  2. Holdings Snapshot Table 

  A **portfolio_holdings_snapshot** table one row per asset per reblance

  | Field | Meaning |
  | ---- | ------- |
  | date | rebalance date |
  | ticker | Asset |
  | sector | Tech, Energy,etc |
  | weight | Portfolio weight |
  | units_held | shares |
  | market_value | Dollar Value |
  | forecast_epected_return | From Prophet |
  | forecast_uncertainity | interval width |
  | eligible | Yes/No |
  | eligibility_reason | if excluded |

  3. Decision Rational Table

  A **allocation_decision_log** table one row per asset per reblance:

   | Field | Meaning |
   | ---- | ------- |
   | date | rebalance date |
   | ticker | Asset |
   | decision | increase/decrease/hold/exclude |
   | risk_level | Context |
   | primary_reason | short text |
   | secondary_reason | optional | 
   | confidence_level | Low/Medium/High |

4. Benchmark Ledger (ETF Comparison)

A table tracking two ETFS for benchmark comparison. The benchmarks that will be tracked are:

- SPY (S&P 500 ETF)
- XFN.TO (Canadian banking)

This will represent the set it and foreget it investor.

| Field | Meaning |
| ---- | ------ |
| date | same rebalance date |
| benchmark_name | S&P 500 / CDN banks |
| initial_capital | fixed same every one |
| shares_held | calculated once, never changes |
| price_at_date | Market Price
| capital_value | Shares_Held * price_at_date|
| return_since_start | Cumulative  return|
| volatility_to_date | Rolling (optional Q1)|
| max_drawdown | to  date Optional |





 
 