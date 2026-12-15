import argparse
import stockopt
from stockopt.entrypoints import parse_args



def hello_world():
    # parser = argparse.ArgumentParser(description='Hello Databricks World')
    # # add parsers
    # parser.add_argument('--catalog',type=str,help='name of the databricks catalog')
    # parser.add_argument('--bronze_schema',type=str,help='name of databricks bronze schema')
    # parser.add_argument('--silver_schema',type=str,help='name of databricks silver schema')
    # parser.add_argument('--gold_schema',type=str,help='name of databricks gold schema')
    # parser.add_argument('--serving_schema',type=str,help='name of databricks serving schema.')
    
    # args = parser.parse_args()
    # # now we will print the name of our catalog and schemas.
    # print(f'The Calalog we will be work in is: {args.catalog}')
    # print(f"""the Schemas we have are: {args.bronze_schema}, 
    #       {args.silver_schema},{args.gold_schema} and {args.serving_schema}""")
    
    run_context = parse_args()
    print(f'The starting date is: {run_context.as_of_date}')
    print(f'The gold schema is: {run_context.schema_gold}')
    