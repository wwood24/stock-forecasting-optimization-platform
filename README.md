# stock-forecasting-optimization-platform
Given a basket of stocks to work with will forecast feture stock prices and use those to optimize portfolio. It would realocate based on this optimazation. The system will be built between local development, databricks and endpoint a streamlit app. 

## Base Config 
The **base.yml** will control run to run parameters for the system and will have the following key value pairs:

- run (stuff that take null values but will be filled in at run time by airflow and jobs):
    run_id
    run_date
- risk_level (the list of risk levels the system can take on):
    - conservative
    - balance
    - aggressive
- asset_universe:
    - The sectors our stocks will come from (Technology, Financial, Energy and Healthcare)
- tickers:
    - by sector the list of tickers our sytem will be using
    - RIVN, NVDA, BB, PRL.TO, JPM, NXE, WCP.TO, JNJ, PFE
- benchmark_tickers
    - sp500: SPY
    - canadian_banks: XFN.TO
portfolio:
    - risk_level: balance (the current risk level set by system)
    - benchmark_enabled: true (boolean)
execution:
    - environmet: dev (dev or prod)
    - dry_run: false (true or false so we can test without write things to ledgers)
data:
    - start_date
   - end_date
logging:
    log_level: INFO (setting the log level to be use ind code so its dynamic)

## Allocation Config
The **allocaction.yml** will control requirements around portfolio alloctions, contraints and data requirements. It does this with the following key value pairs:

- sector_caps (uses the risk_level values as keys to control the sector allocation break down)
    - aggressive:
        - Technology
        - Financial
        - Energy
        - Healthcare
    - balance:
        - Technology
        - Financial
        - Energy
        - Healthcare
    - conservative:
        - Technology
        - Financial
        - Energy
        - Healthcare
each of these sectors will have weight values that will control the proportion of portfolio can go into that sector based on the risk level user wants.

- data_requirement controls the min history of days of values each ticker must have.
- portfolio_contraints:
    - max_weight_asset: controls the max proportion any one stock can have in the portfolio
    - minimum_assets_held: controls the min number of assets that must be held between any reblance period.

## Capital Config
The **capital.yml** will control how money will behave in this project.

- initial_capital: this controls the starting capital we will use for this project.
- reblancing: this will decide when money actually moves within the system.
- transcations: 
    - transcation cost will be zero which allows us to change that down later if needed
- portfolio_ledger:
    has keys that control things we will track such as shares, market_value
- benchmark_ledger:
    - supports our plan to compare our portfolio to a person who just invested in two etfs and held and did nothing the whole period of our simulation.
- simulation: 
    mode: backtest ( allows us to use historical data and work back up to present), paper use real marke data used aftger backtesting to validate behavior, live executes real trades this mode is outside the scope of this project and will not be used.
