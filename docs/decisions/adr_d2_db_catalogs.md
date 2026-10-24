# D2: Environments separated by catalog in one Free Edition workspace

# Status
Accepted - 2026-10-17

# Context
Does the Databricks free addition support the ability to create multiple catalogs to support the ability to mimic production code of having dev and production envriornments within the same workspace.

# Decisiion
The free addition does support multiple catalogs thus created a **stock_dev** and a **stock_prod** catalog

# Consequences
- there is more resources to manage as now will have two catalogs with with schemas and tables to manage
- will allow us to properly mimic production runs that would run on a dev and prod workspace within this one work space.
- will be able to setup clear resource instructions between our dev and prod catalog for the CI/CD 
- allow us to have a logical seperation while still manataining a univied environment