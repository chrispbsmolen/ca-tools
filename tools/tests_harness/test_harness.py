#!/usr/bin/env python3
"""Tests of tools/harness (fast tier, a few seconds, no network).

They use the fixed fixtures beside this file (wanted_fixture.csv, and ca_frame.csv and lower_bounds.csv,
a fixed slice of the table for the agent's tools), never the live table/, and write only into temporary
folders outside the repository.

  - a drawn list of targets is the same for the same seed;
  - two search runs with the same inputs give the same log and array, byte for byte, and replay says
    IDENTICAL; a changed log replays as DIFFERENT;
  - the judge rejects an array with one cell changed, a symbol out of range and a wrong number of columns;
  - the search stops on its move count; a run cut short by --abort-seconds is "aborted", never a pass;
  - a run is never overwritten, and --out inside the repository is refused;
  - the model solver, run from a cassette with no network, judges every reply, replays IDENTICAL, and a
    key set in the environment appears in no file it writes; without a key the live model solver refuses;
  - the agent solver, run from a scripted cassette with no network: its tools answer, an unknown tool
    and a search over the move budget are refused, the call and move budgets hold, the submitted array
    is judged again by both checkers, a submitted array that is not covered is invalid, a run with no
    submit is no_array, two turns in a row with no tool call end the run, a thinking block is kept, replay runs every tool again and is IDENTICAL, a changed tool result in the log
    replays as DIFFERENT, and the key appears in no file;
  - the repository is unchanged after all of it.

Usage: test_harness.py
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools", "harness"))
import harness  # noqa: E402

FIXTURE = os.path.join(HERE, "wanted_fixture.csv")
FAILS = []


def check(cond, name):
    print(("ok    " if cond else "FAIL  ") + name)
    if not cond:
        FAILS.append(name)


def run(argv):
    """harness.main with output captured; returns (exit code or SystemExit message, stdout)."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = harness.main(argv)
    except SystemExit as e:
        rc = e.code
    return rc, buf.getvalue()


def only_run(out):
    runs = sorted(os.listdir(os.path.join(out, "runs")))
    return runs[-1], os.path.join(out, "runs", runs[-1])


def git_state():
    try:
        return subprocess.run(["git", "-C", REPO, "status", "--porcelain", "--untracked-files=all"],
                              capture_output=True, text=True, check=True).stdout
    except Exception:
        return None


def main():
    before = git_state()
    tmp = tempfile.mkdtemp(prefix="harness_test_")
    try:
        body(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    after = git_state()
    check(before is None or before == after, "the repository is unchanged")
    print(f"\n{len(FAILS)} failed" if FAILS else "\nall passed")
    return 1 if FAILS else 0


def body(tmp):
    W = ["--wanted", FIXTURE]
    wanted = harness.read_wanted(FIXTURE)
    flt = dict(harness.DEFAULT_FILTER, k_max=40, n_max=200)

    # targets
    a = harness.draw_targets(wanted, 3, 11, flt)
    b = harness.draw_targets(wanted, 3, 11, flt)
    check(a == b, "the same draw seed gives the same targets")
    check(all(r["k"] <= 40 for r in a), "the filters hold for drawn targets")

    # two identical search runs, then replay
    o1, o2 = os.path.join(tmp, "o1"), os.path.join(tmp, "o2")
    args = ["--targets", "2,3,10", "--moves", "20000", "--seed", "3"]
    rc1, _ = run(["run", "--out", o1] + W + args)
    rc2, _ = run(["run", "--out", o2] + W + args)
    id1, d1 = only_run(o1)
    id2, d2 = only_run(o2)
    log1 = open(os.path.join(d1, "log.json"), "rb").read()
    log2 = open(os.path.join(d2, "log.json"), "rb").read()
    check(rc1 == 0 and rc2 == 0 and id1 == id2 and log1 == log2, "two search runs give the same log")
    L = json.loads(log1)
    check(L["array"] is not None and L["verdict"] in ("beat", "tie", "above_best"),
          "the search run gives a checked array")
    f1, f2 = os.path.join(d1, L["array"]["file"]), os.path.join(d2, L["array"]["file"])
    check(open(f1, "rb").read() == open(f2, "rb").read(), "and the same array file")
    check(all(k in L for k in ("seed", "budget", "programs", "wanted", "harness_sha256", "attempts")),
          "the log holds the recipe")
    check(all(len(p["sha256"]) == 64 for p in L["programs"].values()), "the log hashes every program source")
    check(not os.path.isabs(L["programs"]["search"]["source"]) and "/tmp" not in log1.decode(),
          "the log names no path of this machine")
    rc, outp = run(["replay", "--out", o1] + W + [id1])
    check(rc == 0 and "IDENTICAL" in outp, "replay of a search run is IDENTICAL")

    # a changed log replays as DIFFERENT
    L2 = dict(L, attempts=L["attempts"][:-1] + [dict(L["attempts"][-1], moves=1)])
    with open(os.path.join(d2, "log.json"), "wb") as f:
        f.write(harness.canonical(L2))
    rc, outp = run(["replay", "--out", o2] + W + [id2])
    check(rc == 1 and "DIFFERENT" in outp, "a changed log replays as DIFFERENT")

    # nothing overwritten, nothing in the repository
    rc, _ = run(["run", "--out", o1] + W + args)
    check(isinstance(rc, str) and "nothing is overwritten" in rc, "a run that exists is refused")
    rc, _ = run(["run", "--out", os.path.join(REPO, "tools", "harness_out")] + W + args)
    check(isinstance(rc, str) and "outside the repository" in rc, "--out inside the repository is refused")
    check(not os.path.exists(os.path.join(REPO, "tools", "harness_out")), "and nothing was made there")

    # the judge
    bins = {"ca_verify": os.path.join(o1, "bin", "ca_verify"),
            "ca_crosscheck": os.path.join(o1, "bin", "ca_crosscheck")}
    tg = next(r for r in wanted if (r["t"], r["v"], r["k"]) == (2, 2, 3))
    good = os.path.join(tmp, "good.txt")
    open(good, "w").write("0 0 0\n0 1 1\n1 0 1\n1 1 0\n")
    check(harness.judge(good, tg, bins)[0] == "tie", "the judge passes a covering array at the best size")
    bad = os.path.join(tmp, "bad.txt")
    open(bad, "w").write("0 0 0\n0 1 1\n1 0 1\n1 1 1\n")
    check(harness.judge(bad, tg, bins)[0] == "invalid", "the judge rejects an array with one cell changed")
    open(bad, "w").write("0 0 0\n0 1 1\n1 0 1\n1 2 0\n")
    check(harness.judge(bad, tg, bins)[0] == "invalid", "the judge rejects a symbol out of range")
    open(bad, "w").write("0 0\n0 1\n1 0\n1 1\n")
    check(harness.judge(bad, tg, bins)[0] == "invalid", "the judge rejects a wrong number of columns")
    check(harness.judge(None, tg, bins)[0] == "no_array", "no array is judged no_array")

    # the move budget, and abort
    o3 = os.path.join(tmp, "o3")
    rc, _ = run(["run", "--out", o3] + W + ["--targets", "2,7,60", "--moves", "5", "--start-percent", "100"])
    _, d3 = only_run(o3)
    L3 = json.loads(open(os.path.join(d3, "log.json")).read())
    check(L3["cost"]["moves"] == 5 and L3["verdict"] == "no_array",
          "the search stops on its move count")
    o4 = os.path.join(tmp, "o4")
    rc, _ = run(["run", "--out", o4] + W + ["--targets", "4,2,20", "--moves", "200000000",
                                            "--abort-seconds", "0.2"])
    _, d4 = only_run(o4)
    L4 = json.loads(open(os.path.join(d4, "log.json")).read())
    check(L4["verdict"] == "aborted" and L4["array"] is None, "a run cut short is aborted, never a pass")

    # the model solver from a cassette, with a key in the environment and no network
    secret = "sk-ant-test-DO-NOT-LOG-7f3a9c"
    os.environ[harness.KEY_ENV] = secret
    real_urlopen = urllib.request.urlopen

    def no_network(*a, **k):
        raise AssertionError("network used")
    urllib.request.urlopen = no_network
    try:
        cas = os.path.join(tmp, "cassette.json")
        json.dump([
            {"text": "Here it is:\n0 0 0\n0 1 1\n1 0 1\n", "input_tokens": 120, "output_tokens": 30},
            {"text": "0 0 0\n0 1 1\n1 0 1\n1 1 0\n", "input_tokens": 200, "output_tokens": 25},
        ], open(cas, "w"))
        o5 = os.path.join(tmp, "o5")
        rc, _ = run(["run", "--out", o5] + W + ["--targets", "2,2,3", "--solver", "cassette",
                                                "--model", "test-model", "--cassette", cas])
        id5, d5 = only_run(o5)
        L5 = json.loads(open(os.path.join(d5, "log.json")).read())
        check(rc == 0 and [x["verdict"] for x in L5["attempts"]] == ["invalid", "tie"],
              "the model solver judges every reply")
        check(L5["verdict"] == "tie" and L5["cost"]["tokens"] == 375, "it keeps the best array and counts tokens")
        rc, outp = run(["replay", "--out", o5] + W + [id5])
        check(rc == 0 and "IDENTICAL" in outp, "replay of a model run is IDENTICAL")
        leaked = []
        for root, _, files in os.walk(tmp):
            for fn in files:
                p = os.path.join(root, fn)
                if secret.encode() in open(p, "rb").read():
                    leaked.append(p)
        check(not leaked, "the key appears in no file the harness writes")
        del os.environ[harness.KEY_ENV]
        rc, _ = run(["run", "--out", os.path.join(tmp, "o6")] + W + ["--targets", "2,2,3", "--solver", "model",
                                                                    "--model", "test-model"])
        check(isinstance(rc, str) and harness.KEY_ENV in rc, "the live model solver refuses without a key")
        agent_tests(tmp, W, secret)
    finally:
        urllib.request.urlopen = real_urlopen
        os.environ.pop(harness.KEY_ENV, None)


def tu(i, name, inp):
    return {"type": "tool_use", "id": f"toolu_{i}", "name": name, "input": inp}


def turn(blocks, tin=1000, tout=50, stop="tool_use"):
    return {"content": blocks, "input_tokens": tin, "output_tokens": tout, "stop_reason": stop}


def agent_run(tmp, W, name, cassette, extra):
    cas = os.path.join(tmp, name + ".json")
    json.dump(cassette, open(cas, "w"))
    out = os.path.join(tmp, name)
    rc, _ = run(["run", "--out", out] + W + ["--targets", "2,3,10", "--solver", "agent-cassette",
                                             "--model", "test-model", "--cassette", cas] + extra)
    rid, d = only_run(out)
    return rc, out, rid, d, json.loads(open(os.path.join(d, "log.json")).read())


def agent_tests(tmp, W, secret):
    os.environ[harness.KEY_ENV] = secret
    cas = [
        turn([{"type": "text", "text": "Look first."}, tu(1, "lookup", {"t": 2, "v": 3, "k": 10}),
              tu(2, "open_sizes", {"t_max": 2, "v_max": 3, "limit": 3})]),
        turn([tu(3, "search", {"n": 20, "moves": 20000, "seed": 1})]),
        turn([tu(4, "check", {"array": "0 0 0 0 0 0 0 0 0 0\n1 1 1 1 1 1 1 1 1 1"}),
              tu(5, "shell", {"cmd": "ls /"}), tu(6, "search", {"n": 20, "moves": 999999, "seed": 1}),
              tu(7, "show", {"candidate": "../../etc/passwd"})]),
        turn([{"type": "text", "text": "Thinking."}], stop="end_turn"),
        turn([tu(8, "check", {"candidate": "c1"}), tu(9, "submit", {"candidate": "c1"}),
              tu(10, "lookup", {"t": 2, "v": 3, "k": 10})]),
    ]
    rc, out, rid, d, L = agent_run(tmp, W, "a1", cas, ["--moves", "50000"])
    res = [r for t in L["attempts"] for r in t["tool_results"]]
    by = {r["tool_use_id"]: r for r in res}
    check(rc == 0 and L["solver"] == "agent" and len(L["attempts"]) == 5, "the agent run reads every turn")
    check("best known N = 14" in by["toolu_1"]["output"] and "2,3,10,14" in by["toolu_2"]["output"],
          "lookup and open_sizes read the table files")
    check("candidate c1" in by["toolu_3"]["output"] and L["cost"]["moves"] == 20000,
          "search stores a candidate and its moves are counted")
    check("not covered" in by["toolu_4"]["output"] and "missing:" in by["toolu_4"]["output"],
          "check reports the missing tuples of a written array")
    check(by["toolu_5"]["is_error"] and "unknown tool" in by["toolu_5"]["output"], "an unknown tool is refused")
    check(by["toolu_6"]["is_error"] and "30000 search moves are left" in by["toolu_6"]["output"],
          "a search over the move budget is refused")
    check(by["toolu_7"]["is_error"] and "no candidate" in by["toolu_7"]["output"],
          "show takes a candidate id, never a path")
    check("toolu_10" not in by and L["cost"]["tool_calls"] == 10, "nothing runs after submit; calls are counted")
    check(L["cost"]["submitted"] == "c1" and L["verdict"] == "above_best" and L["array"]["N"] == 15,
          "the submitted array is judged again by both checkers")
    check(L["cost"]["tokens"] == 5 * 1050 and len(L["agent_sha256"]) == 64 and
          set(L["table_files"]) == {"ca_frame.csv", "lower_bounds.csv", "wanted"},
          "the log counts tokens and hashes agent.py and the table files")
    rc, outp = run(["replay", "--out", out] + W + [rid])
    check(rc == 0 and "IDENTICAL" in outp, "replay of an agent run runs every tool again and is IDENTICAL")
    raw = open(os.path.join(d, "log.json")).read()
    L2 = json.loads(raw)
    L2["attempts"][0]["tool_results"][0]["output"] = "t=2 v=3 k=10: best known N = 9"
    open(os.path.join(d, "log.json"), "wb").write(harness.canonical(L2))
    rc, outp = run(["replay", "--out", out] + W + [rid])
    check(rc == 1 and "DIFFERENT" in outp, "a changed tool result in the log replays as DIFFERENT")

    # a submitted array that is not covered; then budgets with no submit
    cas = [turn([tu(1, "check", {"array": "0 0 0 0 0 0 0 0 0 0"}), tu(2, "submit", {"candidate": "c1"})])]
    _, _, _, _, L = agent_run(tmp, W, "a2", cas, [])
    check(L["verdict"] == "invalid" and L["array"] is None, "a submitted array that is not covered is invalid")
    cas = [turn([tu(i, "lookup", {"t": 2, "v": 3, "k": 10})]) for i in range(1, 10)]
    _, _, _, _, L = agent_run(tmp, W, "a3", cas, ["--tool-calls", "3"])
    check(L["verdict"] == "no_array" and L["cost"]["tool_calls"] == 3 and len(L["attempts"]) == 3,
          "the tool call budget ends a run; no submit is no_array")
    cas = [turn([{"type": "text", "text": "hm"}], stop="end_turn") for _ in range(9)]
    _, _, _, _, L = agent_run(tmp, W, "a4", cas, ["--tool-calls", "40"])
    check(L["verdict"] == "no_array" and len(L["attempts"]) == 2,
          "two turns in a row with no tool call end the run (no tokens spent nagging)")
    cas = [turn([{"type": "text", "text": "hm"}], stop="end_turn"),
           turn([{"type": "thinking", "thinking": "try lookup", "signature": "sig1"},
                 tu(1, "lookup", {"t": 2, "v": 3, "k": 10})]),
           turn([], tout=8000, stop="max_tokens"),
           turn([tu(2, "lookup", {"t": 2, "v": 3, "k": 10})]),
           turn([{"type": "text", "text": "done"}], stop="end_turn"),
           turn([{"type": "text", "text": "nothing to submit"}], stop="end_turn"),
           turn([tu(3, "lookup", {"t": 2, "v": 3, "k": 10})])]
    _, out6, rid6, _, L = agent_run(tmp, W, "a6", cas, [])
    check(len(L["attempts"]) == 6 and L["cost"]["tool_calls"] == 6,
          "a tool call resets the count of idle turns; the run ends after the next two")
    check(L["attempts"][1]["content"][0] == {"type": "thinking", "thinking": "try lookup", "signature": "sig1"},
          "a thinking block is kept in the log as returned")
    rc, outp = run(["replay", "--out", out6] + W + [rid6])
    check(rc == 0 and "IDENTICAL" in outp, "and the run replays IDENTICAL")
    cas = [turn([tu(i, "lookup", {"t": 2, "v": 3, "k": 10})], tin=4000) for i in range(1, 10)]
    _, _, _, _, L = agent_run(tmp, W, "a5", cas, ["--tokens", "10000"])
    check(len(L["attempts"]) == 3 and L["cost"]["tokens"] == 12150, "the token budget ends a run")
    leaked = [os.path.join(r, f) for r, _, fs in os.walk(tmp) for f in fs
              if secret.encode() in open(os.path.join(r, f), "rb").read()]
    check(not leaked, "the key appears in no file the agent runs write")


if __name__ == "__main__":
    sys.exit(main())
