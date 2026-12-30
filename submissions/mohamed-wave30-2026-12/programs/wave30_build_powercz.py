#!/usr/bin/env python3
"""Build and self-verify Wave 30 (mohamed-wave30-2026-12):
9 non-binary tau-stratified powercz-1 construction certificates across t = 4, 5 (v = 3, 4, 6)
using group-orbit tau-quilting (Wave26OrbitQuilt.cs), PAWS breakout-weighted tabu reduction
(Wave26TauQuilt.cs), and constant-row decoupling (const_v), saving -2,359 total rows.
"""
import csv
import gzip
import hashlib
import itertools
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TOOLS_DIR = os.path.join(ROOT, "ca_tools_local", "tools")
TABLE_DIR = os.path.join(ROOT, "ca_tools_local", "table")
FORK_DIR = os.path.join(ROOT, "ca-tools-fork")
OUT_DIR = os.path.join(ROOT, "mohamed-wave30-2026-12")
PROG_DIR = os.path.join(OUT_DIR, "programs")
GIT_EXE = r"C:\Program Files\Git\cmd\git.exe"

sys.path.insert(0, TOOLS_DIR)
import construction_cert as cc
import provenance
import check_constructions

FIELD_SPECS = {
    23: (23, 1, None),
    25: (5, 2, [2, 0, 1]),
    27: (3, 3, [1, 2, 0, 1]),
    29: (29, 1, None),
    32: (2, 5, [1, 0, 1, 0, 0, 1]),
    37: (37, 1, None),
}

# 9 strictly Pareto-optimal Wave 30 non-binary tau-stratified powercz-1 certificates
# (t, v, e, q, starting_table_fn, items, uses_orbit)
# items:
#   ("table", count, table_fn)
#   ("const_v", count)
#   ("tau", count, tauMin, src_rel, dst_name, seeded_from_table_bool)
SPECS = [
    (4, 3, 3, 29, "CA_312_4_29_3.txt", [
        ("table", 7, "CA_312_4_29_3.txt"),
        ("tau",   2, 4, r"wave30_qa\dp_t4_v3_q29_tau4.txt", "qa_t4_v3_q29_tau4.txt", True),
        ("tau",   2, 5, r"wave30_qa\sp_t4_v3_q29_tau5.txt", "qa_t4_v3_q29_tau5.txt", True),
    ], False),

    (4, 4, 3, 27, "CA_976_4_28_4.txt", [
        ("const_v", 1),
        ("tau",    11, 3, r"wave30_qa\dp_t4_v4_q27_tau3.txt", "qa_t4_v4_q27_tau3.txt", True),
        ("tau",     2, 6, r"wave30_qa\dp_t4_v4_q27_tau6.txt", "qa_t4_v4_q27_tau6.txt", False),
    ], True),

    (4, 4, 3, 29, "CA_988_4_30_4.txt", [
        ("const_v", 1),
        ("tau",    11, 3, r"wave30_qa\dp_t4_v4_q29_tau3.txt", "qa_t4_v4_q29_tau3.txt", True),
        ("tau",     2, 6, r"wave30_qa\dp_t4_v4_q29_tau6.txt", "qa_t4_v4_q29_tau6.txt", False),
    ], True),

    (4, 4, 3, 32, "CA_1012_4_35_4.txt", [
        ("const_v", 1),
        ("tau",    11, 3, r"wave30_qa\dp_t4_v4_q32_tau3.txt", "qa_t4_v4_q32_tau3.txt", True),
        ("tau",     2, 6, r"wave30_qa\dp_t4_v4_q32_tau6.txt", "qa_t4_v4_q32_tau6.txt", True),
    ], False),

    (4, 4, 3, 37, "CA_1120_4_38_4.txt", [
        ("const_v", 1),
        ("tau",     9, 3, r"wave30_qa\dp_t4_v4_q37_tau3.txt", "qa_t4_v4_q37_tau3.txt", True),
        ("tau",     2, 5, r"wave30_qa\dp_t4_v4_q37_tau5.txt", "qa_t4_v4_q37_tau5.txt", True),
        ("tau",     2, 6, r"wave30_qa\dp_t4_v4_q37_tau6.txt", "qa_t4_v4_q37_tau6.txt", True),
    ], False),

    (4, 6, 3, 23, "CA_5034_4_23_6.txt", [
        ("const_v", 1),
        ("tau",     9, 3, r"wave30_qa\dp_t4_v6_q23_tau3.txt", "qa_t4_v6_q23_tau3.txt", True),
        ("tau",     2, 5, r"wave30_qa\dp_t4_v6_q23_tau5.txt", "qa_t4_v6_q23_tau5.txt", True),
        ("tau",     2, 6, r"wave30_qa\dp_t4_v6_q23_tau6.txt", "qa_t4_v6_q23_tau6.txt", False),
    ], True),

    (5, 3, 3, 25, "CA_978_5_25_3.txt", [
        ("table",  1, "CA_978_5_25_3.txt"),
        ("tau",   16, 4, r"wave30_qa\dp_t5_v3_q25_tau4.txt", "qa_t5_v3_q25_tau4.txt", True),
    ], False),

    (5, 3, 3, 27, "CA_1350_5_27_3.txt", [
        ("table", 9, "CA_1350_5_27_3.txt"),
        ("tau",   4, 6, r"wave30_qa\dp_t5_v3_q27_tau6.txt", "qa_t5_v3_q27_tau6.txt", True),
        ("tau",   2, 7, r"wave30_qa\dp_t5_v3_q27_tau7.txt", "qa_t5_v3_q27_tau7.txt", True),
        ("tau",   2, 8, r"wave30_qa\dp_t5_v3_q27_tau8.txt", "qa_t5_v3_q27_tau8.txt", False),
    ], True),

    (5, 3, 3, 29, "CA_1392_5_29_3.txt", [
        ("table", 9, "CA_1392_5_29_3.txt"),
        ("tau",   4, 6, r"wave30_qa\dp_t5_v3_q29_tau6.txt", "qa_t5_v3_q29_tau6.txt", True),
        ("tau",   4, 7, r"wave30_qa\dp_t5_v3_q29_tau7.txt", "qa_t5_v3_q29_tau7.txt", True),
    ], False),
]


def sync_local_tables():
    for fn in ["ca_table.csv", "derived.csv", "MANIFEST.csv"]:
        res = subprocess.run([GIT_EXE, "-C", FORK_DIR, "show", f"upstream/main:table/{fn}"], stdout=subprocess.PIPE, check=True)
        with open(os.path.join(TABLE_DIR, fn), "wb") as f:
            f.write(res.stdout)


def load_meta():
    creators = json.load(open(os.path.join(ROOT, "wave28_creators.json"), encoding="utf-8"))
    valid_refs = {r["id"] for r in csv.DictReader(open(os.path.join(TABLE_DIR, "references.csv"), encoding="utf-8"))}
    mani_by_file = {r["file"]: r for r in csv.DictReader(open(os.path.join(TABLE_DIR, "MANIFEST.csv"), encoding="utf-8"))}
    ca_by_sha = {r["array_sha256"]: r for r in csv.DictReader(open(os.path.join(TABLE_DIR, "ca_table.csv"), encoding="utf-8")) if r.get("array_sha256")}
    front = {}
    for fn in ["ca_table.csv", "derived.csv"]:
        for r in csv.DictReader(open(os.path.join(TABLE_DIR, fn), encoding="utf-8")):
            front.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))
    live = {}
    for tv, items in front.items():
        items.sort()
        suf, m = [], 10**18
        for k, N in reversed(items):
            if N < m:
                m = N
            suf.append((k, m))
        suf.reverse()
        live[tv] = suf
    return creators, valid_refs, mani_by_file, ca_by_sha, live


def live_N(live, t, v, k):
    for kk, nn in live.get((t, v), []):
        if kk >= k:
            return nn
    return None


def load_matrix(path):
    if path.endswith(".gz"):
        raw = gzip.decompress(open(path, "rb").read()).decode("ascii")
    else:
        raw = open(path, encoding="ascii").read()
    return [[int(x) for x in ln.split()] for ln in raw.splitlines() if ln.strip()]


def write_matrix(path, rows):
    raw = "".join(" ".join(str(x) for x in r) + "\n" for r in rows).encode("ascii")
    with open(path, "wb") as f:
        f.write(raw)
    return hashlib.sha256(raw).hexdigest(), len(rows)


def compute_expected_sha(t, v, e, q, frows_spec, ing_rows_map):
    p, m, mod = FIELD_SPECS[q]
    F = cc.Field(p, m, [0, 1] if m == 1 else mod)
    add, mul = F.add, F.mul

    H = []
    for r in frows_spec:
        x = q if r["point"] == "inf" else r["point"]
        vals = []
        for coeffs in itertools.product(range(q), repeat=e):
            if x == q:
                vals.append(coeffs[e - 1])
            else:
                acc = 0
                for cj in reversed(coeffs):
                    acc = add[mul[acc][x]][cj]
                vals.append(acc)
        H.append(vals)

    h = hashlib.sha256()
    total_N = 0
    k = q ** e
    for i, r in enumerate(frows_spec):
        Hi = H[i]
        ing_rows = ing_rows_map[r["ingredient"]]
        chunks = []
        for row in ing_rows:
            chunks.append((" ".join(str(row[s]) for s in Hi) + "\n").encode("ascii"))
        h.update(b"".join(chunks))
        total_N += len(ing_rows)
    return total_N, k, h.hexdigest()


def main():
    sync_local_tables()
    creators, valid_refs, mani_by_file, ca_by_sha, live = load_meta()

    if os.path.exists(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(PROG_DIR, exist_ok=True)

    for prog_name in ["wave30_build_powercz.py", "Wave26OrbitQuilt.cs", "Wave26TauQuilt.cs"]:
        src = os.path.join(ROOT, prog_name)
        raw = open(src, "rb").read().replace(b"\r\n", b"\n")
        with open(os.path.join(PROG_DIR, prog_name), "wb") as f:
            f.write(raw)

    csv_rows = []
    used_starting = {}
    summary = []

    for t, v, e, q, start_fn, items, uses_orbit in SPECS:
        k = q ** e
        p, m, mod = FIELD_SPECS[q]
        field_obj = {"q": q, "p": p, "m": m}
        if m > 1:
            field_obj["modulus"] = mod

        # Verify Rule 6 & starting-array creator
        msrc = check_constructions.manifest_source(start_fn) or ""
        assert not provenance.TJ_DATA.search(msrc), f"Rule 6 violation: {start_fn}"
        mrow = mani_by_file[start_fn]
        start_sha = mrow["sha256"]
        crow = ca_by_sha[start_sha]
        assert not provenance.TJ_DATA.search(crow.get("source_detail", "") or ""), f"Rule 6 detail: {start_fn}"
        creator = creators.get(start_fn)
        assert creator and creator != "Unknown", f"Missing creator for {start_fn}"
        used_starting[start_fn] = creator

        builds_on_set = {"power-cz2012", "quilt-c2014", "tabu-n2004"}
        if uses_orbit:
            builds_on_set.add("group-ms2005")
        for tok in (crow.get("builds_on") or "").split(";"):
            tok = tok.strip()
            if tok in valid_refs:
                builds_on_set.add(tok)

        all_sps = cc.species_list(t, v)
        ingredients = {}
        ing_rows_map = {}
        row_assignments = []
        sched_parts = []

        for item in items:
            kind = item[0]
            if kind == "table":
                _, cnt, fn = item
                tpath = os.path.join(TABLE_DIR, "arrays", fn)
                if not os.path.exists(tpath):
                    tpath += ".gz"
                trows = load_matrix(tpath)
                assert len(trows) == int(mrow["N"]) and len(trows[0]) == q
                ingredients["full"] = {"table": start_sha, "covers": {"all": True}}
                ing_rows_map["full"] = trows
                row_assignments.extend(["full"] * cnt)
                sched_parts.append(f"{cnt}x table {fn} (N={len(trows)})")

            elif kind == "const_v":
                _, cnt = item
                crows = [[s] * q for s in range(v)]
                csps = [[t if j == s else 0 for j in range(v)] for s in range(v)]
                ingredients["const_v"] = {"rows": crows, "covers": {"species": csps}}
                ing_rows_map["const_v"] = crows
                row_assignments.extend(["const_v"] * cnt)
                sched_parts.append(f"{cnt}x const_{v} (N={v}, tau=0)")

            elif kind == "tau":
                _, cnt, tau_min, src_rel, dst_name, from_seed = item
                rows = load_matrix(os.path.join(ROOT, src_rel))
                assert len(rows[0]) == q
                sha, nr = write_matrix(os.path.join(OUT_DIR, dst_name), rows)
                tsps = [list(sp) for sp in all_sps if cc.tau(sp) >= tau_min]
                ing_name = f"tau{tau_min}"
                ingredients[ing_name] = {
                    "file": dst_name,
                    "sha256": sha,
                    "covers": {"species": tsps},
                }
                ing_rows_map[ing_name] = rows
                row_assignments.extend([ing_name] * cnt)
                tag = "PAWS-pruned" if from_seed else "orbit+PAWS"
                sched_parts.append(f"{cnt}x tau>={tau_min} ({tag}, N={nr})")

        M = len(row_assignments)
        assert M <= q + 1
        points = list(range(q)) + ["inf"]
        frows = [{"point": points[i], "ingredient": row_assignments[i]} for i in range(M)]

        N, k_chk, arr_sha = compute_expected_sha(t, v, e, q, frows, ing_rows_map)
        assert k_chk == k and N * k <= 10**9
        ln = live_N(live, t, v, k)
        assert ln is None or N < ln, f"Does not beat live: CA({N}; {t}, {k}, {v}) vs live {ln}"
        delta = N - ln if ln is not None else -999999

        cert_fn = f"CA_{N}_{t}_{k}_{v}.cert.json"
        cert_obj = {
            "format": "construction-cert-1",
            "construction": "powercz-1",
            "t": t,
            "v": v,
            "e": e,
            "field": field_obj,
            "family": {"type": "reed-solomon", "rows": frows},
            "ingredients": ingredients,
            "expected": {"N": N, "k": k, "array_sha256": arr_sha},
            "notes": (
                f"Tau-stratified non-binary powercz-1 over GF({q})^{e} (M={M} RS rows): "
                + "; ".join(sched_parts)
                + f". Starting array: {start_fn} ({creator})."
            ),
        }
        with open(os.path.join(OUT_DIR, cert_fn), "wb") as f:
            f.write((json.dumps(cert_obj, indent=2) + "\n").encode("utf-8"))

        method_desc = "group-orbit tau-quilting + PAWS tabu reduction" if uses_orbit else "PAWS tau-stratified row reduction"
        constr_str = (
            f"powercz-1 over GF({q})^{e} (M={M}) using {start_fn} ({creator}) "
            f"with tau-stratified quilting arrays ({method_desc})"
        )
        bo_str = ";".join(sorted(builds_on_set))
        csv_rows.append({
            "t": t, "v": v, "k": k, "N": N,
            "file": cert_fn,
            "source_detail": "programs/wave30_build_powercz.py, programs/Wave26OrbitQuilt.cs, and programs/Wave26TauQuilt.cs",
            "construction": constr_str,
            "builds_on": bo_str,
            "credit": "Muhamat Mohamed and Antigravity",
            "notes": f"Tau-stratified powercz-1 (M={M}/{q+1}): " + "; ".join(sched_parts) + f" (beats live {ln} by {delta} rows)",
        })
        summary.append((t, v, e, q, k, N, ln, delta, M, cert_fn, "; ".join(sched_parts)))
        print(f"[BUILT] {cert_fn:26s} N={N:5d} vs live={ln:5d} ({delta:+5d}) M={M:2d}/{q+1:2d} sha={arr_sha[:12]}")

    cols = ["t", "v", "k", "N", "file", "source_detail", "construction", "builds_on", "credit", "notes"]
    with open(os.path.join(OUT_DIR, "constructions.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(csv_rows)

    tot_saved = sum(-d for _, _, _, _, _, _, _, d, _, _, _ in summary)
    by_creator = {}
    for fn, cr in sorted(used_starting.items()):
        by_creator.setdefault(cr, []).append(fn)

    how_lines = [
        "# Non-Binary Tau-Stratified Power-CZ Construction Certificates (Strengths 4 and 5; v = 3, 4, 6)",
        "",
        "Contributors: Muhamat Mohamed and Antigravity",
        "AI tools used: yes",
        "",
        "## Overview",
        "",
        f"This submission contains {len(summary)} exact `powercz-1` construction certificates across non-binary alphabets "
        f"(`t = 4, 5`; `v = 3, 4, 6`), improving the live covering array table by **-{tot_saved:,d} total rows** "
        f"(including `-972` rows on `CA(4, 12167, 6)`, `-366` rows on `CA(4, 24389, 4)`, `-359` rows on `CA(5, 24389, 3)`, "
        f"`-280` rows on `CA(4, 32768, 4)`, and `-257` rows on `CA(5, 19683, 3)`).",
        "",
        "## Construction",
        "",
        "Each certificate applies the Colbourn-Zhou power construction (`powercz-1`, Colbourn and Zhou 2012, Theorem 2.2 with Lemma 2.3) "
        "over `GF(q)^3` (`e = 3`) with a Reed-Solomon hash family of `M <= q + 1` rows. Under Lemma 2.3, each tuple species `S` of size `t` "
        "over `v` symbols must be covered in strictly more than `2 * tau(S)` family rows, where `tau(S)` is the number of unequal entry pairs "
        "in `S`. For non-binary alphabets, top-`tau` species form a small fraction of all `v^t` tuples (e.g., all-distinct 4-tuples `tau = 6` "
        "are only `9.4%` of tuples at `t = 4, v = 4` and `27.8%` at `t = 4, v = 6`; `tau = 8` is `37.0%` at `t = 5, v = 3`).",
        "",
        "We build specialized `tau >= tau_min` quilting arrays `QA(N; t, q, v, tau >= tau_min)` via three complementary mechanisms:",
        "1. **Constant-tuple decoupling (`const_v`):** Whenever `M_top + 1 <= q + 1`, an inline `v`-row constant block (`0^q, ..., (v-1)^q`) "
        "covers all `tau = 0` species, allowing the remaining blocks to drop constant rows and target `tau >= 3` or higher.",
        "2. **Group-orbit tau-quilting + PAWS polish (`programs/Wave26OrbitQuilt.cs` + `programs/Wave26TauQuilt.cs`):** "
        "On `t = 4, v = 4` (`q = 27, 29`, `tau = 6`), `t = 4, v = 6` (`q = 23`, `tau = 6`), and `t = 5, v = 3` (`q = 27`, `tau = 8`), "
        "the top-`tau` blocks are built completely from scratch using `Z_q x Z_v` group-orbit set cover with targeted greedy tail (Meagher and Stevens 2005) "
        "followed by PAWS breakout-weighted Hamming-1 tabu row reduction (Nurmela 2004).",
        "3. **Table-seeded PAWS tau-reduction (`programs/Wave26TauQuilt.cs`):** "
        "For intermediate `tau` tiers (and `t = 4, v = 4, q = 32, 37` / `t = 5, v = 3, q = 29` top tiers), we start from verified non-Torres-Jimenez "
        "table covering arrays (truncating to `q` columns when `k > q`), prune zero-unique rows for `tau >= tau_min` (for example, `CA_1392_5_29_3.txt` "
        "immediately drops 87 zero-unique rows for `tau >= 7`), and apply PAWS breakout-weighted Hamming-1 tabu row reduction.",
        "",
        "## Built from",
        "",
        "All starting arrays come from verified non-Torres-Jimenez entries of `table/arrays/` (used directly as `table` ingredients or as starting seeds "
        "for PAWS `tau >= tau_min` reduction, as detailed per certificate in `constructions.csv`).",
        "",
        "Who made each starting array:",
    ]
    for cr, fns in sorted(by_creator.items()):
        how_lines.append(f"- {cr}: " + ", ".join(fns))

    how_lines.extend([
        "",
        "## Program",
        "",
        "All source code is included in `programs/`:",
        "- `programs/Wave26OrbitQuilt.cs`: C# 5 (.NET 4.x / Mono) group-orbit + targeted-tail `tau`-quilting solver with exhaustive verification.",
        "- `programs/Wave26TauQuilt.cs`: C# 5 (.NET 4.x / Mono) PAWS breakout-weighted Hamming-1 tabu `tau`-quilting reducer with exhaustive verification.",
        "- `programs/wave30_build_powercz.py`: Python 3 builder that assembles the 9 `powercz-1` certificates, computes exact canonical SHA-256 hashes, and writes `constructions.csv` and `HOW.md`.",
        "",
        "Every certificate and every quilting-array ingredient is independently verified from scratch by `tools/check_constructions.py`.",
        "",
        "## Summary of New Records",
        "",
        "| Certificate | t | v | k | New N | Previous Live N | Delta | Family M/(q+1) | Schedule |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ])
    for t, v, e, q, k, N, ln, delta, M, cert_fn, sched in summary:
        how_lines.append(f"| `{cert_fn}` | {t} | {v} | {k:,d} | {N:,d} | {ln:,d} | {delta:+d} | {M}/{q+1} | {sched} |")
    how_lines.append("")

    with open(os.path.join(OUT_DIR, "HOW.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(how_lines))

    print(f"\nBuilt {len(summary)} Wave 30 certificates in {OUT_DIR} (total saved: -{tot_saved:,d} rows).")


if __name__ == "__main__":
    main()
