# ADR-D6: All risk levels simulated in parallel; app selects which to view

# Status
Accepted 2026-10-23

# Context
Each rebalance needs to produce strategy results for three risk levels (conservative, balanced, aggressive). We need to decide whether the pipeline simulates one risk level at a time (chosen by the user/config) and the user switches which one runs, or whether it simulates all three every time and the user only switches which one they're looking at.

# Decisiion
All three risk levels are simulated in parallel on every rebalance via a `for_each_task` over `risk_levels` (concurrency 3). Each one runs its own `allocate_and_rebalance` call and writes its own `strategy_<risk_level>` portfolio rows to `gold.target_allocations` and `gold.portfolio_ledger`. The Streamlit app's risk-level dropdown only selects which already-computed strategy to display — it never triggers a new simulation.

# Consequences
- By always having all three strategies computed, comparing risk levels at any point in history is just a different view query — no re-running history when the user changes their mind.
- Avoids the gap/backfill problem: if risk level were chosen on demand, switching later would leave missing history for the risk levels not previously selected.
- Costs 3x the optimizer/trade/ledger work on every rebalance and during `portfolio_backfill` (3x ledger rows, 3x decision-log rows, 3x compute), versus running one risk level at a time.
- This lines up with the Free Edition concurrency risk already in the risk register (R4: quotas on compute/concurrency/apps) — the mitigation there is capping concurrency at ≤3, which happens to match exactly the three risk levels this decision produces. Worth keeping that ceiling in mind if a fourth risk level is ever added.
