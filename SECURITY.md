# Security

## Reporting a problem

Please report a security problem privately, not in a public issue. Use GitHub's
private vulnerability reporting (the Security tab of this repository, "Report a
vulnerability"), or email contact@coveringarraytools.org. You will get an answer
within a week.

Reports about the table's data are welcome in public: a size that looks wrong,
an array that fails a check, or a credit that is wrong can go in an ordinary
issue.

## What is in scope

- The workflows in `.github/workflows/`, which run on pull requests from anyone
  and some of which hold a token that can write to this repository or to Zenodo.
- The checkers and tools in `tools/` and the verifiers `ca_verify.c`,
  `ca_verify.py` and `tools/ca_crosscheck.c`, which read files that anyone can
  submit.
- The site built from this repository at https://coveringarraytools.org.

## How the repository is set up

- A pull request is checked by workflows that run on the `pull_request` event,
  with read-only access and no secrets. The tools that check it are taken from
  `main`, not from the pull request, and the pull request's files are read as
  data. Nothing a submitter sends is run.
- Workflows that write to the repository, to a pull request or to Zenodo run
  only from `main`, on `workflow_run`, a push to `main` or by hand. None uses
  `pull_request_target`.
- Every action a workflow uses is pinned to a full commit SHA. Dependabot
  (`.github/dependabot.yml`) proposes updates to those pins, and CodeQL
  (`.github/workflows/codeql.yml`) scans the Python code and the workflows.
- Values that come from a pull request or a run, such as a commit or a login,
  reach a workflow's script through environment variables, never by being
  written into the script.
