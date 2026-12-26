# Changelog

All notable changes to this project are documented here.

This log does not use [Semantic Versioning](https://semver.org/) releases: the project deploys to `prod` on every merge to `main` (see `.github/workflows/deploy.yml` in `docs/design-plan.md` §14), so there is no release-cut step to key entries off. Instead, each entry corresponds to one merged Jira story / PR, in the order it shipped.

## How to add an entry

When a PR for a story merges to `main`:

1. Add a new `##` heading above the most recent one: `## YYYY-MM-DD — <JIRA-KEY> <story-id> <short title>` (e.g. `## 2026-10-08 — SFP-12 E4-S1 Yahoo adapter`), matching the branch/PR naming in `CLAUDE.md`.
2. Under it, use whichever of these subsections apply (omit the rest):
   - `### Added` — new tables, jobs, entry points, config keys, app pages
   - `### Changed` — behavior, schema, or config changes to existing things
   - `### Fixed` — bug fixes
   - `### Removed` — deleted tables, jobs, config, or code
3. Keep entries short and factual (what shipped, not why — the "why" lives in the PR/Jira story). Link the story ID; don't restate its acceptance criteria.
4. Leave `[Unreleased]` at the top empty unless you're tracking work merged to a branch but not yet on `main`.

## [Unreleased]

## SFP-17-S3-S1 Reconcile Configs

Here we reconcile the config contracts in the configs folder to section 7 of the build-plan.md

### Base.yml

Clean up the *base.yml* config file removed all key values pairs and left with the following three main keys:

- *universe*: which is a list of dictionaries for the 9 stocks that will make up our universe of stocks to pick for our portfolio.
- *benchmark*: which is a list of dictionaries for the 2 ETFs that will be used as a benchmark to compare universe returns to a buy and hold strategy
- *primary_calendar*: set to the New York stock exchange as majority of assets are traded on that exchange.

### Data.yml

This is a new config doc which has the following key,values:

- history_start_date = 2015-01-01
- min_history_days = 756: this is take from **forecasting.yml**
- fetch_overlap_days = 5:  re-fetch window to catch late corrections

### Forecasting.yml

- moved *minimum_trading_days* to **data.yml** and renamed it too *min_history_days*
- replaced *prophet_settings* dict with *prophet* added the **growth** key so model training will determine which is best linear or logistic growth
- added baselines section which has *naive* and *drift*
- added the *rot* dict which has *mase_threshold*, *consective_periods* and *min_interval_coverage*

### Capital.yml

- added *rebalance_rule* which will be the last trading day of the month
- drop rebalancing section as *rebalance_days* moved to forecasting.yml and renamed as *horizon_trading_days*
- moved the transaction, cash_management, portfolio_ledger, benchmark_ledger and simulation sections as not part of the contract for this project.

### Sentiment.yml

Created the sentiment config.  Now because we are on the free additional to have the agent work need to do the following:

```python
from databricks_openai import DatabricksOpenAI
from agno.models.openai import OpenAIResponses

client = DatabricksOpenAI(use_ai_gateway=True)
creds = get_databricks_host_creds()

sentiment_agent = Agent(
        model=OpenAIResponses(
            id='system.ai.gpt-oss-120b',
            client=client
        ),
        description='You are a sentiment analysis agent.',
        instructions='''As a sentiment analysis agent, you will be given a news article and you will return a sentiment analysis of the article. The sentiment analysis should have the following fields: sentiment, score, and reason. The sentiment should be one of 'positive', 'negative', or 'neutral'. The score should be between 0 and 100. The reason should be a short explanation of why the sentiment is what it is. Based only on the news article.''',
        output_schema=SentimentAnalysis
    )
```

### Allocation.yml

- added the *covariance_lookback_days*
- removed *sector_caps*, *portfolio_contraints* as not part of the contracts
- replaced those removed with *risk_levels* which is a nested dictionary with keys *conservative*, *balanced* and *aggressive* ensured for each risk levle the sector_caps add up to greater than 1 as per requirements.


## [Released]

## 2026-12-19 SFP-62-E2-S5 Entry-Point Refactor

Clean up the *stockopt* package so that *entrypoint.py* is now a true entrypoint to the package.

### Added

- created **runtime.py** and moved everything from *entrypoints*


### Updated
- updated pyproject.toml to have the entrypoint hello work be the current entrypiont
- updated ci.yml to now include pytest coverage report when running pytest which will now indicate if test pass plus give us an indicating of how much of our current test cover the package and will fail if under 85%
- added community comment by **MishaKav/pytest-coverage-comment** that wil add comments to the PR for the review to see indicating the results of the pytest and coverage report.

### Removed
- removed the **script** folder as no longer required as all entrypoint functions for our jobs will be developed and called from *entrypoints*

## 2026-12-17 SFP-15-E2-S4 CD Workflow

### Added

- created the **deploy.myl** file that controls the worklow for the CD portion of the CI/CD pipeline to deploy to main
- created a prod env in github for this job to run on
- created service principal credentials for prod
- created the steps for the deploy job:
   - checkout repository
   - install uv
   - sync uv with resposority packages and extra optional dependencies
   - run ruff check
   - run ruff format check
   - run pytest
   - install databricks cli
   - deploy bundle to prod

### Update

- Had to use the PAT and not service principal as failing to connect to databricks on the free account
- had to add a uv pip install build to have the build package in the venv when running github actions as deployment failed at building the package
- updated deploy.yml to have the databricks deploy run as a subprocess of uv so that the build package tied to uv is part of the path when databricks.yml tries and build the package.

## 2026-12-17 SFP-14-E2-S3 CI Workflow

### Added

- created the **ci.yml** file that controls the workflow for CI
- ci runs on pull request to *main*
- ci does the following:
   - check out repository
   - install uv
   - use uv to sync using pyproject with --extra flag to ensure the dev additional dependencies get install which has ruff and pytest
   - run ruff check for linting
   - run ruff format --check to check for formating issues
   - run pyt test on the tests/unit folder
   - install databricks cli
   - validate bundle on prod target

## 2026-12-15 SFP-13-E2-S2 Entry Point and Paramater Pattern

### Added

- created the **entrypoint.py** file it contains the following:
   - *RunContext* data class which has **as_of_date, mode, config_dir, catalog, schema_bronze, schema_silver, schema_gold, and schema_serving** as attributes.
   - created the *create_args* function which has a **args** paramater set to none just so we can do pytest with these entrypiont functions.
   - created the *parse_args* function which returns the *RunContext* object when called.  This is the main function and the main entry point for this file to be used 

### Updated

- updated the **hello_world.job.yml** so that there is the main job level paramaters and then the task parameters reference those using the *{{job.parameters.name}}* dynamic naming convention to reference those which allows u s to have defualt values and overwrite key values at run time if we need to.



### Test

- created unit test and an intergration test testing both *create_args* and *parse_args* to ensure the arugments pass testing and the return object from parse_args is RunContext object
benchmark_capital_split:
 - {ticker: SPY,allocation_split: 0.70}
 - {ticker: XFN.TO, allocation_split: 0.30}
## 2026-12-06 SFP-12-E2-S1 Bundle skeleton with targets

### Added
- created the **databricks.yml**
- created the **schemas.yml** in the resource folder to define the schemas for our catalog 
- created the toy hello world job that runs a a script from our strockopt package.

## 2026-11-16 SFP-10-E1-S6 Agno and LLM 

### Added
- updated the pyproject.toml file so both the daily and databricks envs have agno as part of its dependencies so code can be develop using agno
- Created notebooks **AgnoSentimentScore** and **AgnoSentimentScorePurePython** both work but using pure python with the agent calls works as not have to worry about driver node and clusters with a pandas_udf potential errors of not having everything imported within that node.  As our functions will be pure python and numpy and pyspark is used to get data and store data as our data is small this is not an isssue for latency.

## 2026-11-12 SFP-9-E1-S5 Data Bricks Connect

### Added
- **stockopt_db_connect_env.yml** contains the initial required conda env for working with databricks locally
- updated **pyproject.toml** to have the **connect** optional depencency group to install the required databricks packages (databricks-connect, databricks-sdk, databricks-sqlalchemy, databricks-sql-connector)

## 2026-11-09 SFP-9-E1-S4 Repository Scaffold

### Added

- created the **resources** folder to hold the databricks job files we will create
- created the **stockopt** python packag which will hold our custom python code we will create
- created the **tests** folder to hold our unit and integration tests we will develop
- created the **pyproject.toml** basic file.
- created a simple test case that passes
- **stockopt_daily_env.yml** contains the initial required conda env for daily work on this project.

## 2026-10-25 SFP07-E1-S3 Network and Library Spike

### Updated

Within databricks environment tested yfinance, propeht and agno.  yfinance and propet were able to be installed and work correctly within the free version. Agno toolkits work correctly but the agent was inconistent with trying to use databricks models even throwing errors within additional software.  As result updated the build and design plan that if this occurs when developing the LLM part the the solution will still use Agno toolkits to get news but use datatbricks **ai_query** to call and use and LLM with a structured output.

## 2026-10-23 SFP-6-E1-S2 Catalogs and Schema Spike

### Added

- created stock_dev and stock_prod catalogs within my databricks workspace so that can implement ci/cd best practices of having a dev and prod environment.

## 2026-10-23 SFP-5-E1-S1 Workspace and CLI Auth

- Created access token into databricks
- ensured cli of databricks works and connects to databricks using new token

## 2026-10-23 SFP-2-E0-S2 Record Decisions

### Added 

- Created adr-d1 file on decision to remove airflow and using Lakeflow jobs with Declartive Automation Bundles through Databricks Environment.
- Created adr-d2
- created adr-d3
- created adr-d4
- created adr-d5
- created adr-d6
- created adr-d7
- created adr-d8
- created adr-d9
- created adr-d10

## 2026-10-09 SFP-2-E0-S1 archived old docs

### Removed 
Removed all old documents have been been replaced by hte design-plan and build-plan files and moved them to archive

<!-- Entries land above this line as stories merge. Newest at the top. -->

