#!/usr/bin/env python3
"""second_check_rows - run the second exact check on deposit rows entered with one checker.

Since 2026-12-24 an array enters the table as VERIFIED only when both ca_verify and ca_crosscheck pass it. The rows
of arrays kept in a deposit that entered before that were checked by ca_verify (or ca_count) alone. This program
checks such rows again with ca_crosscheck, in shards, through .github/workflows/second-check.yml, which the
maintainer starts by hand. The workflow reads the table and writes nothing to it. --record, run by the maintainer on
the results, adds a line for each verified row to table/second_checks.csv; the rows themselves are not changed.

  second_check_rows.py --plan PLAN.json --since 2026-12-20   the rows to check, and their shards
  second_check_rows.py --run PLAN.json --task u<i>-x<j> --out DIR
  second_check_rows.py --results PLAN.json --tasks DIR --out DIR
  second_check_rows.py --record results.csv --date YYYY-MM-DD --run-id N    list the verified rows in the table

--plan takes every VERIFIED row of table/ca_table.csv whose stamp begins external_array and is dated SINCE or later,
whose notes do not name ca_crosscheck and which table/second_checks.csv does not list. The shards are planned, run and merged as those of a new array
(tools/check_upgrades.py, tools/ca_shard_merge.py): each task downloads the array, and it counts only when its sha256
is the row's. --results writes results.csv, one line per row, and report.md. Outcomes: verified; failed (ca_crosscheck
finds a gap in an array of the table); incomplete (a shard did not finish, or the array could not be downloaded, which
says nothing about the array); over_budget (too large for the shards).

Exit status: 0 every row verified, 1 a row failed, 3 none failed but not all were checked.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_certificates as ck  # noqa: E402
import check_upgrades as cu  # noqa: E402

RESULT_HEADER = ["array_sha256", "t", "v", "k", "N", "outcome", "detail"]
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
RECORD = "second_checks.csv"
RECORD_HEADER = ["array_sha256", "t", "v", "k", "N", "checker", "column_sets", "date", "run"]
CHECKED = re.compile(r"^(ca_crosscheck [0-9a-f]{12}), every one of the (\d+) column sets checked, ")


def read_record(table_dir):
    """the lines of table/second_checks.csv, [] when there is none"""
    path = os.path.join(table_dir, RECORD)
    if not os.path.isfile(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        if rd.fieldnames != RECORD_HEADER:
            raise ValueError("%s: the header is not %s" % (RECORD, ",".join(RECORD_HEADER)))
        return list(rd)


def record_problems(lines, rows):
    """what is wrong with the lines of second_checks.csv, against the rows of ca_table.csv"""
    have = {(r["array_sha256"], r["t"], r["v"], r["k"], r["N"]) for r in rows if r["tier"] == "VERIFIED"}
    out, seen = [], set()
    for n, x in enumerate(lines, 2):
        key = tuple(x[c] for c in ("array_sha256", "t", "v", "k", "N"))
        if key not in have:
            out.append("%s line %d: no VERIFIED row of the table has this array and size" % (RECORD, n))
        elif x["column_sets"] != str(math.comb(int(x["k"]), int(x["t"]))):
            out.append("%s line %d: %s column sets checked, not C(%s, %s)" % (RECORD, n, x["column_sets"], x["k"], x["t"]))
        if key in seen:
            out.append("%s line %d: this array is listed twice" % (RECORD, n))
        seen.add(key)
        if not re.fullmatch(r"ca_crosscheck [0-9a-f]{12}", x["checker"] or "") or not DATE.fullmatch(x["date"] or "") \
                or not re.fullmatch(r"\d+", x["run"] or ""):
            out.append("%s line %d: checker, date or run is not in the expected form" % (RECORD, n))
    return out


def record(a):
    if not a.run_id or not a.run_id.isdigit() or not a.date or not DATE.fullmatch(a.date):
        raise SystemExit("--record needs --run-id N and --date YYYY-MM-DD")
    lines = read_record(a.table_dir)
    listed = {x["array_sha256"] for x in lines}
    with open(a.record, newline="", encoding="utf-8") as f:
        results = list(csv.DictReader(f))
    new = []
    for r in results:
        m = CHECKED.match(r["detail"])
        if r["outcome"] != "verified" or r["array_sha256"] in listed:
            continue
        if not m:
            raise SystemExit("cannot read the detail of %s: %s" % (r["array_sha256"], r["detail"]))
        new.append(dict({c: r[c] for c in ("array_sha256", "t", "v", "k", "N")}, checker=m.group(1),
                        column_sets=m.group(2), date=a.date, run=a.run_id))
    with open(os.path.join(a.table_dir, "ca_table.csv"), newline="", encoding="utf-8") as f:
        bad = record_problems(lines + new, list(csv.DictReader(f)))
    if bad:
        raise SystemExit("nothing written:\n" + "\n".join(bad))
    with open(os.path.join(a.table_dir, RECORD), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, RECORD_HEADER, lineterminator="\n")
        w.writeheader()
        w.writerows(lines + new)
    print("%d of %d results added to table/%s (%d not verified)"
          % (len(new), len(results), RECORD, sum(r["outcome"] != "verified" for r in results)))
    return 0


def select(table_dir, since):
    """the rows to check, in table order, each with the location of its array (table/EXTERNAL.csv)"""
    with open(os.path.join(table_dir, "EXTERNAL.csv"), newline="", encoding="utf-8") as f:
        where = {r["sha256"]: r["location"] for r in csv.DictReader(f)}
    done = {x["array_sha256"] for x in read_record(table_dir)}
    out = []
    with open(os.path.join(table_dir, "ca_table.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["tier"] != "VERIFIED" or not r["verify_stamp"].startswith("external_array"):
                continue
            day = DATE.search(r["verify_stamp"])
            if not day or day.group(0) < since or "ca_crosscheck" in r["notes"] or r["array_sha256"] in done:
                continue
            if r["array_sha256"] not in where:
                raise SystemExit("the array %s of CA(%s; %s, %s, %s) is not in table/EXTERNAL.csv"
                                 % (r["array_sha256"], r["N"], r["t"], r["k"], r["v"]))
            out.append(dict(index=len(out), kind="array", N=int(r["N"]), t=int(r["t"]), v=int(r["v"]), k=int(r["k"]),
                            sha256=r["array_sha256"], source=dict(location=where[r["array_sha256"]])))
    return out


def plan(a):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.since):
        raise SystemExit("--since must be a date, YYYY-MM-DD")
    entries, tasks = select(a.table_dir, a.since), []
    for p in entries:
        q = cu.second_plan(p["N"], p["t"], p["v"], p["k"], a)
        if q["exact"]:
            p["second"] = q
            tasks += ["u%d-x%d" % (p["index"], j) for j in range(q["shards"])]
    if len(tasks) > ck.MAX_TASKS:
        raise SystemExit("%d tasks, more than the %d of one run; use a later --since" % (len(tasks), ck.MAX_TASKS))
    with open(a.plan, "w", encoding="utf-8") as f:
        json.dump(dict(since=a.since, entries=entries, tasks=tasks), f, indent=1)
    hours = sum(p["second"]["core_hours"] for p in entries if p.get("second"))
    print("%d rows to check again with ca_crosscheck, %d tasks, %.1f core-hours with the safety factor; %d over the budget"
          % (len(entries), len(tasks), hours, sum(not p.get("second") for p in entries)))
    return 0


def run(a):
    with open(a.run, encoding="utf-8") as f:
        doc = json.load(f)
    with tempfile.TemporaryDirectory(prefix="second-") as tmp:
        code = cu.run_task(None, None, doc, a.task, a.out, a.threads, a.table_dir, tmp, a.local_root)
    return 0 if code in (0, 1) else code


def decide(p, texts):
    """the verdict of ca_crosscheck on a row: (outcome, detail)"""
    if not p.get("second"):
        return "over_budget", "the second check does not fit the shards"
    return cu.decide_checker(dict(p, **p["second"]), texts, [cu.meta_of(x) for x in texts], "ca_crosscheck")


def results(a):
    with open(a.results, encoding="utf-8") as f:
        doc = json.load(f)
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for p in doc["entries"]:
        outcome, how = decide(p, [x for _, x in cu.read_tasks(a.tasks, p["index"])])
        rows.append([p["sha256"], p["t"], p["v"], p["k"], p["N"], outcome, how])
    with open(os.path.join(a.out, "results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(RESULT_HEADER)
        w.writerows(rows)
    good = sum(r[5] == "verified" for r in rows)
    bad = [r for r in rows if r[5] == "failed"]
    lines = ["## Second check of deposit rows (ca_crosscheck)", "",
             "%d of %d rows entered since %s on one checker pass the second." % (good, len(rows), doc["since"]), "",
             "| array | outcome | detail |", "|---|---|---|"]
    lines += ["| CA(%d; %d, %d, %d) | %s | %s |" % (r[4], r[1], r[3], r[2], r[5], r[6].replace("|", "/")) for r in rows]
    text = "\n".join(lines) + "\n"
    with open(os.path.join(a.out, "report.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 1 if bad else 0 if good == len(rows) else 3


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    what = ap.add_mutually_exclusive_group(required=True)
    what.add_argument("--plan")
    what.add_argument("--run")
    what.add_argument("--results")
    what.add_argument("--record")
    ap.add_argument("--run-id")
    ap.add_argument("--date")
    ap.add_argument("--since", default="2026-12-20")
    ap.add_argument("--task")
    ap.add_argument("--tasks")
    ap.add_argument("--out")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--table-dir", default=os.path.join(os.path.dirname(HERE), "table"))
    ap.add_argument("--local-root", default=None, help="allow local: locations under this folder (tests)")
    # the runner, as in certificate-check.yml
    ap.add_argument("--runner-threads", type=int, default=4)
    ap.add_argument("--runner-gb", type=float, default=14)
    ap.add_argument("--max-shards", type=int, default=20)
    ap.add_argument("--shard-hours", type=float, default=5)
    a = ap.parse_args(argv)
    if a.plan:
        return plan(a)
    if a.record:
        return record(a)
    if not a.out or (a.run and not a.task) or (a.results and not a.tasks):
        ap.error("--run needs --task and --out; --results needs --tasks and --out")
    return run(a) if a.run else results(a)


if __name__ == "__main__":
    sys.exit(main())
