from stockopt.entrypoints import parse_args


def hello_world():
    """hellow test work
    """
    
    run_context = parse_args()
    
    print(f'The starting date is: {run_context.as_of_date}')
    print(f'The gold schema is: {run_context.schema_gold}')
    print(f'the config dir is: {run_context.config_dir}')
    