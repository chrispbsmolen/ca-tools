# Agent harness

A small evaluation harness over the table. It takes open sizes from `table/wanted.csv`, hands each one
to a solver under a fixed budget, judges every array with the table's exact checkers, logs each run so
that it replays to the same file, and reports what each solver reached and what it cost.

It needs Python 3 (standard library only) and a C compiler. The default solver needs no key and no
network, so anyone can run it at no cost.

## Run

    python3 tools/harness/harness.py run --out ~/harness_runs --draw 5 --draw-seed 1 --moves 200000
    python3 tools/harness/harness.py run --out ~/harness_runs --targets "2,5,36;3,3,22"
    python3 tools/harness/harness.py report --out ~/harness_runs
    python3 tools/harness/harness.py replay --out ~/harness_runs RUN_ID

`--out` must be a folder outside the repository. Everything the harness writes goes there:

    bin/                       the search program and the two checkers, built from this repository
    runs/RUN_ID/log.json       the run's recipe and result
    runs/RUN_ID/times.json     how long it took (kept apart, so the log replays byte for byte)
    runs/RUN_ID/CA_N_t_k_v.txt the array, when the checkers passed it
    replays/RUN_ID-1/          a replay, never written over the original
    report.md, report.csv      one row per run

## Targets

`--targets "t,v,k;..."` names open sizes. `--draw COUNT --draw-seed S` draws them at random, the same
ones for the same seed and the same `wanted.csv`. The draw is limited to small sizes by default
(`--t-max 3 --v-max 6 --k-max 40 --n-max 200`) so a run takes seconds.

## Solvers

All solvers sit behind one interface: a target and a budget in, a list of attempts and an array file
(or none) out.

- `search` (default): `search.c`, simulated annealing (Nurmela 2004; Torres-Jimenez and Rodriguez-Tello
  2012) written for the harness. It starts at `--start-percent` of the best known N (150 by default),
  and each time it covers every interaction it removes a row and goes on, until `--moves` moves are spent.
  It stops on a move count, never on a clock, and uses integer arithmetic only, so the same arguments
  give the same array on any machine (the table's recipe rule). It is a baseline, not a record tool.
- `model`: a model through the Anthropic Messages API, with `--model NAME`, `--attempts` replies and
  `--tokens` input plus output tokens. Each reply is checked, and the checker's verdict is sent back
  before the next one. **You supply your own key** in the environment variable `ANTHROPIC_API_KEY`.
  The key is read from the environment only. It is never written, logged or printed, and nothing in
  this repository or its CI holds a key. CI never calls a model.
- `cassette`: the replies of a model run read from a file, with no network. Replay uses it for model
  runs, and the tests use it.
- `agent`: a model that works through tools instead of answering in one reply (see below), with
  `--model NAME`, `--tool-calls`, `--tokens` and `--moves`. Your own key, as for `model`.
- `agent-cassette`: the turns of an agent run read from a file, with no network. Replay uses it for
  agent runs, and the tests use it.

### The agent solver

`agent.py` holds the tools. The model is told the target, the best known N and the lower bound, and it
can call:

| tool | what it does |
|---|---|
| `lookup(t, v, k)` | the table's best known N (counted rule) and lower bound at a size, read from `ca_frame.csv` and `lower_bounds.csv` |
| `open_sizes(t_max, v_max, k_max, limit)` | open sizes from `wanted.csv` |
| `search(n, moves, seed)` | runs `search.c` for the target from n rows; the moves come out of `--moves` |
| `check(array or candidate)` | runs `ca_verify` on a candidate: covered, or how many tuples are missing and a few of them |
| `show(candidate)` | a candidate's rows |
| `submit(candidate)` | ends the run with that candidate |

Every tool runs on your machine, inside the harness. The tools only read the table files and run the
two programs built from this repository. Arrays the model writes go to the run's scratch folder as
numbered candidates. There is no shell, no file access by path, no network for the tools and no
access to the repository or to pull requests. The model starts from nothing: no tool hands it a stored
array.

The tools are not the judge. After `submit`, the harness checks the submitted array again with both
exact checkers, as for every solver. The run ends at `submit` or when the tool calls or tokens run out.
A run that submits nothing is `no_array`. A turn with no tool call counts as one call, and two such
turns in a row end the run, so a model that has stopped working spends no more tokens. The model's thinking
blocks are kept in the log as the API returns them.

The log holds every turn: the model's text, each tool call with its input and its full result, and the
tokens. It also holds the sha256 of `agent.py` and of the table files the tools read. The tools give the
same result for the same input, so replay feeds the logged turns back, runs every tool again, and the
log must come out byte for byte the same.

A real run costs money on your key. Each turn sends the whole conversation so far, so the input tokens
grow with every turn. `--tokens` caps input plus output tokens for each size, and the run stops when
it is spent.

`--abort-seconds` can cut a run short. Such a run is judged `aborted`, never a pass.

## Judge

Every array goes through `ca_verify.c` and `tools/ca_crosscheck.c`, the same two exact checkers that
the pull request checks run, and both must say covered. No model takes part in judging. The verdicts:

| verdict | meaning |
|---|---|
| `beat` | covered, N below the best known |
| `tie` | covered, N equal to the best known |
| `above_best` | covered, N above the best known (the report gives the gap) |
| `invalid` | a tuple is missing, a symbol is out of range or the shape is wrong |
| `no_array` | the solver returned nothing |
| `aborted` | cut short by `--abort-seconds` |

## Logs and replay

Each log is the run's recipe, under the table's rule for arrays built by search (every command, seed and hash recorded, and a second run must give the identical file): the target, the solver, the
sha256 of every program source, the build commands, the sha256 of `wanted.csv` and how the targets
were picked, the budget, the seed, every attempt, the array's sha256 and the verdict. It holds no path of
the machine, no time and no key. The run's name is a hash of its inputs, and a run whose folder exists
is refused, so nothing is overwritten.

`replay` runs a logged run again from its log in a new folder, and says `IDENTICAL` when the log and the
array come out byte for byte the same (`DIFFERENT` otherwise, with a note when a program, `harness.py` or
`wanted.csv` has changed since, and for an agent run when `agent.py` or a table file it read has changed). A model cannot be made to answer the same way twice, so a model run
replays from the replies stored in its log: that shows the harness, the tools and the judge give the
same result from the same replies.

## What it does not do

The harness only reads the table and checks arrays. It writes nothing to `table/`, `submissions/`, the
site or any record, and it holds no token. An array it finds is a lead, not a submission: it enters the
table only through the usual routes, built again with a full recipe, and judged
like every other submission.

Tests: `tools/tests_harness/test_harness.py` (in the fast tier of `.github/workflows/tests.yml`).
