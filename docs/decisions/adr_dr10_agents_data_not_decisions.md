# ADR-D10: Agents produce data, not decisions; sentiment enters forecasting only as a challenger that must beat plain Prophet

# Status
Accepted 2026-10-23

# Context
The sentiment agent scores news into `sentiment_score`/`sentiment_daily`, but that data should not automatically influence money (the optimizer's expected-return input) just because an LLM produced it. We need a deterministic, auditable rule for whether and when sentiment-augmented forecasts (`prophet_sentiment`) are trusted over plain `prophet`.

# Decisiion
`prophet_sentiment` runs in parallel with plain `prophet` as a separate `model_type`, scored identically in `gold.forecast_metrics`. It is a challenger, not a replacement. Per ticker, `expected_returns.py` selects `prophet_sentiment` over `prophet` only after it has beaten `prophet` on MASE for `min_eval_periods` (3) consecutive rebalances; the selected model is recorded per ticker, per rebalance, in `gold.allocation_decision_log`. The agent produces the sentiment data; this deterministic MASE comparison, not the agent, decides whether that data is used. A ticker is also skipped from the challenger entirely until `min_sentiment_sessions` (60) of sentiment history exist (R7 — news can't be backfilled).

The win-streak check is stateless and re-evaluated fresh every rebalance: it asks "did `prophet_sentiment` beat `prophet` in each of the last 3 rebalances," not "is this ticker currently promoted." There is no hysteresis between promotion and demotion — a single losing month resets the streak to zero, even after a long run of wins.

will use **system.ai.gpt-oss-120b** llm model to perform sentinement analysis.  The agno agent using DatabricksOpenAI as the the client with **use_ai_gateway** to True allows us to use an agent to perform sentimentAnalysis on pandas columns containing news article.

# Consequences
- Makes rule D10's principle ("agents produce data, not decisions") concrete and auditable: the decision log shows exactly which model was used per ticker per rebalance, so "did sentiment help this month" is answerable after the fact, not just asserted by design intent.
- `min_eval_periods` is a config value (`sentiment.yml`), not hardcoded, so the promotion bar is tunable without a code change.
- **Known risk, accepted for now:** because the check is symmetric and stateless, a single noisy rebalance can erase an otherwise long winning streak, forcing the ticker back to plain `prophet` and requiring 3 fresh consecutive wins to re-promote. This could suppress sentiment's long-term contribution even when it's net-positive over a longer window. Asymmetric hysteresis (e.g., only demoting after its own losing streak) would address this but requires persisted per-ticker promotion state, which is a bigger change than currently scoped in E13-S5.
- Revisit this once `portfolio_backfill` produces real history: if `gold.forecast_metrics`/`allocation_decision_log` show the challenger thrashing in and out of selection often, that's the evidence needed to justify adding hysteresis.
