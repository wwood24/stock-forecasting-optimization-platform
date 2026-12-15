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

if one defines job level parameters one can use the dynamic values {{job.parameters.key_name}} to pass that value into a parameter at the task level to be used.  This helps to allow task level paramets not to be static and only be changed by a redeply

## Job-level Parameters

These are key-value pairs defined once on the job itself each with its own defaults.
These can be passed down into task level paramaters by using {{job.parameters.key_name}} as the value of the task parameter one wants to use. 

To change the default values on the UI when one can click the drop down beside run now at top right and choose **run now with different settings and then one can change the default values


## Run Job from terminal

to run the job with default paramas one would do the following:

```bash
databricks bundle run job_name -t dev 
```

to run the same job but overwrite params at run time do the following:

```bash
databricks bundle run job_name -t dev --params key=value
```

## Databrticks python wheel job

Here is a template for a job that has job level parameters and task level parameters which reference the job level for a python wheel job

```yaml
resources:
    jobs:
        job_resource_name:
            name: a_name_for_job
            environments:
                - environment_key: name_env
                  spec:
                    environment_verersion: "4" # get this from databricks UI for serverless info if using serverless
                    dependencies:
                        - ../dist/*.whl # if requiring to install a custom package that this job depends on
            parameters:
              - name: name_of_parameter
                default: value
            tasks:
              - task_key: task_key_name
                environment_key: name_env # needs to match the same name at the job level
                python_wheel_task: # the type of task this is could also be notebook_task
                    entry_point: name # given in pyproject.toml [project.scripts section]
                    package_name: name_of_custom_package
                    parameters:
                      - "name_of_paramater":
                      - "{{job.parameter.name_paramater}}" # assigns value unless overwritten at run time.
