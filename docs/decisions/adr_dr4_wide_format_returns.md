# D4: Wide returns matrix computed in memory,

# Status
Accepted 2026-10-23

# Context
We need to convert the silver.returns_daily to wide format for voility measure of risk for the optimazation algorithm to help optimazation the amount one should hold for each stock during the optimzation rebalancing runs.

# Decisiion
will compute this within memory during the optimazation phase

# Consequences
- less technical dept as less tables we need to maintain
- faster pipeline jobs as we are not reading and writing to this table and is only needed during optimzation phase and only needs data for calculated at that time.