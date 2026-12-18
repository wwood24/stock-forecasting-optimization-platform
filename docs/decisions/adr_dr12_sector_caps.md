# ADR-D11: Sector weights as upper limit difference moved to other sectors: Caps adding up to more than one

# Status
Accepted 2026-12-19

# Context
With full investment (Σw = 1) and caps that add up to exactly 1, each sector is forced to its cap. Every weight is already as high as it can be and they only just reach 1, so nothing can sit below its limit. Calling them "upper limits" changes the label but not one weight. For caps to actually do something, you need one of these:

Caps that add up to more than 1 (the original §7 design). The optimizer decides the sector mix within the limits and stays fully invested. Strong forecasts can tilt toward a sector.
Keep your numbers, but let the optimizer hold cash (Σw ≤ 1, with cash as an asset that returns 0). A sector can then be underweight, but only by holding cash. For example, if every Tech forecast is negative, the strategy can hold back. That addresses the trade-off I raised two answers ago, which is a real reason to prefer caps. Its cost is cash drag: the benchmarks are always fully invested, so strategies that hold cash will tend to lag them in rising markets. You'd probably also want a max_cash_weight setting, which brings back one of the keys we just deleted.
Targets (your previous answer). The sector mix is fixed, and the forecasts only pick stocks within each sector

# Decision
Went with lower with the difference moved to other sectors: caps adding up to more than 1 is possible


# Consequences
- Raise the caps so they add up to more than 1 for each risk level. The validator rule becomes: over all sectors, Σ min(cap, number of tickers × max_asset_weight) > 1. The amount above 1 is how much room the forecasts have to change the sector mix.
- The SLSQP problem with redundant equality constraints goes away, because caps are inequalities.
- The fallback goes back to "equal weight projected onto the constraints". Note that this projection is a small optimization problem in its own right, not a simple formula.
- The E8-S1 test: "when every Tech forecast is negative, the aggressive Tech weight is below its cap and the other sectors absorb the difference."