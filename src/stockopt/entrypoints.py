import argparse
import typing as t
import datetime as dt
from pathlib import Path
from dataclasses import dataclass, field



@dataclass
class RunContext:
    as_of_date: dt.date
    mode: str
    config_dir: Path
    catalog: str
    schema_bronze: str
    schema_silver: str
    schema_gold: str
    schema_serving: str
    

def validate_date(s):
    try:
        return dt.datetime.fromisoformat(s).date()
    except ValueError:
        print(f'Unable to parse date from {s} date needs to be ISO 8601 format compatiable')
    
    
def parse_args()-> RunContext:
    parser = argparse.ArgumentParser(
        prog='StockForecastingOptimizationPlatform',
        description='Building an end to end system for a small stock universe.'
    )
    # add the arguments to be able to parse into the Runtext object
    parser.add_argument('--as_of_date',type=validate_date,
                        help='Ensures that we get data up to this date thus no look ahead. Value needs to be in ISO 8601 format like: YYYY-MM-DD or YYYYMMDD')
    parser.add_argument('--mode',choices=['incremental','full_refresh'],
                        help='Indicates the mode we will be running the job as. Incremental or full refresh.')
    parser.add_argument('--catalog',type=str,help='Name of catalog we will be working in')
    parser.add_argument('--schema_bronze',type=str,help='Name of bronze schema')
    parser.add_argument('--schema_silver',type=str,help='Name of silver schema')
    parser.add_argument('--schema_gold', type=str,help='Name of gold schema')
    parser.add_argument('--schema_serving',type=str,help='Name of serving schema')
    
    args = parser.parse_args()
    
    run_context = RunContext(**args)
    
    return run_context
    
    