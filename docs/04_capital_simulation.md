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

# Bronze Silver Gold Mappings

- Bronze tables will store facts as they happended
- Silver tables organaizes facts
- Gold tables represents decisions and evaulations.


## Bronze - Raw Immutable Fact
The bronze layer will contain events and prices not interpretation.

1. Raw Market Prices (Assets and Benchmarks)
    - Asset prices
    - Benchmark ETF Prices

- They belong in the bronze layer because they are external facts that will never be correct but only appended to.
- The update candence:
 - daily ingestion
 - partioned by date

2. Benchmark Initial Purchase Event

As we want a benchmark this is a single historical event. **benchmark_initial_purchase_bronze**

| Field | 	Meaning |
| ------- | --------- |
| benchmark_name |	S&P 500 / CDN Bank ETF |
| purchase_date | 	Start date |
| initial_capital |	Fixed |
| price_at_purchase |	Market price |
| shares_held |	Calculated once |

Why Bronze:
- this fact that occured once
- must never change
- avoids re-buying benchmarks.

## Silver - Organized, Derived State

Silver will turn raw facts into structured state.

3. Benchmark Capital over Time

**benchmark_ledger_silver**
derived from:
 - **benchmark_initial_purchase_bronze**
 - daily benchmark prices (raw market prices data)
Contains:
 - Capital value per date
 - cumulative returns
 - Drawdowns (Optional Q1)
Why Silver:
 - this is derived from the upstream bronze data
 - reculated
 - no decision made at this point if logic changes we can rebuild safely

4. Portfolio Holdings

**portfolio_holdings_snapshot_silver**
derived from:
 - previous holdings
 - market prices
 - rebalance decisions
Why Silver:
 - it represents state of things not intent
 - it is deterministic given decisions + prices.

This represents the systems current position of holdings.

## Gold - Decisions, Judgement, Evaluation

Gold is where human and model intent lives.

5. Allocation Decision Log

**allocation_decision_log_gold**(key table)
Contains:
 - risk_level
 - eligibilty decision
 - rationale
 - confidence
Why Gold:
 - Contains decision records
 - not derivable from data alone
 - central to trust & auditability

6. Portfolio Ledger (Capital Evolution)

**portfolio_ledger_gold**:
Contains:
 - Capital before and after rebalance
 - cash allocation
 - risk level
Why Gold:
 - it is the **authoritive capital story**
 - represents outcomes of decisions
 - used directly by **Streamlit** and **Reporting**

7. Performance Comparsion

**performance_comparsion_gold**
Derived from:
 - **portolio_ledger_gold**
 - **benchmark_ledger_silver**
Why Gold:
 - This is the decision-grade evaulation
 - Used by humans to judge the system

## Summary of Tables

| Table | layer | Mutable? | Purpose |
| ----- | ----- | ------ | ------ |
| raw prices | Bronze | append only | Ground Truth |
| benchmark initial purchase | Bronze | Immutable | Benchmark invariant |
| benchmark ledger | Silver | Rebuidable | Benchmark evolution | 
| portfolio holdings snap shot | Silver | Rebuildable | current State |
| allocation decision_log | Gold | append-only | trust and audit |
| portfolio ledger | Gold | append-only | Capital evolution | 
| performance comparision | Gold | Rebuildable | Evaluation | 
 
 