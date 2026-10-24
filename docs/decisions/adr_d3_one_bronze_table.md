A standard ADR  contains the following headings

# D3: One Bronze table for stocks and benchmarks 


# Status
Accepted 2026-10-23

# Context
Should we have two bronze tables that that have the stocks were tracking and the benchmark etfs used as a benchmark

# Decisiion
Will only create one bronze table to contain stock info on both the stocks were tracking and the benchmarks

# Consequences
- technical debt will be less as only need to maintain one table
- will create a binary flag to be able to seperate the stocks and benchmarks stocks using filters and or where clauses when designing the pipeline.
- Makes it easier in pipeline design when sending data into silver just have one table that feeds into the next after transforms.
- less code needs to be written as getting all bronze data can be done within a cleaner pipeline.