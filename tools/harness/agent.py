"""The agent solver of the harness: a model that works through read-only tools.

The model gets a target CA(N; t, k, v) and six tools. Every tool is run here, by the harness, on this machine:

  lookup(t, v, k)        the table's best known N (counted rule, ca_frame.csv) and the lower bound at a size
  open_sizes(...)        open sizes from wanted.csv
  search(n, moves, seed) the harness's own search program (search.c) from n rows, within the move budget
  check(array | candidate) the exact checker ca_verify on a candidate: covered, or the missing tuples
  show(candidate)        a candidate's rows
  submit(candidate)      ends the run with that candidate

Nothing a tool does can change anything outside the run's own scratch folder: the tools read the table's files,
run the two programs built from this repository, and write candidates to the scratch folder. There is no shell,
no file access by path, no network (the model call is the runner's own) and no pull request.

The tools are not the judge. After submit the harness checks the submitted array again with both exact checkers
(ca_verify and ca_crosscheck), as for every solver; the model takes no part in that verdict.

Every reply and every tool call with its result goes in the log. Tool results depend only on their inputs, the
table files (their sha256 is in the log) and the programs (built from logged sources), so a replay that feeds the
logged replies back reruns every tool and must produce the same log byte for byte.

The key is read from the environment by the caller (harness.AnthropicModel); nothing here sees it.
"""

import csv
import os
import re
import subprocess

TOOLS = [
    {"name": "lookup",
     "description": "The table's best known N for CA(N; t, k, v) under its counting rule, the k it is reached at, "
                    "and the proven lower bound at k. Read-only.",
     "input_schema": {"type": "object", "properties": {
         "t": {"type": "integer"}, "v": {"type": "integer"}, "k": {"type": "integer"}},
         "required": ["t", "v", "k"]}},
    {"name": "open_sizes",
     "description": "Open sizes (best known above the proven lower bound) from the table's wanted list, smallest "
                    "first. Read-only.",
     "input_schema": {"type": "object", "properties": {
         "t_max": {"type": "integer"}, "v_max": {"type": "integer"}, "k_max": {"type": "integer"},
         "limit": {"type": "integer", "description": "at most 20"}}}},
    {"name": "search",
     "description": "Run the harness's simulated annealing program for the target size from n rows with a given "
                    "number of moves and seed. Each time it covers every tuple it drops a row and goes on. "
                    "Returns a candidate id for the smallest covered array it found, if any. Moves come out of "
                    "the run's move budget.",
     "input_schema": {"type": "object", "properties": {
         "n": {"type": "integer"}, "moves": {"type": "integer"}, "seed": {"type": "integer"}},
         "required": ["n", "moves", "seed"]}},
    {"name": "check",
     "description": "Check a candidate for the target size with the exact checker: covered, or how many tuples are "
                    "missing and a few of them. Give either an array (one row per line, k symbols 0..v-1 "
                    "separated by spaces) or the id of an earlier candidate. A new array is stored as a candidate. "
                    "This is a tool, not the judge: the harness judges only what you submit.",
     "input_schema": {"type": "object", "properties": {
         "array": {"type": "string"}, "candidate": {"type": "string"}}}},
    {"name": "show",
     "description": "The rows of a candidate.",
     "input_schema": {"type": "object", "properties": {"candidate": {"type": "string"}},
                      "required": ["candidate"]}},
    {"name": "submit",
     "description": "End the run with this candidate. Only the submitted candidate is judged.",
     "input_schema": {"type": "object", "properties": {"candidate": {"type": "string"}},
                      "required": ["candidate"]}},
]

SYSTEM = """You are working on a covering array CA(N; t={t}, k={k}, v={v}): an N x {k} array over the symbols \
0..{vm} in which every choice of {t} columns contains each of the {vt} possible {t}-tuples in some row. The \
table's best known size is N = {best}; a proven lower bound is {lb}. The goal is the smallest N you can reach \
with a covered array. Use the tools: they run here, on the table's own programs. You may build arrays yourself \
and check them, or run the search program and improve on what it finds. When you are done, call submit with \
your best covered candidate. The run ends at submit or when the budget is spent; a run with nothing submitted \
scores nothing. Budget: {calls} tool calls and {moves} search moves."""

MAX_SHOW = 30000
IDLE_TURNS = 2       # the run ends after this many turns in a row with no tool call


def _int(x, name):
    if isinstance(x, bool) or not isinstance(x, int):
        raise ValueError(f"{name} must be an integer")
    return x


class Tools:
    def __init__(self, target, work, bins, files, budget):
        self.target, self.work, self.bins, self.files = target, work, bins, files
        self.moves_left = budget["moves"]
        self.moves_used = 0
        self.cands = {}          # id -> (path, N)
        self.submitted = None
        self._frame = None
        self._lb = None
        self._wanted = None

    # ------------------------------------------------------------ table files (read-only)

    def frame(self):
        if self._frame is None:
            self._frame = {}
            with open(self.files["ca_frame"], newline="") as f:
                for r in csv.DictReader(f):
                    self._frame.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))
            for v in self._frame.values():
                v.sort()
        return self._frame

    def lower(self, t, v, k):
        if self._lb is None:
            self._lb = []
            with open(self.files["lower_bounds"], newline="") as f:
                for r in csv.DictReader(f):
                    self._lb.append((int(r["t"]), int(r["v"]), int(r["k_min"]), int(r["k_max"]), int(r["bound"])))
        b = [lb for (tt, vv, a, z, lb) in self._lb if tt == t and vv == v and a <= k <= z]
        return max(b) if b else None

    def wanted(self):
        if self._wanted is None:
            with open(self.files["wanted"], newline="") as f:
                self._wanted = list(csv.DictReader(f))
        return self._wanted

    # ------------------------------------------------------------ helpers

    def _store(self, rows):
        cid = f"c{len(self.cands) + 1}"
        path = os.path.join(self.work, cid + ".txt")
        with open(path, "w") as f:
            f.write("\n".join(rows) + "\n")
        self.cands[cid] = (path, len(rows))
        return cid

    def _parse(self, text):
        k, v = self.target["k"], self.target["v"]
        rows = []
        for line in text.splitlines():
            parts = line.replace(",", " ").split()
            if not parts:
                continue
            if len(parts) != k or not all(p.isdigit() and int(p) < v for p in parts):
                raise ValueError(f"every row must have {k} symbols from 0..{v - 1}")
            rows.append(" ".join(parts))
        if not rows:
            raise ValueError("the array is empty")
        return rows

    def _cand(self, cid):
        if not isinstance(cid, str) or cid not in self.cands:
            raise ValueError(f"no candidate {cid!r}; candidates so far: {', '.join(self.cands) or 'none'}")
        return self.cands[cid]

    def _verify(self, path):
        t, v = self.target["t"], self.target["v"]
        p = subprocess.run([self.bins["ca_verify"], path, str(t), str(v), "1"], capture_output=True, text=True)
        keep = [ln.strip() for ln in p.stdout.splitlines()
                if ln.startswith(("VERIFIED", "NOT A COVERING")) or ln.strip().startswith("missing:")]
        return p.returncode == 0, keep[:9]

    # ------------------------------------------------------------ the tools

    def call(self, name, inp):
        """Returns (text, is_error). Every result is a function of the inputs and the logged files only."""
        try:
            if not isinstance(inp, dict):
                raise ValueError("the input must be an object")
            return getattr(self, "t_" + name)(inp), False
        except AttributeError:
            return f"unknown tool {name!r}", True
        except (ValueError, KeyError) as e:
            return f"error: {e}", True

    def t_lookup(self, inp):
        t, v, k = (_int(inp[x], x) for x in ("t", "v", "k"))
        steps = self.frame().get((t, v), [])
        hit = next(((kk, n) for kk, n in steps if kk >= k), None)
        lb = self.lower(t, v, k)
        if hit is None:
            return f"t={t} v={v} k={k}: no counted entry at or above k in the table; lower bound {lb}"
        return f"t={t} v={v} k={k}: best known N = {hit[1]} (reached at k = {hit[0]}); lower bound {lb}"

    def t_open_sizes(self, inp):
        tm, vm, km = (int(inp.get(x, d)) for x, d in (("t_max", 6), ("v_max", 25), ("k_max", 10 ** 9)))
        lim = max(1, min(20, int(inp.get("limit", 10))))
        rows = [r for r in self.wanted() if int(r["t"]) <= tm and int(r["v"]) <= vm and int(r["k"]) <= km]
        rows.sort(key=lambda r: (int(r["best_N"]), int(r["t"]), int(r["v"]), int(r["k"])))
        return "\n".join(["t,v,k,best_N,proven_floor"] +
                         [f"{r['t']},{r['v']},{r['k']},{r['best_N']},{r['proven_floor']}" for r in rows[:lim]])

    def t_search(self, inp):
        n, moves, seed = (_int(inp[x], x) for x in ("n", "moves", "seed"))
        t, k, v = self.target["t"], self.target["k"], self.target["v"]
        if n < 1 or moves < 1 or seed < 0:
            raise ValueError("n and moves must be positive and seed at least 0")
        if moves > self.moves_left:
            raise ValueError(f"only {self.moves_left} search moves are left in the budget")
        out = os.path.join(self.work, "search_out.txt")
        if os.path.exists(out):
            os.remove(out)
        p = subprocess.run([self.bins["search"], str(t), str(k), str(v), str(n), str(seed), str(moves), out],
                           capture_output=True, text=True)
        used, lines = 0, []
        for ln in p.stdout.splitlines():
            m = re.match(r"attempt N=(\d+) moves=(\d+) result=(\w+) uncovered=(\d+)", ln)
            if m:
                used += int(m[2])
                lines.append(f"N={m[1]}: {m[3]} after {m[2]} moves ({m[4]} uncovered)")
        self.moves_left -= used
        self.moves_used += used
        res = "\n".join(lines) or (p.stderr.strip()[:300] or "no output")
        if os.path.exists(out) and os.path.getsize(out) > 0:
            with open(out) as f:
                rows = [" ".join(ln.split()) for ln in f if ln.strip()]
            cid = self._store(rows)
            res += f"\nsmallest covered array: candidate {cid}, N = {len(rows)}"
        else:
            res += "\nno covered array found"
        return res + f"\nsearch moves left: {self.moves_left}"

    def t_check(self, inp):
        if "candidate" in inp and inp["candidate"]:
            cid = inp["candidate"]
            path, n = self._cand(cid)
        elif "array" in inp:
            if not isinstance(inp["array"], str):
                raise ValueError("array must be a string")
            rows = self._parse(inp["array"])
            cid = self._store(rows)
            path, n = self.cands[cid]
        else:
            raise ValueError("give an array or a candidate")
        ok, lines = self._verify(path)
        return f"candidate {cid}, N = {n}: " + ("covered" if ok else "not covered") + "\n" + "\n".join(lines)

    def t_show(self, inp):
        path, n = self._cand(inp["candidate"])
        with open(path) as f:
            text = f.read()
        if len(text) > MAX_SHOW:
            return f"candidate {inp['candidate']} has {n} rows, too long to show ({len(text)} characters)"
        return text

    def t_submit(self, inp):
        self._cand(inp["candidate"])
        self.submitted = inp["candidate"]
        return f"submitted {inp['candidate']}; the harness now judges it with both exact checkers"


def solve_agent(target, budget, work, bins, client, deadline, files, aborted_exc, now):
    """The tool-use loop. client.turn(system, messages, tools, max_tokens) returns
    (content blocks, input tokens, output tokens, stop reason). Returns (turns, final path or None, cost)."""
    tools = Tools(target, work, bins, files, budget)
    lb = tools.lower(target["t"], target["v"], target["k"])
    system = SYSTEM.format(t=target["t"], k=target["k"], v=target["v"], vm=target["v"] - 1,
                           vt=target["v"] ** target["t"], best=target["best_N"], lb=lb,
                           calls=budget["tool_calls"], moves=budget["moves"])
    messages = [{"role": "user", "content": "Begin."}]
    turns, tokens, calls, idle = [], 0, 0, 0
    while tools.submitted is None:
        if deadline is not None and now() > deadline:
            raise aborted_exc()
        left = budget["tokens"] - tokens
        if left <= 0 or calls >= budget["tool_calls"]:
            break
        content, tin, tout, stop = client.turn(system, messages, TOOLS,
                                               min(left, budget["max_tokens_per_reply"]))
        tokens += tin + tout
        turn = {"content": content, "input_tokens": tin, "output_tokens": tout, "stop_reason": stop,
                "tool_results": []}
        messages.append({"role": "assistant", "content": content})
        uses = [b for b in content if b.get("type") == "tool_use"]
        if not uses:
            turns.append(turn)
            calls += 1     # a turn without a tool call still spends one call, so the loop always ends
            idle += 1
            if idle >= IDLE_TURNS:
                break      # the model has stopped working: the run ends rather than spending more tokens
            messages.append({"role": "user", "content": "Use the tools, and call submit with your best covered "
                                                        "candidate when you are done. If you have nothing to submit, "
                                                        "say so and the run ends."})
            continue
        idle = 0
        results = []
        for b in uses:
            if calls >= budget["tool_calls"]:
                text, err = "the tool call budget is spent", True
            else:
                calls += 1
                text, err = tools.call(b.get("name"), b.get("input"))
            turn["tool_results"].append({"tool_use_id": b.get("id"), "name": b.get("name"),
                                         "input": b.get("input"), "output": text, "is_error": err})
            results.append({"type": "tool_result", "tool_use_id": b.get("id"), "content": text, "is_error": err})
            if tools.submitted is not None:
                break
        turns.append(turn)
        messages.append({"role": "user", "content": results})
    final = tools.cands[tools.submitted][0] if tools.submitted else None
    return turns, final, {"tokens": tokens, "tool_calls": calls, "moves": tools.moves_used, "model": client.model,
                          "submitted": tools.submitted}
