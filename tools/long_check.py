#!/usr/bin/env python3
"""long_check - the full check of arrays too large for one run of certificate-check.yml, in parts over several runs.

certificate-check.yml checks an array exactly when the estimate of either checker fits 400 core-hours. An array over that
was only screened (SCREENED), or left out when even a screen took too long. Here such an array is checked in full by both
checkers, ca_verify (or ca_count) and ca_crosscheck, cut into parts of at most PART_HOURS hours. long-check.yml runs a
batch of parts, keeps what they printed, and starts itself again until none is left. A part that did not finish is run
again by a later batch; the others are not. When every part is there, tools/ca_shard_merge.py proves from them that every
set of t columns was checked exactly once, as for every sharded check, and table-page.yml enters the array as VERIFIED.

The work waiting (items) is read from the repository, so there is no list to keep:
  - an entry of submissions/<slug>/upgrade.csv for a SCREENED array without a VERIFIED row, when the folder's
    NOT_APPLIED.md says that a check was over the budget (tools/auto_upgrade.py writes such a request for every array
    that enters as SCREENED);
  - a claim of submissions/<slug>/external.csv that is not in the table, when the folder's NOT_APPLIED.md says that it
    was left out as too large.
An array over MAX_CORE_HOURS is not taken, nor one whose NOT_APPLIED.md records that its full check failed ("refuse").
The smallest is taken first.

An item is kept as the folder DIR/<first 12 digits of its sha256>/ with plan.json (a plan of tools/check_upgrades.py
with this one entry, and the commit it was made at: every part runs there, so that all run the same checkers), tasks/
(what the finished parts printed) and, at the end, result/ (result.json, report.md and tasks/, the form that
check_upgrades.py --apply-result and external_array.py --exact-result read).

  long_check.py items                          the items, smallest first: "<sha12> <slug> <index> <core-hours>"
  long_check.py plan SHA12 --state DIR         make DIR/<sha12>/plan.json unless it is there
  long_check.py batch SHA12 --state DIR [--size N]
                                               the parts still to run, at most N, as a JSON list
  long_check.py collect SHA12 --state DIR --new FOLDER
                                               add the finished parts in FOLDER; prints "<new> <left>"
  long_check.py result SHA12 --state DIR       when no part is left: write result/ and print its outcome

  long_check.py refuse SHA12 --why FILE        note in the folder's NOT_APPLIED.md that the full check did not pass
  long_check.py settle SLUG                    delete the folder's NOT_APPLIED.md when every array it names is in the
                                               table as VERIFIED (prints "settled SLUG"), else leave it
  long_check.py fetch NAME --repo OWNER/NAME --out DIR
                                               the newest artifact NAME that long-check.yml saved on main; prints "found"
                                               or "none", and fails when GitHub cannot be asked

Standard library only, and gh for fetch. Exit status 0, or 2 for a usage error.
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_submission as cs  # noqa: E402
import check_upgrades as cu  # noqa: E402

PART_HOURS = 2.5            # by the doubled estimate, on RUNNER_THREADS threads; a job may take 6 hours
RUNNER_THREADS = 4
RUNNER_GB = 14.0
MAX_PARTS = 2000            # of one checker on one array
MAX_CORE_HOURS = 6000       # of both checkers on one array, by the doubled estimate
BATCH = 60                  # parts in one run
REFUSED = "the full check in parts did not pass: "


def budget():
    return argparse.Namespace(runner_threads=RUNNER_THREADS, runner_gb=RUNNER_GB, max_shards=MAX_PARTS,
                              shard_hours=PART_HOURS, safety=cs.COST_SAFETY)


def size(p):
    return p["core_hours"] + ((p.get("second") or {}).get("core_hours") or 0)


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip(): (x or "").strip() for k, x in r.items() if not isinstance(x, list)} for r in csv.DictReader(f)]


def items(root):
    """[dict(sha, slug, index, kind, N, t, k, v, source, plan)], smallest first"""
    table_dir, subs = os.path.join(root, "table"), os.path.join(root, "submissions")
    rows = read_rows(os.path.join(table_dir, "ca_table.csv"))
    verified = {r["array_sha256"] for r in rows if r["tier"] == "VERIFIED" and r["array_sha256"]}
    screened = {r["array_sha256"]: r for r in rows if r["tier"] == "SCREENED" and r["array_sha256"]}
    gone = {r["array_sha256"] for r in rows if r["tier"] in ("RETRACTED", "DISPUTED") and r["array_sha256"]}
    held = {r["sha256"]: r["location"] for r in read_rows(os.path.join(table_dir, "EXTERNAL.csv"))}
    files = {r["sha256"]: r["file"] for r in read_rows(os.path.join(table_dir, "MANIFEST.csv"))}
    out, seen = [], set()

    def add(kind, slug, i, sha, dims, source):
        if REFUSED + sha[:12] in text or sha in verified or sha in gone or sha in seen or not cu.HEX64.match(sha):
            return
        N, t, k, v = (int(x) for x in dims)
        p = cu.exact_plan(N, t, v, k, True, budget())       # with don't-care cells: the larger estimate
        if not p["exact"] or size(p) > MAX_CORE_HOURS:
            return
        seen.add(sha)
        out.append(dict(sha=sha, slug=slug, index=i, kind=kind, N=N, t=t, k=k, v=v, source=source, plan=p))

    for slug in sorted(os.listdir(subs)):
        d = os.path.join(subs, slug)
        note = os.path.join(d, "NOT_APPLIED.md")
        if not re.fullmatch(r"[A-Za-z0-9._-]+", slug) or not os.path.isfile(note):
            continue
        with open(note, encoding="utf-8") as f:
            text = f.read()
        if os.path.isfile(os.path.join(d, "upgrade.csv")) and "over_budget" in text:
            for i, r in enumerate(read_rows(os.path.join(d, "upgrade.csv"))):
                s = screened.get(r.get("sha256"))
                if r.get("kind") != "array" or not s:
                    continue
                sha = r["sha256"]
                source = dict(location=held[sha]) if sha in held else dict(file=files[sha]) if sha in files else None
                if source:
                    add("upgrade", slug, i, sha, [s[x] for x in "Ntkv"], source)
        if os.path.isfile(os.path.join(d, "external.csv")):
            left = {int(m) for m in re.findall(r"^claim (\d+): [^\n]*\n(?:note: [^\n]*\n)*  LEFT OUT too large", text, re.M)}
            for i, r in enumerate(read_rows(os.path.join(d, "external.csv"))):
                if i + 1 in left:
                    add("deposit", slug, i, r["sha256"].lower(), [r[x] for x in "Ntkv"], dict(location=r["location"]))
    return sorted(out, key=lambda x: (size(x["plan"]), x["sha"]))


def find(root, sha12):
    got = [x for x in items(root) if x["sha"].startswith(sha12)] if re.fullmatch(r"[0-9a-f]{12}", sha12) else []
    if len(got) != 1:
        raise SystemExit("%s is not an array waiting for its full check" % sha12)
    return got[0]


def make_plan(x, commit):
    p, a = x["plan"], budget()
    entry = dict(index=x["index"], kind="array", sha256=x["sha"], t=x["t"], v=x["v"], k=x["k"], N=x["N"], source=x["source"],
                 text=cu.plan_text_deposit(p, a) if x["kind"] == "deposit" else cu.plan_text(dict(kind="array"), p, a))
    entry.update({f: p.get(f) for f in ("method", "shards", "exact", "core_hours", "shard_hours", "threads", "memory_gb",
                                        "split", "second")})
    return dict(slug=x["slug"], kind=x["kind"], failed=None, commit=commit, long=True,
                budget=dict(runner_threads=a.runner_threads, runner_gb=a.runner_gb, max_shards=a.max_shards,
                            shard_hours=a.shard_hours, safety=a.safety),
                entries=[entry], tasks=cu.tasks_of([entry]))


def load(state, sha12):
    with open(os.path.join(state, sha12, "plan.json"), encoding="utf-8") as f:
        return json.load(f)


def finished(text, sha):
    """a part that came to a verdict on this array; one that broke off or could not get the array is run again"""
    m = cu.meta_of(text)
    return m.get("array_sha256") == sha and m.get("exit") in ("0", "1") and "error" not in m


def done(state, sha12, doc):
    d, sha = os.path.join(state, sha12, "tasks"), doc["entries"][0]["sha256"]
    out = set()
    for task in doc["tasks"]:
        path = os.path.join(d, task + ".txt")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                if finished(f.read(), sha):
                    out.add(task)
    return out


def missing(state, sha12, doc):
    have = done(state, sha12, doc)
    return [t for t in doc["tasks"] if t not in have]


def settle(root, slug):
    d = os.path.join(root, "submissions", slug)
    note = os.path.join(d, "NOT_APPLIED.md")
    want = set()
    for name in ("upgrade.csv", "external.csv", "claims.csv", "certificates.csv", "constructions.csv"):
        if os.path.isfile(os.path.join(d, name)):
            if name not in ("upgrade.csv", "external.csv"):
                return False
            want |= {r["sha256"].lower() for r in read_rows(os.path.join(d, name))}
    rows = read_rows(os.path.join(root, "table", "ca_table.csv"))
    have = {r[f] for r in rows if r["tier"] == "VERIFIED" for f in ("array_sha256", "family_sha256") if r.get(f)}
    if os.path.isfile(os.path.join(d, "external.csv")):
        have |= {r["array_sha256"] for r in rows if "from submissions/%s/external.csv" % slug in r["notes"].split("; ")}
    if not want or not want <= have or not os.path.isfile(note):
        return False
    os.remove(note)
    return True


def gh(*args):
    r = subprocess.run(["gh"] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if r.returncode:
        raise SystemExit("gh %s: %s" % (" ".join(args[:2]), r.stderr.strip()[:300]))
    return r.stdout


def fetch(repo, name, out):
    """Anyone's pull request can save an artifact of any name, so only one that long-check.yml saved on main counts."""
    found = json.loads(gh("api", "repos/%s/actions/artifacts?name=%s&per_page=100" % (repo, name)))["artifacts"]
    for x in sorted(found, key=lambda x: x["created_at"], reverse=True):
        run = x.get("workflow_run") or {}
        if (x["name"] != name or x["expired"] or run.get("head_branch") != "main"
                or not run.get("repository_id") or run["repository_id"] != run.get("head_repository_id")):
            continue
        meta = json.loads(gh("api", "repos/%s/actions/runs/%d" % (repo, run["id"])))
        if meta["path"].split("@")[0] != ".github/workflows/long-check.yml" or meta["event"] not in ("workflow_dispatch", "schedule"):
            continue
        gh("run", "download", str(run["id"]), "--repo", repo, "-n", name, "-D", out)
        return True
    return False


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("form", choices=["items", "plan", "batch", "collect", "result", "refuse", "settle", "fetch"])
    ap.add_argument("sha12", nargs="?")
    ap.add_argument("--root", default=os.path.dirname(HERE))
    ap.add_argument("--state", default="long")
    ap.add_argument("--size", type=int, default=BATCH)
    ap.add_argument("--new")
    ap.add_argument("--why")
    ap.add_argument("--repo")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.form == "items":
        for x in items(a.root):
            print("%s %s %d %.0f" % (x["sha"][:12], x["slug"], x["index"], size(x["plan"])))
        return 0
    if not a.sha12:
        ap.error("give the first 12 digits of the array's sha256")
    if a.form == "settle":
        if settle(a.root, a.sha12):
            print("settled %s" % a.sha12)
        return 0
    if a.form == "fetch":
        print("found" if fetch(a.repo, a.sha12, a.out) else "none")
        return 0
    if a.form == "refuse":
        x = find(a.root, a.sha12)
        with open(a.why, encoding="utf-8") as f:
            why = f.read()
        with open(os.path.join(a.root, "submissions", x["slug"], "NOT_APPLIED.md"), "a", encoding="utf-8") as f:
            f.write("\n%s%s\n\n```\n%s\n```\n" % (REFUSED, a.sha12, why.strip()[-6000:]))
        return 0
    d = os.path.join(a.state, a.sha12)
    if a.form == "plan":
        if not os.path.isfile(os.path.join(d, "plan.json")):
            x = find(a.root, a.sha12)
            commit = subprocess.check_output(["git", "-C", a.root, "rev-parse", "HEAD"], universal_newlines=True).strip()
            os.makedirs(os.path.join(d, "tasks"), exist_ok=True)
            with open(os.path.join(d, "plan.json"), "w", encoding="utf-8") as f:
                json.dump(make_plan(x, commit), f, indent=1)
                f.write("\n")
        doc = load(a.state, a.sha12)
        print("%s, array %d of submissions/%s: %s" % (a.sha12, doc["entries"][0]["index"] + 1, doc["slug"], doc["entries"][0]["text"]))
        return 0
    doc = load(a.state, a.sha12)
    if a.form == "batch":
        print(json.dumps(missing(a.state, a.sha12, doc)[:a.size]))
        return 0
    if a.form == "collect":
        before = done(a.state, a.sha12, doc)
        os.makedirs(os.path.join(d, "tasks"), exist_ok=True)
        for folder, _, names in os.walk(a.new or "."):
            for fn in names:
                task = fn[:-4]
                if fn.endswith(".txt") and task in doc["tasks"] and task not in before:
                    with open(os.path.join(folder, fn), encoding="utf-8") as f:
                        text = f.read()
                    if finished(text, doc["entries"][0]["sha256"]):
                        shutil.copyfile(os.path.join(folder, fn), os.path.join(d, "tasks", fn))
        left = missing(a.state, a.sha12, doc)
        print("%d %d" % (len(doc["tasks"]) - len(left) - len(before), len(left)))
        return 0
    left = missing(a.state, a.sha12, doc)
    if left:
        raise SystemExit("%d parts are left" % len(left))
    cmd = [sys.executable, os.path.join(HERE, "check_upgrades.py"), os.path.join(a.root, "submissions", doc["slug"]),
           "--results", os.path.join(d, "plan.json"), "--tasks", os.path.join(d, "tasks"), "--out", os.path.join(d, "result"),
           "--table-dir", os.path.join(a.root, "table")]
    subprocess.run(cmd, stdout=subprocess.DEVNULL)
    with open(os.path.join(d, "result", "result.json"), encoding="utf-8") as f:
        r = json.load(f)["entries"][0]
    print("%s: %s" % (r["outcome"], r["how"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
