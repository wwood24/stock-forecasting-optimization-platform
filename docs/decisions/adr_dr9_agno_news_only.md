# ADR-D9: Agno for news collection and sentiment scoring; prices stay on the deterministic yfinance adapter

# Status
Accepted 2026-10-23

# Context
News collection and sentiment scoring need an LLM-capable framework, and Agno was chosen for that (toolkits for collection, an `Agent` with a pydantic structured output for scoring). Separately, we considered whether Agno's `YFinanceTools` toolkit class could also be used as a convenience wrapper for price ingestion (calling its methods directly, no agent/LLM involved), instead of calling `yfinance` directly in `ingestion/yahoo.py`.

We checked the actual Agno source for `YFinanceTools.get_historical_stock_prices` and `get_stock_fundamentals`: both call `yfinance` internally and then immediately serialize the result to a JSON string (`.to_json(orient="index")` / `json.dumps(...)`), because the toolkit is designed to hand text back into an LLM's context window, not to hand a typed object to calling code.

# Decisiion
Agno is scoped to news only: `ingestion/news.py` calls Agno's Yahoo Finance news function and the DuckDuckGo news toolkit directly (no agent, deterministic), and `agents/sentiment.py` uses an Agno `Agent` with a pydantic output schema to score articles. Prices are ingested by calling `yfinance` directly in `ingestion/yahoo.py` — not through Agno's `YFinanceTools` toolkit class, even though those methods don't invoke an LLM and would otherwise satisfy "no LLM in the price path."

# Consequences
- Avoids a pointless DataFrame -> JSON string -> DataFrame round trip: Agno's toolkit methods serialize yfinance's output to text internally, so using them would mean re-parsing a string back into a DataFrame and re-inferring dtypes (e.g. the index returns as stringified epoch-millis keys, not a `DatetimeIndex`) for no benefit over calling `yf.Ticker(symbol).history(...)` directly.
- Keeps `ingestion/yahoo.py` a genuinely thin adapter over `yfinance` (per R5's mitigation), rather than adding a second library's API surface between the code and the data source.
- Avoids scope creep: Agno's toolkit also exposes `get_stock_fundamentals` / `get_key_financial_ratios`, which are not part of any table defined in §8 (`bronze.prices_daily` is OHLCV only). Not routing prices through the toolkit means this ADR doesn't silently introduce an unplanned fundamentals/ratios table.
- Agno's dependency footprint (and whatever version churn it has) only affects the news/sentiment path, not the price path, which is the one everything else (returns, forecasting, optimization, ledger) depends on and must stay deterministic and reproducible from `as_of_date` alone.
