# SFP-8-E1-S4 Repository Scaffold

This is a write up of my review of the defaul-python datricks bundle layout for things I like, things I want to use and notes for remembering to setup up.

## Review options

to see an initial deafult list of templates one could use to create a project can do the following:

```bash
databricks bundle init --help
```

## Databricks yml
A basic databircks yaml file has the following layout

```yaml
bundle: # required
  name: string # this is required field for this section
  # optional keys one could add within this section
  cluster_id: string
  git:
    origin_url: string
    branch: string

# These are any additional configuration files to include
include:
  - resources/*.yml # this would include all yaml files one would have in the resource folder. This is normally where one would define jobs and pipeline workflows.
  # to define a job one normally uses this convention *.job.yml
  # to define a pipeline one would use *.pipeline.yml


# one can add arififacts like custom python packages for this bundle and resources to use.
# this to to compile local code that needsd to be built and compiled before deployment. Can also be like R notebooks/scripts scala.
artifacts:
  python_artifact:
    type: whl
    build: python -m build
# Variables for the bundle. Here we just declare them but will assign them below in the dev and prod targets. As a result this just declares we will create a catalog and schema variables and provide a description of each of them.
variables:
  catalog:
    description: string 
  schema:
    description: string

targets: # here we define targets like dev, staging, prod they define the deployment environment where ones code, jobs and pipelines reside and run in. The first value within the targets is the name a target.
  dev:
    # the default target.
    # any jobs and triggers are paused by default
    mode: development # using this mode deployed resources like python files get prefixed with [dev my_user_name]
    default: true # sets this as default target env to deploy too.
    workspace:
      host: https://databricks-workspace.com
    variables:
      # here one defines the variables we declared above the catalog and schema
  prod:
    mode: production
    workspace:
      host: https://databricks-workspace.com
      # one would want to explicity deplog to make sure there is only a single copy
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/${bundle.target}
    variables:
      # name the variables again
    permissions:
      - user_name: {user_id}
        level: CAN_MANAGE

  

```

## Adding resources from a resource folder

When adding say jobs in a resource folder and your are specifiy the path to the notebook or script note that the path is relative to where the job file is located thus to say go up one path one would use **../relative_path** to move up one folder out of current location and then into th relative path assuming that folder is one up from the resource folder

## creating jobs

- after naming the job need to have an **environments** section with an **enviornment_key** section with value of default
- when using servless compute after defining the task_key need a **environment_key** defined and can set that to default