# CI notes — E2-S3 (`.github/workflows/ci.yml`)

Working notes for building the CI workflow concept by concept. Work through each
module in order; don't skip to the YAML. Write your answers/notes under each
question as you go — this file is for you, not a spec to copy from.

Reference: build-plan.md E2-S3, design-plan.md §14.

---

## Module 1 — What a workflow file actually is

A GitHub Actions workflow is YAML describing: *when* to run (`on:`), *where* to
run (`runs-on:`), *what* to run (`jobs:` → each with `steps:`, executed in order,
stopping at the first failure by default).

Trigger needed: pull request targeting `main`. Find the GitHub Actions docs for
the `pull_request` event and the filter key that restricts it to a base branch.

- [x] Found the trigger syntax (don't paste it here — just confirm you found it)
- [x] Answered: why `pull_request` and not `push`? What breaks in this project's
      branching model (trunk-based, per-branch `dev` target) if you used `push`?

Notes:
Why: we want the CI workflow to run on a pull request to main because we want this workflow to run and pass before the code is actually merged into 'main' thus will will run the workflow indiate it passes for a human to review to accept the merge.  A push is mostly used on the deployment side of the workflow to run that workflow to send the code into the main branch.  By default the pull_request runs on default triggers of opened, syncronize and reopened so if one submitted a merge request and then repushed more changes it would trigger a re-run.

For this project as a our branches are jira task one would need to use a SFP-* branch to match any on those push but those are designed to be used for development of the code not for production runs thus do not need to run the ci on every one of those pushes.

---

## Module 2 — Steps are shell commands wrapped in metadata

Every step is `uses:` (packaged action) or `run:` (raw shell). Needed, in order:

1. Checkout the repo (`uses:` — a near-universal action exists for this)
2. Set up `uv` (there's an `astral-sh/setup-uv` action)
3. `uv sync` against the right extras group — check `pyproject.toml` for the
   group that has `ruff` + `pytest` in it

- [x] Identified the checkout action name
- [x] Identified the setup-uv action name
- [x] Found the correct extras group in `pyproject.toml`
- [x] Answered: why `uv sync` against `pyproject.toml`/`uv.lock` instead of
      `pip install -e ".[dev]"` like the local conda env? What does the lock
      file buy you across CI runs that a loose install doesn't?

Notes:
- to check out the repository the action is: **actions/checkout@v7** for version 7 which is the latest
- to setup and use *uv* one will set the name parameter in the yaml file to **-name: Install the latest version of uv** and then the uses key to **uses: astral-sh/setup-uv@v10** in side this have the *with: latest* command to use the latest version
- the extra groups defined in pyproject.toml are *dev* and *connect* the dev contains the ruff and the pytest packages needed for testing along side the code but not required by the package. We have no groups defined as we are not using uv locally by conda thus to mimic when running ci need to use the --extra key.
- because by default when one uses *uv sync --extra dev* since our pyproject.toml has a build section and defines where the package is by default this will sync and install the package in editable mode behind the seen similar to what pip does but its all managed and done for us. thus less commands one needs to run. We need to add the extra flag because sync will only install the custom package along with the dependencies when sync not install the extra which is ruff and pytest we need.
---

## Module 3 — Lint and test as fail-fast gates

Three separate `run:` steps, in this order: `ruff check .`, then
`ruff format --check .`, then `pytest tests/unit`.

- [x] Answered: why keep ruff and pytest as separate steps instead of chaining
      with `&&` in one step? What do you lose in the PR UI if you merge them?
- [x] Answered: why `tests/unit` and not all of `tests/`? Re-check the
      CLAUDE.md rule on what `tests/integration` requires — why can't CI run
      those here?

Notes:
- What you loose is if you have them all as one step the workflow in the UI would only show one step. Thus if one fails you will see the whole thing fail but make it harder to find was it the format, linting or some pytest failed.  By having them as 3 sepreate steps each will show up and have its own pass fail when the ci workflow runs.
- for these steps would run command be better as: **uv run ruff check** etc as we previous would have just setup uv in this remote environment
- they can't run them here as intergration test require databricks connect and as defined in our project pure python test run on CI and are put in the test/unit folder while intergration test are ran locally and on the dev catalog using the env that has databricks-connect installed.

---

## Module 4 — Authenticating the Databricks CLI without a profile

No `.databrickscfg` exists in CI. `databricks/setup-cli` installs the binary;
auth happens via environment variables instead of `--profile`.

- [x] Found the two env var names the CLI reads for host + PAT auth (you
      already named them in build-plan: `DATABRICKS_HOST`, `DATABRICKS_TOKEN`)
- [x] Found the GitHub Actions syntax to reference a repo secret in `env:`
      (starts with `secrets.`) and confirmed whether `env:` goes on the step,
      the job, or either
- [ ] Answered: could a compromised third-party action in the same job read
      `DATABRICKS_TOKEN` out of the environment? What's the blast radius if
      this PAT is your personal user vs. a scoped service principal? (This is
      the exact tension E2-S4 asks you to resolve.)

Notes:
-'env' goes in step part. the enviornment key that references the created environment in github is reference at the top normally after *runs-on*. 

---

## Module 5 — `bundle validate -t prod` inside a *PR* workflow

CI validates against the **prod** target but never deploys to prod here — only
`deploy.yml` (push to `main`) deploys.

- [ ] Answered: why validate `-t prod` here instead of `-t dev`? What class of
      bug would `-t dev` validation miss that could still break the prod
      deploy later? (Compare the `dev` vs `prod` target blocks in
      `databricks.yml` — variables, `mode:`, `root_path`.)

Notes:

---

## Module 6 — Branch protection (not YAML at all)

AC: "a PR with a failing test is blocked," "CI must pass; no direct pushes."
Workflow YAML alone doesn't enforce this — it's a GitHub repo setting.

- [ ] Found where in repo settings to require a status check before merging
- [ ] Answered: how does GitHub know which check name to require, and why does
      that option only appear *after* the workflow has run at least once?

Notes:

---

## Working checklist

- [ ] Module 1 done, trigger written
- [ ] Module 2 done, checkout/setup-uv/sync steps written
- [ ] Module 3 done, lint + unit test steps written
- [ ] Module 4 done, CLI setup + auth env vars written, secrets added in repo
      settings
- [ ] Module 5 done, `bundle validate -t prod` step written
- [ ] Module 6 done, branch protection turned on for `main`
- [ ] `databricks bundle validate --strict -t dev --profile <profile>` passes
      locally before pushing
- [ ] Opened a throwaway PR to confirm: failing test blocks merge, lint error
      blocks merge, clean PR shows green
