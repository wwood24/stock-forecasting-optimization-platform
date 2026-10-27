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
# Variables for the bundle Here we just declare them but will assign them below in the dev and prod targets
variables:
  catalog:
    description: string 
  schema:
    description: string

targets: # here we define targets like dev, staging prod
  dev:
    # the default target.
    # any jobs and triggers are paused by default
    
  

```