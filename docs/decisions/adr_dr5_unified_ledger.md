# ADR-D5: Unified ledger and valuation tables for strategies and benchmarks

# Status
accepted 2026-10-23

# Context
We need to maintain ledger for our stategy outcomes for our stock options and for our benchmarks

# Decisiion
Going with a single unified ledger and valuation tables for both strategies and benchmarks

# Consequences
- by going with a unified approach we ensure both strategies and benchmarks go through the same pipeline code and thus ensure same consitant code is run.
- makes testing easier as both are going through the same code.
- There is risk around features **risk_level** as benchmark__x rows would have null and the shape of the data as it relates to strategy_x vs bencharm_x rows  are different as the ledger for the benchmarks would h ave NULL for risk_level and only one row for benchmark while each ticker would would have a strategy row. Since we get a unified performance_comparison table that will make analysis and visualizing on the app easier to proces this is worth the risk. 
- As the risk_level is null for benchmark rows need to be aware of this and the reason for the risk_level is null as these are buy and hold.
- the hold value for benchmark rows is different  mean that a hold for a strategy row.  As the hold for benchmark is because its a buy and hold for entire simulation while hold for a strategy is the outcome of the optimzation algorithm.
