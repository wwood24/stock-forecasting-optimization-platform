import argparse
import datetime as dt
from dataclasses import dataclass
from pathlib import Path


@dataclass
class RunContext:
    as_of_date: dt.date = None
    mode: str = None
    config_dir: Path = None
    catalog: str = None
    schema_bronze: str = None
    schema_silver: str = None
    schema_gold: str = None
    schema_serving: str = None


def validate_date(s: str) -> dt.date:
    """Validate that the string date is in ISO 8601 format

    Parameters
    ----------
    s : str

    Returns
    -------
    dt.date
    """
    try:
        return dt.datetime.fromisoformat(s).date()
    except ValueError:
        print("Invalid value provided date needs to be ISO 8601 format")
        raise


def create_args(args=None) -> argparse.Namespace:
    """Gather the arguments into an argsparse.Namespace

    Parameters
    ----------
    args : _type_, optional
        by default None

    Returns
    -------
    argparse.Namespace
    """
    parser = argparse.ArgumentParser(
        prog="StockForecastingOptimizationPlatform",
        description="Building an end to end system for a small stock universe.",
    )
    # add the arguments to be able to parse into the Runtext object
    parser.add_argument(
        "--as_of_date",
        type=validate_date,
        help="Ensures that we get data up to this date thus no look ahead. Value needs to be in ISO 8601 format like: YYYY-MM-DD or YYYYMMDD",
    )
    parser.add_argument(
        "--mode",
        choices=["incremental", "full_refresh"],
        help="Indicates the mode we will be running the job as. Incremental or full refresh.",
    )
    parser.add_argument(
        "--config_dir",
        type=Path,
        help="Path to the config directory folder.",
    )
    parser.add_argument(
        "--catalog", type=str, help="Name of catalog we will be working in"
    )
    parser.add_argument("--schema_bronze", type=str, help="Name of bronze schema")
    parser.add_argument("--schema_silver", type=str, help="Name of silver schema")
    parser.add_argument("--schema_gold", type=str, help="Name of gold schema")
    parser.add_argument("--schema_serving", type=str, help="Name of serving schema")

    params = parser.parse_args(args)
    return params


def parse_args(args=None) -> RunContext:
    """Parse argumenents into a RunContext dataclass object.

    Parameters
    ----------
    args : _type_, optional
        by default None

    Returns
    -------
    RunContext
    """
    params = create_args(args)
    run_context = RunContext(**vars(params))
    return run_context
