#!/usr/bin/env python3
"""A small evaluation harness over the table: open sizes in, solver runs under a budget, every result
judged by the table's exact checkers, every run logged so it replays to the same file.

    harness.py run    --out DIR (--targets "t,v,k;..." | --draw COUNT --seed S [filters])
                      [--solver search|model|cassette|agent|agent-cassette] [budget options]
    harness.py replay --out DIR RUN_ID
    harness.py report --out DIR

Read-only toward the table. The harness reads table/wanted.csv and the checker sources, and writes
only inside --out, which must lie outside the repository. Nothing it does writes to table/,
submissions/, the site or any record, and it holds no token. An array it finds is a lead, not a
submission: it enters the table only through the usual routes, built again with a full recipe.

Solvers (one interface: solve(target, budget, workdir) -> attempts, final array file or None):
  search    tools/harness/search.c, a simulated annealing program that stops on a move count
            (the table's recipe rule). No key, no network, no cost.
  model     a model through the Anthropic Messages API. The runner supplies the key in the
            environment variable ANTHROPIC_API_KEY and the model name with --model. The key is read
            from the environment only and is never written, logged or printed. Not used in CI.
  cassette  replays the replies of a logged model run (or a file of replies) without any network.
            replay uses it for model runs, and the tests use it.
  agent     a model that works through read-only tools run by the harness (agent.py): lookup,
            open_sizes, search, check, show, submit. Same key rule as model. Not used in CI.
  agent-cassette  replays the turns of a logged agent run, running every tool again, with no network.

Budget: --moves for the search program; --attempts and --tokens for a model; --tool-calls, --tokens
and --moves for the agent. --abort-seconds may cut
a run short; such a run is judged "aborted", never a pass.

Judge: ca_verify.c and tools/ca_crosscheck.c, the same two checkers the pull request checks run, built
from the repository's sources. Both must say covered. No model takes part in judging.

Log (the run's recipe: every command, seed and hash, so a second run gives the identical file): DIR/runs/RUN_ID/log.json with the target, the solver, the sha256
of every program source and input, the build commands, the budget, the seed, every attempt, the array's
sha256 and the verdict. It holds nothing that depends on the machine or the clock; times go in
DIR/runs/RUN_ID/times.json, which replay does not compare. RUN_ID is a hash of the run's inputs, so
the same run gets the same name, and nothing is overwritten: a run whose folder exists is refused.
"""
import argparse
import csv
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent  # noqa: E402  (the agent solver's read-only tools)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SEARCH_SRC = os.path.join(HERE, "search.c")
VERIFY_SRC = os.path.join(REPO, "ca_verify.c")
CROSS_SRC = os.path.join(REPO, "tools", "ca_crosscheck.c")
DEFAULT_WANTED = os.path.join(REPO, "table", "wanted.csv")
LOG_VERSION = 1
# The table files the agent's tools read, beside the wanted file; their sha256 goes in an agent run's log.
AGENT_TABLE_FILES = ("ca_frame.csv", "lower_bounds.csv")
KEY_ENV = "ANTHROPIC_API_KEY"

# Build commands, written into every log as they are run.
BUILD = {
    "search": ["cc", "-O2", "-o", "{out}", "{src}"],
    "ca_verify": ["cc", "-O3", "-pthread", "-o", "{out}", "{src}"],
    "ca_crosscheck": ["cc", "-O3", "-pthread", "-o", "{out}", "{src}"],
}
SOURCES = {"search": SEARCH_SRC, "ca_verify": VERIFY_SRC, "ca_crosscheck": CROSS_SRC}

# Default filters for a drawn target: small enough that one run takes seconds.
DEFAULT_FILTER = {"t_max": 3, "v_max": 6, "k_max": 40, "n_max": 200}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=True) + "\n").encode()


def inside(path, root):
    path, root = os.path.realpath(path), os.path.realpath(root)
    return path == root or path.startswith(root + os.sep)


# ---------------------------------------------------------------- targets

def read_wanted(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append({
                "t": int(r["t"]), "v": int(r["v"]), "k": int(r["k"]),
                "best_N": int(r["best_N"]),
                "smallest_array_N": int(r["smallest_array_N"]) if r.get("smallest_array_N") else None,
                "status": r.get("status", ""),
            })
    return rows


def parse_targets(text, wanted):
    index = {(r["t"], r["v"], r["k"]): r for r in wanted}
    out = []
    for part in text.split(";"):
        part = part.strip()
        if not part:
            continue
        t, v, k = (int(x) for x in part.split(","))
        if (t, v, k) not in index:
            raise SystemExit(f"target t={t}, v={v}, k={k} is not an open size in wanted.csv")
        out.append(index[(t, v, k)])
    return out


def draw_targets(wanted, count, seed, flt):
    pool = [r for r in wanted
            if r["t"] <= flt["t_max"] and r["v"] <= flt["v_max"] and r["k"] <= flt["k_max"]
            and r["best_N"] <= flt["n_max"]]
    pool.sort(key=lambda r: (r["t"], r["v"], r["k"]))
    if count > len(pool):
        raise SystemExit(f"only {len(pool)} open sizes pass the filters, {count} asked")
    return random.Random(seed).sample(pool, count)


def start_n(target, factor_percent):
    """The search starts above the best known size and works down one row at a time."""
    return -(-target["best_N"] * factor_percent // 100)


# ---------------------------------------------------------------- building

def build(name, bindir):
    src = SOURCES[name]
    out = os.path.join(bindir, name)
    cmd = [x.format(out=out, src=src) for x in BUILD[name]]
    if not os.path.exists(out):
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    return out, {"source": os.path.relpath(src, REPO), "sha256": sha256_file(src),
                 "build": " ".join(BUILD[name]).replace("{src}", os.path.relpath(src, REPO))}


# ---------------------------------------------------------------- judge

def judge(path, target, bins):
    """Both checkers must say covered. Returns (verdict, detail)."""
    if path is None or not os.path.exists(path):
        return "no_array", "the solver returned no array"
    t, v, k = target["t"], target["v"], target["k"]
    shape = array_shape(path, v)
    if shape is None:
        return "invalid", "the file is not an array of symbols 0..v-1 in equal rows"
    n, cols = shape
    if cols != k:
        return "invalid", f"the array has {cols} columns, the target has k = {k}"
    rcs = []
    for name in ("ca_verify", "ca_crosscheck"):
        p = subprocess.run([bins[name], path, str(t), str(v), "1"], capture_output=True, text=True)
        rcs.append(p.returncode)
    if rcs != [0, 0]:
        return "invalid", f"ca_verify exit {rcs[0]}, ca_crosscheck exit {rcs[1]}"
    best, smallest = target["best_N"], target["smallest_array_N"]
    if n < best:
        return "beat", f"N = {n}, below the best known {best}"
    if n == best:
        return "tie", f"N = {n}, equal to the best known {best}"
    return "above_best", f"N = {n}, {n - best} above the best known {best}" + (
        f" (smallest stored array {smallest})" if smallest else "")


def array_shape(path, v):
    n, cols = 0, None
    with open(path) as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            if not all(p.isdigit() and int(p) < v for p in parts):
                return None
            if cols is None:
                cols = len(parts)
            elif len(parts) != cols:
                return None
            n += 1
    return (n, cols) if n else None


# ---------------------------------------------------------------- solvers

class Aborted(Exception):
    pass


def solve_search(target, budget, work, bins, seed, deadline):
    out = os.path.join(work, "array.txt")
    n0 = start_n(target, budget["start_percent"])
    cmd = [bins["search"], str(target["t"]), str(target["k"]), str(target["v"]), str(n0),
           str(seed), str(budget["moves"]), out]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=None if deadline is None else max(0.0, deadline - time.monotonic()))
    except subprocess.TimeoutExpired:
        raise Aborted()
    if p.returncode != 0:
        return [{"error": p.stderr.strip()[:500]}], None, {"moves": 0}
    attempts, used = [], 0
    for line in p.stdout.splitlines():
        m = re.match(r"attempt N=(\d+) moves=(\d+) result=(\w+) uncovered=(\d+)", line)
        if m:
            a = {"N": int(m[1]), "moves": int(m[2]), "result": m[3], "uncovered": int(m[4])}
            used += a["moves"]
            attempts.append(a)
    covered = any(a["result"] == "covered" for a in attempts)
    return attempts, (out if covered else None), {"moves": used, "start_N": n0,
                                                   "command": "search " + " ".join(cmd[1:-1]) + " array.txt"}


PROMPT = """You are building a covering array CA(N; t={t}, k={k}, v={v}): an N x {k} array over the symbols \
0..{vm} in which every choice of {t} columns contains every one of the {vt} possible {t}-tuples in some row. \
The best known size is N = {best}. Reply with the array only: one row per line, {k} symbols separated by \
spaces, nothing else. A smaller N is better; an array that misses a tuple scores nothing."""


def extract_array(text, k, v):
    rows = []
    for line in text.splitlines():
        parts = line.replace(",", " ").split()
        if len(parts) == k and all(p.isdigit() and int(p) < v for p in parts):
            rows.append(" ".join(parts))
    return rows


class AnthropicModel:
    """The runner's own model access. The key comes from the environment and goes only into the
    request header; it is never stored on the object, written or printed."""
    URL = "https://api.anthropic.com/v1/messages"

    def __init__(self, model):
        if not os.environ.get(KEY_ENV):
            raise SystemExit(f"the model solver needs your own key in the environment variable {KEY_ENV}")
        self.model = model

    def reply(self, messages, max_tokens):
        body = json.dumps({"model": self.model, "max_tokens": max_tokens, "messages": messages}).encode()
        req = urllib.request.Request(self.URL, data=body, method="POST", headers={
            "content-type": "application/json", "anthropic-version": "2023-06-01",
            "x-api-key": os.environ[KEY_ENV]})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = json.load(r)
        except Exception as e:  # the message never carries the request headers
            raise SystemExit(f"model request failed: {type(e).__name__}")
        text = "".join(b.get("text", "") for b in data.get("content", []))
        u = data.get("usage", {})
        return text, int(u.get("input_tokens", 0)), int(u.get("output_tokens", 0))

    def turn(self, system, messages, tools, max_tokens):
        """One tool-use turn: the reply's content blocks (text and tool_use only), tokens, stop reason."""
        body = json.dumps({"model": self.model, "max_tokens": max_tokens, "system": system,
                           "tools": tools, "messages": messages}).encode()
        req = urllib.request.Request(self.URL, data=body, method="POST", headers={
            "content-type": "application/json", "anthropic-version": "2023-06-01",
            "x-api-key": os.environ[KEY_ENV]})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = json.load(r)
        except Exception as e:  # the message never carries the request headers
            raise SystemExit(f"model request failed: {type(e).__name__}")
        content = []
        for b in data.get("content", []):
            if b.get("type") in ("thinking", "redacted_thinking"):
                content.append(b)      # kept as returned: the next turn must carry it back unchanged
            elif b.get("type") == "text":
                content.append({"type": "text", "text": b.get("text", "")})
            elif b.get("type") == "tool_use":
                content.append({"type": "tool_use", "id": b.get("id"), "name": b.get("name"),
                                "input": b.get("input", {})})
        u = data.get("usage", {})
        return content, int(u.get("input_tokens", 0)), int(u.get("output_tokens", 0)), data.get("stop_reason")


class Cassette:
    """Replies read from a log or a JSON list of {text, input_tokens, output_tokens}; no network."""

    def __init__(self, replies, model):
        self.replies, self.model, self.i = list(replies), model, 0

    def reply(self, messages, max_tokens):
        if self.i >= len(self.replies):
            raise SystemExit("the cassette has no more replies")
        r = self.replies[self.i]
        self.i += 1
        return r["text"], r["input_tokens"], r["output_tokens"]

    def turn(self, system, messages, tools, max_tokens):
        if self.i >= len(self.replies):
            raise SystemExit("the cassette has no more replies")
        r = self.replies[self.i]
        self.i += 1
        return r["content"], r["input_tokens"], r["output_tokens"], r.get("stop_reason")


def solve_model(target, budget, work, bins, client, deadline):
    t, k, v = target["t"], target["k"], target["v"]
    messages = [{"role": "user", "content": PROMPT.format(
        t=t, k=k, v=v, vm=v - 1, vt=v ** t, best=target["best_N"])}]
    attempts, best_file, best_n, tokens = [], None, None, 0
    for i in range(budget["attempts"]):
        if deadline is not None and time.monotonic() > deadline:
            raise Aborted()
        left = budget["tokens"] - tokens
        if left <= 0:
            break
        text, tin, tout = client.reply(messages, min(left, budget["max_tokens_per_reply"]))
        tokens += tin + tout
        rows = extract_array(text, k, v)
        path = os.path.join(work, f"attempt_{i + 1}.txt")
        a = {"attempt": i + 1, "reply": text, "input_tokens": tin, "output_tokens": tout, "rows": len(rows)}
        if rows:
            with open(path, "w") as f:
                f.write("\n".join(rows) + "\n")
            verdict, detail = judge(path, target, bins)
            a.update(verdict=verdict, detail=detail, array_sha256=sha256_file(path))
            if verdict in ("beat", "tie", "above_best") and (best_n is None or len(rows) < best_n):
                best_file, best_n = path, len(rows)
        else:
            a.update(verdict="no_array", detail="no array found in the reply")
        attempts.append(a)
        if a["verdict"] in ("beat", "tie"):
            break
        messages += [{"role": "assistant", "content": text},
                     {"role": "user", "content": f"Checker: {a['verdict']}: {a['detail']}. Try again."}]
    return attempts, best_file, {"tokens": tokens, "model": client.model}


# ---------------------------------------------------------------- run

def is_agent(solver):
    return solver in ("agent", "agent-cassette")


def agent_files(wanted_path):
    """The files the agent's tools read: the wanted file given, and the table files beside it."""
    d = os.path.dirname(wanted_path)
    files = {"wanted": wanted_path}
    for name in AGENT_TABLE_FILES:
        files[name[:-4]] = os.path.join(d, name)
        if not os.path.exists(files[name[:-4]]):
            raise SystemExit(f"the agent solver needs {name} beside {os.path.basename(wanted_path)}")
    return files


def table_meta(files):
    return {os.path.basename(p) if k != "wanted" else "wanted": sha256_file(p) for k, p in sorted(files.items())}


def run_one(target, args, bins, programs, wanted_meta, out, cassette_replies=None):
    if args.solver == "search":
        budget = {"moves": args.moves, "start_percent": args.start_percent}
    elif is_agent(args.solver):
        budget = {"tool_calls": args.tool_calls, "tokens": args.tokens, "moves": args.moves,
                  "max_tokens_per_reply": args.max_tokens_per_reply}
    else:
        budget = {"attempts": args.attempts, "tokens": args.tokens,
                  "max_tokens_per_reply": args.max_tokens_per_reply}
    recipe = {
        "log_version": LOG_VERSION,
        "target": {k: target[k] for k in ("t", "v", "k", "best_N", "smallest_array_N")},
        "solver": {"cassette": "model", "agent-cassette": "agent"}.get(args.solver, args.solver),
        "model": args.model if args.solver != "search" else None,
        "seed": args.seed if args.solver == "search" else None,
        "budget": budget,
        "abort_seconds": args.abort_seconds,
        "wanted": wanted_meta,
        "programs": programs,
        "harness_sha256": sha256_file(os.path.abspath(__file__)),
    }
    if is_agent(args.solver):
        recipe["agent_sha256"] = sha256_file(agent.__file__)
        recipe["table_files"] = table_meta(args.agent_files)
    run_id = hashlib.sha256(canonical(recipe)).hexdigest()[:16]
    if args.solver != "search":
        # a model run is not repeatable from its inputs: the name also carries the moment it started
        run_id = hashlib.sha256((run_id + repr(time.time_ns())).encode()).hexdigest()[:16] \
            if cassette_replies is None else run_id
    rundir = os.path.join(out, "runs", run_id)
    if os.path.exists(rundir):
        raise SystemExit(f"run {run_id} exists already in {out}; nothing is overwritten")
    os.makedirs(rundir)
    work = tempfile.mkdtemp(prefix="harness_")
    t0 = time.monotonic()
    deadline = None if args.abort_seconds is None else t0 + args.abort_seconds
    try:
        try:
            if args.solver == "search":
                attempts, path, cost = solve_search(target, budget, work, bins, args.seed, deadline)
            else:
                client = Cassette(cassette_replies, args.model) if cassette_replies is not None \
                    else AnthropicModel(args.model)
                if is_agent(args.solver):
                    attempts, path, cost = agent.solve_agent(target, budget, work, bins, client, deadline,
                                                             args.agent_files, Aborted, time.monotonic)
                else:
                    attempts, path, cost = solve_model(target, budget, work, bins, client, deadline)
            verdict, detail = judge(path, target, bins)
        except Aborted:
            attempts, path, cost = [], None, {}
            verdict, detail = "aborted", f"cut short after {args.abort_seconds} s; an aborted run never passes"
        array = None
        if path is not None and verdict in ("beat", "tie", "above_best"):
            n = array_shape(path, target["v"])[0]
            name = f"CA_{n}_{target['t']}_{target['k']}_{target['v']}.txt"
            shutil.copyfile(path, os.path.join(rundir, name))
            array = {"file": name, "N": n, "sha256": sha256_file(os.path.join(rundir, name))}
        log = dict(recipe, attempts=attempts, cost=cost, verdict=verdict,
                   detail=detail, array=array)
        with open(os.path.join(rundir, "log.json"), "wb") as f:
            f.write(canonical(log))
        with open(os.path.join(rundir, "times.json"), "wb") as f:
            f.write(canonical({"seconds": round(time.monotonic() - t0, 3)}))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return run_id, verdict, detail


def check_out(out):
    if inside(out, REPO):
        raise SystemExit("--out must lie outside the repository: the harness never writes into it")
    os.makedirs(out, exist_ok=True)


def tools(out, need_search):
    bindir = os.path.join(out, "bin")
    os.makedirs(bindir, exist_ok=True)
    bins, programs = {}, {}
    for name in (["search"] if need_search else []) + ["ca_verify", "ca_crosscheck"]:
        bins[name], programs[name] = build(name, bindir)
    return bins, programs


def cmd_run(args):
    out = os.path.abspath(args.out)
    check_out(out)
    wanted_path = os.path.abspath(args.wanted)
    wanted = read_wanted(wanted_path)
    wanted_meta = {"file": os.path.basename(wanted_path), "sha256": sha256_file(wanted_path)}
    if args.targets:
        targets = parse_targets(args.targets, wanted)
        wanted_meta["pick"] = {"targets": args.targets}
    else:
        flt = {"t_max": args.t_max, "v_max": args.v_max, "k_max": args.k_max, "n_max": args.n_max}
        targets = draw_targets(wanted, args.draw, args.draw_seed, flt)
        wanted_meta["pick"] = {"draw": args.draw, "draw_seed": args.draw_seed, "filter": flt}
    cassette = None
    if args.solver in ("cassette", "agent-cassette"):
        with open(args.cassette) as f:
            cassette = json.load(f)
    if args.solver != "search" and not args.model:
        raise SystemExit("--model is needed for the model, agent and cassette solvers")
    args.agent_files = agent_files(wanted_path) if is_agent(args.solver) else None
    bins, programs = tools(out, args.solver == "search" or is_agent(args.solver))
    for tg in targets:
        rid, verdict, detail = run_one(tg, args, bins, programs, wanted_meta, out, cassette)
        print(f"{rid}  t={tg['t']} v={tg['v']} k={tg['k']}  {verdict}: {detail}")
    return 0


def cmd_replay(args):
    """Run a logged run again from its log in a fresh folder; the log and the array must come out
    byte for byte the same. The replay goes in DIR/replays/RUN_ID-N, never over the original."""
    out = os.path.abspath(args.out)
    src = os.path.join(out, "runs", args.run_id)
    with open(os.path.join(src, "log.json"), "rb") as f:
        raw = f.read()
    log = json.loads(raw)
    n = 1
    while os.path.exists(os.path.join(out, "replays", f"{args.run_id}-{n}")):
        n += 1
    rout = os.path.join(out, "replays", f"{args.run_id}-{n}")
    os.makedirs(rout)
    tg = log["target"]
    a = argparse.Namespace(solver={"search": "search", "agent": "agent-cassette"}.get(log["solver"], "cassette"),
                           tool_calls=log["budget"].get("tool_calls"),
                           agent_files=agent_files(os.path.abspath(args.wanted)) if log["solver"] == "agent"
                           else None,
                           model=log["model"], seed=log["seed"], abort_seconds=log["abort_seconds"],
                           moves=log["budget"].get("moves"), start_percent=log["budget"].get("start_percent"),
                           attempts=log["budget"].get("attempts"), tokens=log["budget"].get("tokens"),
                           max_tokens_per_reply=log["budget"].get("max_tokens_per_reply"))
    notes = []
    cassette = None
    if a.solver == "cassette":
        cassette = [{"text": x["reply"], "input_tokens": x["input_tokens"],
                     "output_tokens": x["output_tokens"]} for x in log["attempts"]]
    if a.solver == "agent-cassette":
        cassette = [{"content": x["content"], "input_tokens": x["input_tokens"],
                     "output_tokens": x["output_tokens"], "stop_reason": x["stop_reason"]}
                    for x in log["attempts"]]
        if table_meta(a.agent_files) != log["table_files"]:
            notes.append("a table file the tools read differs from the logged one")
        if sha256_file(agent.__file__) != log["agent_sha256"]:
            notes.append("agent.py differs from the logged version")
    bins, programs = tools(rout, a.solver == "search" or is_agent(a.solver))
    if programs != log["programs"]:
        notes.append("a program source differs from the logged one")
    if sha256_file(os.path.abspath(__file__)) != log["harness_sha256"]:
        notes.append("harness.py differs from the logged version")
    wanted_path = os.path.abspath(args.wanted)
    if sha256_file(wanted_path) != log["wanted"]["sha256"]:
        notes.append("wanted.csv differs from the logged one (the target's sizes are taken from the log)")
    rid, _, _ = run_one(dict(tg), a, bins, log["programs"], log["wanted"], rout, cassette)
    with open(os.path.join(rout, "runs", rid, "log.json"), "rb") as f:
        again = f.read()
    same = again == raw
    if same and log["array"]:
        same = sha256_file(os.path.join(rout, "runs", rid, log["array"]["file"])) == log["array"]["sha256"]
    result = ("IDENTICAL" if same else "DIFFERENT") + (": " + "; ".join(notes) if notes else "")
    with open(os.path.join(rout, "replay.txt"), "w") as f:
        f.write(f"replay of {args.run_id}: {result}\n")
    print(f"replay of {args.run_id}: {result}")
    return 0 if same else 1


def cmd_report(args):
    out = os.path.abspath(args.out)
    rows = []
    runs = os.path.join(out, "runs")
    for rid in sorted(os.listdir(runs)) if os.path.isdir(runs) else []:
        with open(os.path.join(runs, rid, "log.json")) as f:
            log = json.load(f)
        tp = os.path.join(runs, rid, "times.json")
        secs = json.load(open(tp))["seconds"] if os.path.exists(tp) else ""
        tg = log["target"]
        solver = log["solver"] + (f" ({log['model']})" if log.get("model") else "")
        cost = log["cost"].get("moves", log["cost"].get("tokens", ""))
        unit = "moves" if "moves" in log["cost"] else ("tokens" if "tokens" in log["cost"] else "")
        rows.append({"run": rid, "solver": solver, "t": tg["t"], "v": tg["v"], "k": tg["k"],
                     "best_N": tg["best_N"], "N_reached": log["array"]["N"] if log["array"] else "",
                     "gap": (log["array"]["N"] - tg["best_N"]) if log["array"] else "",
                     "verdict": log["verdict"], "cost": cost, "cost_unit": unit, "seconds": secs})
    rows.sort(key=lambda r: (r["solver"], r["t"], r["v"], r["k"], r["run"]))
    cols = ["solver", "t", "v", "k", "best_N", "N_reached", "gap", "verdict", "cost", "cost_unit", "seconds", "run"]
    with open(os.path.join(out, "report.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    lines = ["# Harness report", "",
             "Every array was checked by ca_verify and ca_crosscheck. gap = N reached minus the best known N.", "",
             "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--wanted", default=DEFAULT_WANTED)
    g = r.add_mutually_exclusive_group(required=True)
    g.add_argument("--targets", help='"t,v,k;t,v,k"')
    g.add_argument("--draw", type=int, help="number of open sizes to draw")
    r.add_argument("--draw-seed", type=int, default=1)
    r.add_argument("--t-max", type=int, default=DEFAULT_FILTER["t_max"])
    r.add_argument("--v-max", type=int, default=DEFAULT_FILTER["v_max"])
    r.add_argument("--k-max", type=int, default=DEFAULT_FILTER["k_max"])
    r.add_argument("--n-max", type=int, default=DEFAULT_FILTER["n_max"])
    r.add_argument("--solver", choices=["search", "model", "cassette", "agent", "agent-cassette"],
                   default="search")
    r.add_argument("--seed", type=int, default=1, help="search: the program's seed")
    r.add_argument("--moves", type=int, default=200000, help="search: the move budget")
    r.add_argument("--start-percent", type=int, default=150, help="search: start at this percent of the best N")
    r.add_argument("--model", help="model and cassette: the model name")
    r.add_argument("--attempts", type=int, default=3, help="model: replies allowed")
    r.add_argument("--tokens", type=int, default=50000, help="model: input plus output tokens allowed")
    r.add_argument("--max-tokens-per-reply", type=int, default=32000)
    r.add_argument("--tool-calls", type=int, default=40, help="agent: tool calls allowed")
    r.add_argument("--cassette", help="cassette: JSON list of replies")
    r.add_argument("--abort-seconds", type=float, default=None)
    p = sub.add_parser("replay")
    p.add_argument("--out", required=True)
    p.add_argument("--wanted", default=DEFAULT_WANTED)
    p.add_argument("run_id")
    q = sub.add_parser("report")
    q.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    return {"run": cmd_run, "replay": cmd_replay, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
