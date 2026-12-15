# DataBricks Jobs 

Notes on job paramaters vs task paramaters.

Paramaters let one pass values into a job and its tasks and reference values between tasks.  For Lakeflow jobs there are the following paramaters and concepts for jobs:

- **job paramaters**: these are key-value pairs defined at a jbo level and pushed down to tasks. [job params](https://docs.daabricks.com/aws/en/jobs/job-parameters.md)
- **task paramaters**: these are key-value pairs or JSON array defined at the task level [task parameters](https://docs.databricks.com/aws/en/jobs/task-parameters.md)
- **Dynamic value references**: A syntax for referencing job conditions, metadata, and parameters when configuring tasks [dynamic values](https://docs.databricks.com/aws/en/jobs/dynamic-value-references.md)
- **Task Values**: a syntax fo capturing and referencing values generated during tasks runs. See [Ues task value to pass info between tasks](https://docs.databricks.com/aws/en/jobs/task-values.md)
- **Access parameter values in code**: How to read parameter values from inside your task code, by task type. See [Access parameter values from a task](https://docs.databricks.com/aws/en/jobs/parameter-use.md)

## Job parameters vs task parameters

Job params are key-value pairds defined at the job level (top level of the job defination).  You can override the default settings for job params whe you **run now with different params** or trigger a job run using the REST API.  Job params are pushed down ot the tasks that use the key-value params.  Other tasks can reference job parasms using dynamic value references.

Task paramaters set with  static values can only be overridden by updating the task definition.  Setting a sttic value for a job parameter is just configuring a default value which can be overriden when you **run now with different params** or trigger a job run using the REST API.

If a job parameter and a task parameter share a key, the job paramter takes precendence.

## Task-level Parameters

Thus for example the **python_wheel_task** of my *hello-world* job has task level params with static values thus the only way to udpate them is to update them in the task def and then redeploy the job.

## Job-level Parameters

These are key-value pairs defined once on the job itself each with its own defaults.

