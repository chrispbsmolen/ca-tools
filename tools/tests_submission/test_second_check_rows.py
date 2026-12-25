#!/usr/bin/env python3
"""tools/second_check_rows.py on a small table: which rows it takes, and what each outcome needs. An array that is not
the row's, a gap, a shard that is missing, and a deposit that cannot be read are each told apart."""
import csv
import json
import os
import random
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import check_submission as cs  # noqa: E402
import external_array as ea  # noqa: E402
import second_check_rows as sr  # noqa: E402
import test_deposit_shards as ds  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print("%s: %s" % (name, "PASS" if ok else "FAIL " + str(detail)[-900:]))
    fails += not ok


def rows_text(rows):
    return [{k: str(x) for k, x in r.items()} for r in rows]


def main():
    rng = random.Random(8)
    with tempfile.TemporaryDirectory() as d:
        root, td = os.path.join(d, "deposit"), os.path.join(d, "table")
        os.makedirs(root)
        os.makedirs(td)
        rows, listing = [], []

        def add(name, array, stamp, notes="credit: A", tier="VERIFIED", listed=True):
            path = os.path.join(root, name + ".txt")
            with open(path, "w") as f:
                f.write("".join(" ".join(map(str, r)) + "\n" for r in array))
            sha = ea.canonicalize_stream(path, 3, os.path.join(d, "c.txt"))[2]
            r = dict.fromkeys(cs.TABLE_HEADER, "")
            r.update(t=2, v=3, k=4, N=9, tier=tier, array_sha256=sha, verify_stamp=stamp, notes=notes)
            rows.append(r)
            if listed:
                e = dict.fromkeys(ea.EXTERNAL_HEADER, "")
                e.update(sha256=sha, t=2, v=3, k=4, N=9, location="local:%s.txt" % name)
                listing.append(e)
            return path
        broken = ds.oa9(rng)
        broken[0] = list(broken[1])
        new = "external_array abc 2026-12-22 github-actions"
        add("good", ds.oa9(rng), new)
        add("gap", broken, new)
        moved = add("moved", [r[::-1] for r in ds.oa9(rng)], new)
        gone = add("gone", [[(x + 1) % 3 for x in r] for r in ds.oa9(rng)], new)
        add("old", ds.oa9(rng), "external_array abc 2026-12-19 github-actions")
        add("both", ds.oa9(rng), new, "credit: A; checked exactly by ca_verify and ca_crosscheck")
        add("screened", ds.oa9(rng), new, tier="SCREENED")
        add("stored", ds.oa9(rng), "ca_verify abc 2026-12-22 github-actions", listed=False)
        shutil.copy(os.path.join(root, "good.txt"), moved)       # the deposit now holds another array
        os.remove(gone)
        for fn, hdr, rws in (("ca_table.csv", cs.TABLE_HEADER, rows), ("EXTERNAL.csv", ea.EXTERNAL_HEADER, listing)):
            with open(os.path.join(td, fn), "w", newline="") as f:
                w = csv.DictWriter(f, hdr, lineterminator="\n")
                w.writeheader()
                w.writerows(rws)
        plan, tasks, out = (os.path.join(d, x) for x in ("plan.json", "tasks", "out"))
        base = ["--table-dir", td, "--local-root", root, "--threads", "1"]
        rc = sr.main(["--plan", plan, "--since", "2026-12-20"] + base)
        doc = json.load(open(plan))
        check("the plan takes the four deposit rows since the date that had one checker",
              rc == 0 and [e["source"]["location"] for e in doc["entries"]]
              == ["local:%s.txt" % x for x in ("good", "gap", "moved", "gone")], doc)
        doc["entries"][0]["second"]["shards"] = 2
        doc["tasks"].insert(1, "u0-x1")
        json.dump(doc, open(plan, "w"))
        for task in doc["tasks"]:
            sr.main(["--run", plan, "--task", task, "--out", tasks] + base)

        def results():
            rc = sr.main(["--results", plan, "--tasks", tasks, "--out", out] + base)
            return rc, list(csv.DictReader(open(os.path.join(out, "results.csv"))))
        rc, got = results()
        check("a covering array: verified; a gap: failed; another array, or none: incomplete; exit 1",
              rc == 1 and [r["outcome"] for r in got] == ["verified", "failed", "incomplete", "incomplete"], got)
        check("the verified row says what was checked", "ca_crosscheck" in got[0]["detail"] and "all" not in got[1]["outcome"]
              and "every one of the 6 column sets" in got[0]["detail"], got[0])
        rec = ["--record", os.path.join(out, "results.csv"), "--date", "2026-12-25", "--run-id", "7"] + base
        with open(os.path.join(td, "ca_table.csv"), "rb") as f:
            before = f.read()
        check("the verified row, and only that one, is recorded", sr.main(rec) == 0 and sr.main(rec) == 0
              and [(x["array_sha256"], x["column_sets"], x["run"]) for x in sr.read_record(td)]
              == [(got[0]["array_sha256"], "6", "7")], sr.read_record(td))
        with open(os.path.join(td, "ca_table.csv"), "rb") as f:
            check("the rows of the table are not changed", f.read() == before)
        check("a recorded row is not taken again", len(sr.select(td, "2026-12-20")) == 3)
        line = sr.read_record(td)[0]
        check("a good record has no problems", sr.record_problems([line], rows_text(rows)) == [])
        for what, bad in (("another size", [dict(line, N="8")]), ("too few column sets", [dict(line, column_sets="5")]),
                          ("listed twice", [line, line]), ("another checker", [dict(line, checker="ca_verify 0123456789ab")])):
            check("record refused: %s" % what, len(sr.record_problems(bad, rows_text(rows))) == 1)
        os.remove(os.path.join(td, sr.RECORD))
        os.remove(os.path.join(tasks, "u0-x1.txt"))
        check("a missing shard: not verified", results()[1][0]["outcome"] == "incomplete")
        doc["entries"] = doc["entries"][:1]
        json.dump(doc, open(plan, "w"))
        check("nothing failed but not all checked: exit 3", results()[0] == 3)
        sr.main(["--run", plan, "--task", "u0-x1", "--out", tasks] + base)
        check("every row verified: exit 0", results()[0] == 0)
        del doc["entries"][0]["second"]
        json.dump(doc, open(plan, "w"))
        check("over the budget of the shards: not verified, exit 3", results()[0] == 3
              and results()[1][0]["outcome"] == "over_budget")
        for bad in ("yesterday", "2026-12-20; x"):
            try:
                sr.main(["--plan", plan, "--since", bad] + base)
                check("a since that is no date is refused", False)
            except SystemExit as err:
                check("a since that is no date is refused", "must be a date" in str(err))
    print("second check of rows: %s" % ("all passed" if not fails else "%d FAILED" % fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
