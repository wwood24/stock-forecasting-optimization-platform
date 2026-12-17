# Databricks Asset Bundle (DAB) Notes

My working notes on Databricks Asset Bundles, written up while building this project.
Organized by concept so I can use it as a study reference later.

## Contents

1. [Bundle init](#bundle-init)
2. [databricks.yml anatomy](#databricksyml-anatomy)
3. [Resources from a resource folder](#resources-from-a-resource-folder)
4. [Unity Catalog schema resources](#unity-catalog-schema-resources)
5. [Creating jobs](#creating-jobs)
6. [Python wheel tasks](#python-wheel-tasks)
7. [Artifacts vs. environment dependencies (the big gotcha)](#artifacts-vs-environment-dependencies-the-big-gotcha)
8. [Development mode renames resources (don't fight it)](#development-mode-renames-resources-dont-fight-it)

---

## Bundle init

To see the default list of templates available for scaffolding a project:

```bash
databricks bundle init --help
```

---

## databricks.yml anatomy

```yaml
bundle: # required
  name: string # required field
  # optional keys:
  cluster_id: string
  git:
    origin_url: string
    branch: string

# additional config files to pull in
include:
  - resources/*.yml
  # convention: jobs -> *.job.yml, pipelines -> *.pipeline.yml

# artifacts = local code that needs to be built/compiled before deployment
# (python wheels, R packages, Scala/JAR, etc). This step only builds and
# stages the file — see the gotcha section below for why that's not the
# whole story.
artifacts:
  python_artifact:
    type: whl
    build: python -m build

# declare variables here; values are assigned per-target below
variables:
  catalog:
    description: string
  notification_email:
    description: string

targets: # deployment environments (dev, staging, prod...)
  dev:
    mode: development # resources get prefixed e.g. [dev my_user_name], jobs/triggers paused by default
    default: true # makes this the default deploy target
    workspace:
      host: https://databricks-workspace.com # can leave blank and use the profile
    variables:
      catalog: stock_dev

  prod:
    mode: production
    workspace:
      host: https://databricks-workspace.com # or leave blank to pick up from DATABRICKS_HOST key
      # explicit root_path so prod always resolves to one single copy,
      # instead of depending on whichever user runs the deploy
      root_path: "/Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/${bundle.target}"
    variables:
      catalog: stock_prod
    permissions:
      - user_name: "{user_id}"
        level: CAN_MANAGE
```

**Key things to remember:**

- `${workspace.current_user.userName}` is resolved at deploy time to whoever is running `bundle deploy` — use it in `root_path` so prod has one canonical path instead of hardcoding a user.
- Every variable declared in `variables:` needs a value under **each** target's `variables:` block (or a `default:` on the variable itself).

---

## Resources from a resource folder

When a job/pipeline resource file points at a notebook or script, the path is
**relative to the location of the resource file itself**, not the repo root.

So from `resources/some_job.yml`, to reach a script that lives at the repo
root (e.g. `src/...`), you need to go up one level first: `../src/...`.

---

## Unity Catalog schema resources

Schemas can be declared as bundle resources too (`resources/schemas.yml`), so
they deploy alongside the jobs that use them:

```yaml
resources:
  schemas:
    bronze_schema:
      name: bronze
      catalog_name: ${var.catalog}
      comment: schema to hold our raw data
    silver_schema:
      name: silver
      catalog_name: ${var.catalog}
      comment: schema to hold our transformed, clean data
```

**Key concept — cross-resource references:** once a resource is declared, any
other resource in the bundle can reference its resolved fields with
`${resources.<resource_type>.<resource_key>.<field>}`. For example, a job task
can pass the real schema name through as a parameter without hardcoding it:

```yaml
parameters:
  - "--bronze_schema"
  - "${resources.schemas.bronze_schema.name}"
```

This is how `catalog` (a bundle **variable**, `${var.catalog}`) and
`bronze_schema` (a bundle **resource**, `${resources.schemas...}`) end up
looking similar but are two different reference systems — variables are
inputs you set per-target, resources are other things the bundle deploys.

---

## Creating jobs

- A job needs an **environments** block with an **environment_key**, conventionally named `default`.
- Each **task** that should run on serverless compute references that same key via `environment_key` (instead of `job_cluster_key`, which is for classic clusters).
- The environment `spec` needs a base version — either `client` or `environment_version` (both are accepted) — set to `"4"`.

```yaml
resources:
  jobs:
    hello-world-job:
      name: hello-world
      environments:
        - environment_key: default
          spec:
            environment_version: "4"
      tasks:
        - task_key: dab-hello-world
          environment_key: default
          python_wheel_task:
            entry_point: dab-hello-world-job
            package_name: stockopt
```

---

## Python wheel tasks

A `python_wheel_task` doesn't call a Python function directly — it calls a
**console script entry point**, the same mechanism `pip` uses to create CLI
commands. That entry point has to be registered in `pyproject.toml`:

```toml
[project.scripts]
dab-hello-world-job = "stockopt.scripts.hello_world_job:hello_world"
```

- `entry_point: dab-hello-world-job` in the job YAML must match the name on the **left** of `=` here.
- `package_name: stockopt` must match `[project] name` in `pyproject.toml` — i.e. the distribution name of the wheel, not a module path or the task's name.

---

## Artifacts vs. environment dependencies (the big gotcha)

**Symptom:** job fails with `python wheel with name stockopt could not be found`, even though `artifacts.python_artifact` is defined and the build succeeds.

**Root cause:** `artifacts` and installing a package are two separate steps,
and it's easy to assume the first one implies the second.

- `artifacts.python_artifact` only means: *run `python -m build` locally, then stage the resulting `.whl` so it's available to upload.* Build + stage — nothing more. It doesn't know or care whether any task actually uses that wheel.
- Something else has to say *"install that staged wheel into the environment this task runs in"* — and which mechanism does that depends on the compute type:
  - **Classic cluster job** → `libraries: - whl: ../dist/*.whl` on the task. The cluster installs it as a cluster library at startup.
  - **Serverless job** (`environment_key`) → there's no cluster to attach a library to. Instead, the environment's own `spec.dependencies` list is the pip-install step for that serverless container.

So for a serverless wheel task, the environment needs the wheel listed explicitly as a dependency, same path-resolution rule as [Resources from a resource folder](#resources-from-a-resource-folder) — relative to the resource file, so `../dist/*.whl` from `resources/`:

```yaml
environments:
  - environment_key: default
    spec:
      environment_version: "4"
      dependencies:
        - ../dist/*.whl   # <- without this, the wheel is built & staged but never installed
```

**Mental model:** building a wheel and never `pip install`-ing it into the
venv that runs your code — the file exists on disk, but the interpreter
executing your task doesn't have it on its path. `artifacts` is the build
step; `dependencies` (or `libraries`) is the install step. Always need both
for a custom package.

---

## Development mode renames resources (don't fight it)

`mode: development` auto-prefixes the **name** of resources the bundle
actually deploys (jobs, pipelines, schemas, etc.) with something that
identifies the dev deployer — "not every resource field," just the name.
Verified by running `databricks bundle validate -t <target> --output json`
and diffing `resources.schemas`:

```text
dev target:   catalog_name=stock_dev   name=dev_userid_bronze
prod target:  catalog_name=stock_prod  name=bronze
```

The prefix **format differs by resource type**, because it has to stay a
legal identifier for that resource:

- Jobs / pipelines → `[dev <short_name>] <name>` (brackets/spaces are fine — display names allow any string).
- Unity Catalog objects (schemas, etc.) → `dev_<username>_<name>` instead, since UC identifiers can't contain spaces or brackets.

A plain bundle **variable** like `catalog: stock_dev` is *not* touched by
this — that's just a literal string I chose to type, unrelated to the
auto-prefix mechanism.

**Important — don't strip the prefix.** `dev_userid_bronze` is the
actual, real schema that got created in Unity Catalog for the dev target.
Plain `bronze` was never created there — so hand-stripping the prefix in
PySpark/SQL code would point at a schema that doesn't exist in dev (and
only "work" by accident in prod, where there's no prefix at all).

The fix is to never hardcode a catalog/schema name in SQL or PySpark in the
first place. The job already passes the *real, resolved* name in as a
parameter (`--bronze_schema ${resources.schemas.bronze_schema.name}`), so
code should build fully-qualified names from those parameters, not literals:

```python
table_fqn = f"{args.catalog}.{args.bronze_schema}.my_table"
spark.read.table(table_fqn)
```

That line is correct in every target — `catalog` and `bronze_schema` are
never hardcoded, so there's nothing to strip or adjust per-environment.


## notfication_email
as we put that as a variable and removed it from the environments for security means it needs to be added at run time when running the validate, deploy and run commands to do that do the following:

use --var="notification_email=emailaddress" prior to other takes this allows one to inject that info at run time.