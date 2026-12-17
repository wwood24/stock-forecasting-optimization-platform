
import datetime as dt
from pathlib import Path

import pytest

from stockopt.entrypoints import RunContext, create_args, parse_args


def test_as_of_date_param():
    params = create_args(["--as_of_date", "20261001"])
    assert isinstance(params.as_of_date, dt.date)
    assert params.as_of_date == dt.date(2026, 10, 1)
    
    
def test_config_dir():
    params = create_args(
        [
            "--config_dir",
            "/home/wwood/repos/stock-forecasting-optimization-platform/configs",
        ]
    )
    assert isinstance(params.config_dir, Path)
    
     
def test_catch_as_of_date_error():
    with pytest.raises(SystemExit):
        create_args(["--as_of_date", "10122026"])
        
                
def test_args_run_context_intergration():
    run_context = parse_args(
        [
            "--as_of_date",
            "20261001",
            "--mode",
            "incremental",
            "--config_dir",
            "/home/wwood/repos/stock-forecasting-optimization-platform/configs",
            "--catalog",
            "stock_dev",
            "--schema_bronze",
            "bronze",
            "--schema_silver",
            "silver",
            "--schema_gold",
            "gold",
            "--schema_serving",
            "serving",
        ]
    )
    
    assert isinstance(run_context, RunContext)
    assert run_context.catalog == "stock_dev"
    assert run_context.mode == "incremental"