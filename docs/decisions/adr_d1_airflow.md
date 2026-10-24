
# D1: Airflow removed orchestration done through Lakeflow jobs

# Status
Accepted - 2026-10-11

# Context
In designing the pipeline that will gather the raw bronze layer data and move it through to the gold layer as a pipeline we were deciding between a self manage orachestration layer or a plateform native one that already owns the data.

# Decisiion
Airflow will be removed and all orchestration will be Lakeflow Jobs using Delcarative Automation Bundles.Thus the project will contain a resource folder in which we define the jobs

# Consequences
- No self manage (thus no heavy operational lift) as it is fully manageed through databricks and runs on serverless compute.
- Using the Declartive Autmation Bundles will allow us to adopt Software engineering best practices
- High security goverened by unity catalog instead of requring external security
- Will loose the the auto logs that airflow creates but will get similar ability with Databricks built int logging to view job status and task logs
- does provide the flexibility that our modeling and data will be hosted and goverened within the same environment
- Does lock us into a vendor
- There will be a learning curve of the writing the orachasestraction jobs as yaml files to do the job while DAGs are just pure python functions.

