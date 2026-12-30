#!/usr/bin/env python3
"""Build and self-verify Wave 31 (mohamed-wave31-2026-12):
8 non-binary tau-stratified powercz-1 construction certificates across ALL FOUR strengths t = 3, 4, 5, 6
(v = 3, 4) using our generalized non-binary short-orbit permutation-group WSC solver
(Wave31NonBinGroupQuilt.cs), disjoint-row column relabeling (wave31_relabel_const.py), and
PAWS breakout-weighted tabu tau-reduction (Wave26TauQuilt.cs), saving -2,587 total rows.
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
OUT_DIR = os.path.join(ROOT, "mohamed-wave31-2026-12")
PROG_DIR = os.path.join(OUT_DIR, "programs")
GIT_EXE = r"C:\Program Files\Git\cmd\git.exe"

sys.path.insert(0, TOOLS_DIR)
import construction_cert as cc
import provenance
import check_constructions

FIELD_SPECS = {
    13: (13, 1, None),
    16: (2, 4, [1, 1, 0, 0, 1]),
    17: (17, 1, None),
    19: (19, 1, None),
    23: (23, 1, None),
    27: (3, 3, [1, 2, 0, 1]),
    31: (31, 1, None),
    32: (2, 5, [1, 0, 1, 0, 0, 1]),
}

# 8 strictly Pareto-optimal Wave 31 non-binary tau-stratified powercz-1 certificates
# (t, v, e, q, starting_table_fn, items, uses_group_wsc, group_label)
# items:
#   ("table", count, table_fn)
#   ("const_v", count)
#   ("tau", count, tauMin, src_rel, dst_name, tag_desc)
SPECS = [
    (3, 3, 4, 13, "CA_45_3_14_3.txt", [
        ("const_v", 1),
        ("tau",     7, 2, r"wave31_qa\sp_t3_v3_q13_tau2.txt", "qa_t3_v3_q13_tau2.txt", "const-pruned"),
        ("tau",     3, 3, r"wave31_qa\sp_t3_v3_q13_tau3.txt", "qa_t3_v3_q13_tau3.txt", "PAWS-pruned"),
    ], False, ""),

    (3, 3, 4, 16, "CA_51_3_16_3.txt", [
        ("const_v", 1),
        ("tau",     7, 2, r"wave31_qa\sp_t3_v3_q16_tau2.txt", "qa_t3_v3_q16_tau2.txt", "const-pruned"),
        ("tau",     3, 3, r"wave31_qa\sp_t3_v3_q16_tau3.txt", "qa_t3_v3_q16_tau3.txt", "PAWS-pruned"),
    ], False, ""),

    (3, 3, 4, 17, "CA_54_3_18_3.txt", [
        ("const_v", 1),
        ("tau",     7, 2, r"wave31_relabel\drop_seed_q17_CA_54_3_18_3.txt", "qa_t3_v3_q17_tau2.txt", "relabeled const-pruned"),
        ("tau",     3, 3, r"wave31_qa\dp2_t3_v3_q17_tau3.txt", "qa_t3_v3_q17_tau3.txt", "PAWS-pruned"),
    ], False, ""),

    (3, 4, 3, 32, "CA_128_3_32_4.txt", [
        ("const_v", 1),
        ("tau",     5, 2, r"wave31_relabel\drop_seed_q32_CA_128_3_32_4.txt", "qa_t3_v4_q32_tau2.txt", "relabeled const-pruned"),
        ("tau",     2, 3, r"wave31_qa\sp_t3_v4_q32_tau3.txt", "qa_t3_v4_q32_tau3.txt", "zero-unique pruned"),
    ], False, ""),

    (4, 3, 3, 27, "CA_297_4_27_3.txt", [
        ("const_v", 1),
        ("tau",     9, 3, r"wave31_qa\sp_t4_v3_q27_tau3.txt", "qa_t4_v3_q27_tau3.txt", "const-pruned"),
        ("tau",     2, 5, r"wave31_qa\nbg_t4_v3_q27_tau5_C6c.txt", "qa_t4_v3_q27_tau5.txt", "short-orbit 3^3:C_6 x Z_3 WSC"),
    ], True, "3^3:C_6 x Z_3"),

    (5, 3, 3, 31, "CA_1488_5_33_3.txt", [
        ("const_v", 1),
        ("tau",    13, 4, r"wave31_relabel\drop_seed_q31_CA_1488_5_33_3.txt", "qa_t5_v3_q31_tau4.txt", "relabeled const-pruned"),
        ("tau",     2, 7, r"wave31_qa\nbg_t5_v3_q31_tau7_agl5s.txt", "qa_t5_v3_q31_tau7.txt", "short-orbit AGL_5(1,31) x S_3 WSC"),
        ("tau",     2, 8, r"wave31_qa\nbg_t5_v3_q31_tau8_agl5s.txt", "qa_t5_v3_q31_tau8.txt", "short-orbit AGL_5(1,31) x S_3 WSC"),
    ], True, "AGL_5(1,31) x S_3"),

    (6, 3, 2, 19, "CA_3620_6_19_3.txt", [
        ("table",  10, "CA_3620_6_19_3.txt"),
        ("tau",     2, 11, r"wave31_qa\nbg_t6_v3_q19_tau11_agl6s.txt", "qa_t6_v3_q19_tau11.txt", "short-orbit AGL_6(1,19) x S_3 WSC"),
        ("tau",     1, 12, r"wave31_qa\nbg_t6_v3_q19_tau12_agl6s.txt", "qa_t6_v3_q19_tau12.txt", "short-orbit AGL_6(1,19) x S_3 WSC"),
    ], True, "AGL_6(1,19) x S_3"),

    (6, 3, 2, 23, "CA_4177_6_23_3.txt", [
        ("table",  12, "CA_4177_6_23_3.txt"),
        ("tau",     1, 12, r"wave31_qa\nbg_t6_v3_q23_tau12_psl7s_b.txt", "qa_t6_v3_q23_tau12.txt", "short-orbit PSL(2,7) x S_3 WSC"),
    ], True, "PSL(2,7) x S_3"),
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


def check_open_pr_collisions(summary):
    open_pts = []
    # Our open PRs (#525, #526, #531)
    for pr_id, slug in [(525, "mohamed-wave28-2026-12"), (526, "mohamed-wave29-2026-12"), (531, "mohamed-wave30-2026-12")]:
        p = os.path.join(ROOT, slug, "constructions.csv")
        if os.path.exists(p):
            for r in csv.DictReader(open(p, encoding="utf-8")):
                open_pts.append((pr_id, int(r["t"]), int(r["v"]), int(r["k"]), int(r["N"])))
    # External open PRs (#417, #528, #529, #530)
    ext_p = os.path.join(ROOT, "wave31_open_ext.json")
    if os.path.exists(ext_p):
        for r in json.load(open(ext_p, encoding="utf-8")):
            open_pts.append((r[0], r[1], r[2], r[3], r[4]))

    for t, v, e, q, k, N, ln, delta, M, cert_fn, sched in summary:
        for pr_id, ot, ov, ok, oN in open_pts:
            if (ot, ov) != (t, v):
                continue
            assert not (ok == k), f"COLLISION with PR #{pr_id}: ({t},{v},{k})"
            assert not (ok >= k and oN <= N), f"DOMINATED by PR #{pr_id}: ({t},{v},{k},{N}) vs ({ok},{oN})"
            assert not (k >= ok and N <= oN), f"DOMINATES PR #{pr_id}: ({t},{v},{k},{N}) vs ({ok},{oN})"
    print(f"[COLLISION CHECK] 0 collisions and 0 monotone dominations against {len(open_pts)} open-PR entries!")


def main():
    sync_local_tables()
    creators, valid_refs, mani_by_file, ca_by_sha, live = load_meta()

    if os.path.exists(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(PROG_DIR, exist_ok=True)

    prog_files = [
        (os.path.join(ROOT, "wave31_build_powercz.py"), "wave31_build_powercz.py"),
        (os.path.join(ROOT, "Wave31NonBinGroupQuilt.cs"), "Wave31NonBinGroupQuilt.cs"),
        (os.path.join(ROOT, "Wave26TauQuilt.cs"), "Wave26TauQuilt.cs"),
        (os.path.join(ROOT, "wave31_relabel_const.py"), "wave31_relabel_const.py"),
        (os.path.join(ROOT, "wave29_groups", "q23_PSL2_7_14_8_1_nc.grp"), "q23_PSL2_7_14_8_1_nc.grp"),
        (os.path.join(ROOT, "wave29_groups", "q27_3e3_C6_nc.grp"), "q27_3e3_C6_nc.grp"),
    ]
    for src, dst in prog_files:
        raw = open(src, "rb").read().replace(b"\r\n", b"\n")
        with open(os.path.join(PROG_DIR, dst), "wb") as f:
            f.write(raw)

    csv_rows = []
    used_starting = {}
    summary = []
    total_work = 0

    for t, v, e, q, start_fn, items, uses_group_wsc, grp_lbl in SPECS:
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

        builds_on_set = {"power-cz2012", "quilt-c2014"}
        if uses_group_wsc:
            builds_on_set.add("group-ms2005")
        else:
            builds_on_set.add("tabu-n2004")
        for tok in (crow.get("builds_on") or "").split(";"):
            tok = tok.strip()
            if tok in valid_refs:
                builds_on_set.add(tok)

        all_sps = cc.species_list(t, v)
        ingredients = {}
        ing_rows_map = {}
        row_assignments = []
        sched_parts = []
        ct = cc.comb(q, t)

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
                _, cnt, tau_min, src_rel, dst_name, tag = item
                rows = load_matrix(os.path.join(ROOT, src_rel))
                assert len(rows[0]) == q
                sha, nr = write_matrix(os.path.join(OUT_DIR, dst_name), rows)
                w = ct * nr
                assert w <= 300_000_000, f"INGREDIENT_WORK exceeded: {dst_name} w={w:,d}"
                total_work += w
                tsps = [list(sp) for sp in all_sps if cc.tau(sp) >= tau_min]
                ing_name = f"tau{tau_min}"
                ingredients[ing_name] = {
                    "file": dst_name,
                    "sha256": sha,
                    "covers": {"species": tsps},
                }
                ing_rows_map[ing_name] = rows
                row_assignments.extend([ing_name] * cnt)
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

        if uses_group_wsc:
            method_desc = f"non-binary short-orbit permutation-group WSC ({grp_lbl})"
        else:
            method_desc = "disjoint-row constant pruning + PAWS tau-stratified row reduction"
        constr_str = (
            f"powercz-1 over GF({q})^{e} (M={M}) using {start_fn} ({creator}) "
            f"with tau-stratified quilting arrays ({method_desc})"
        )
        bo_str = ";".join(sorted(builds_on_set))
        csv_rows.append({
            "t": t, "v": v, "k": k, "N": N,
            "file": cert_fn,
            "source_detail": "programs/wave31_build_powercz.py, programs/Wave31NonBinGroupQuilt.cs, programs/Wave26TauQuilt.cs, and programs/wave31_relabel_const.py",
            "construction": constr_str,
            "builds_on": bo_str,
            "credit": "Muhamat Mohamed and Antigravity",
            "notes": f"Tau-stratified powercz-1 (M={M}/{q+1}): " + "; ".join(sched_parts) + f" (beats live {ln} by {delta} rows)",
        })
        summary.append((t, v, e, q, k, N, ln, delta, M, cert_fn, "; ".join(sched_parts)))
        print(f"[BUILT] {cert_fn:26s} N={N:5d} vs live={ln:5d} ({delta:+5d}) M={M:2d}/{q+1:2d} sha={arr_sha[:12]}")

    # Internal Pareto check
    by_tv = {}
    for row in summary:
        by_tv.setdefault((row[0], row[1]), []).append((row[4], row[5]))
    for tv, pts in by_tv.items():
        pts.sort()
        for i in range(1, len(pts)):
            assert pts[i][0] > pts[i - 1][0] and pts[i][1] > pts[i - 1][1], f"Not strictly Pareto for {tv}: {pts}"

    check_open_pr_collisions(summary)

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
        "# Non-Binary Tau-Stratified Power-CZ Construction Certificates (Strengths 3, 4, 5, and 6; v = 3, 4)",
        "",
        "Contributors: Muhamat Mohamed and Antigravity",
        "AI tools used: yes",
        "",
        "## Overview",
        "",
        f"This submission contains {len(summary)} exact `powercz-1` construction certificates across all four non-binary strengths "
        f"`t = 3, 4, 5, 6` (`v = 3, 4`), improving the live covering array table by **-{tot_saved:,d} total rows** "
        f"(including `-1,428` rows on `CA(6, 529, 3)`, `-742` rows on `CA(6, 361, 3)`, `-281` rows on `CA(5, 29791, 3)`, "
        f"and `-84` rows on `CA(4, 19683, 3)`).",
        "",
        "## Construction",
        "",
        "Each certificate applies the Colbourn-Zhou power construction (`powercz-1`, Colbourn and Zhou 2012, Theorem 2.2 with Lemma 2.3) "
        "over `GF(q)^e` with a Reed-Solomon hash family of `M <= q + 1` rows. Under Lemma 2.3, each tuple species `S` of size `t` "
        "over `v` symbols must be covered in strictly more than `(e - 1) * tau(S)` family rows, where `tau(S)` is the number of unequal entry pairs "
        "in `S`. For non-binary alphabets, top-`tau` species form a small fraction of all `v^t` tuples and benefit strongly from balanced rows "
        "(e.g., species `(2,2,2)` at `t = 6, v = 3` has `tau = 12`, only `90/729 = 12.3%` of tuples, with `+32%` to `+41%` higher hit density in balanced rows; "
        "all-distinct triples `(1,1,1)` at `t = 3, v = 3` have `tau = 3`, `6/27 = 22.2%` of tuples).",
        "",
        "We build specialized `tau >= tau_min` quilting arrays `QA(N; t, q, v, tau >= tau_min)` via three complementary mechanisms:",
        "1. **Non-binary generalized short-orbit permutation-group WSC (`programs/Wave31NonBinGroupQuilt.cs`):** "
        "Extends permutation-group weighted set cover (Meagher and Stevens 2005) to non-binary alphabets over product actions `G = G_col x H_sym <= S_q x S_v`. "
        "A non-binary constraint union-find solver discovers short row orbits fixed by cyclic and 2-generator subgroups of `G`, and fast incremental-`wgain` "
        "PAWS-weighted local search solves the resulting weighted set cover over exact `(Stab(rep) x H_sym)` tuple orbits:",
        "   - `t = 6, v = 3, q = 23, tau = 12`: `PSL(2,7) x S_3` (acting on `14 + 8 + 1` points) yields a 10-orbit `QA(2736; 6, 23, 3, tau >= 12)` "
        "(saving `-1,441` rows over `CA_4177_6_23_3.txt` and staying under `INGREDIENT_WORK` alongside 12 direct `table` blocks).",
        "   - `t = 6, v = 3, q = 19`: `AGL_6(1,19) x S_3` yields `QA(2280; 6, 19, 3, tau >= 12)` (8 orbits) and `QA(3192; 6, 19, 3, tau >= 11)` (11 orbits), "
        "paired with 10 direct `table` blocks of `CA_3620_6_19_3.txt`.",
        "   - `t = 5, v = 3, q = 31`: `AGL_5(1,31) x S_3` yields `QA(1116; 5, 31, 3, tau >= 8)` (6 orbits) and `QA(1302; 5, 31, 3, tau >= 7)` (7 orbits).",
        "   - `t = 4, v = 3, q = 27`: `(3^3 : C_6) x Z_3` yields `QA(252; 4, 27, 3, tau >= 5)` (6 orbits).",
        "2. **Disjoint-row column relabeling & constant-tuple decoupling (`programs/wave31_relabel_const.py`):** "
        "When a verified non-Torres-Jimenez starting array has `v` pairwise-disjoint rows that are not literally constant (`CA_54_3_18_3.txt`, "
        "`CA_128_3_32_4.txt`, `CA_1488_5_33_3.txt`), independent per-column symbol permutations turn those `v` disjoint rows into literal constant rows "
        "`0^q, ..., (v-1)^q` without changing coverage. Decoupling them into one inline `const_v` block lets every remaining block drop all `v` constant rows.",
        "3. **Table-seeded PAWS tau-reduction (`programs/Wave26TauQuilt.cs`):** "
        "At `t = 3` (`v = 3, q = 13, 16, 17`; `v = 4, q = 32`), we prune zero-unique rows for `tau = 3` (e.g., `CA_128_3_32_4.txt` immediately drops "
        "12 zero-unique rows to `N = 116`) and apply PAWS breakout-weighted Hamming-1 tabu row reduction (Nurmela 2004).",
        "",
        "## Built from",
        "",
        "All starting arrays come from verified non-Torres-Jimenez entries of `table/arrays/` (used directly as `table` ingredients or as starting seeds "
        "for constant-row relabeling and PAWS `tau >= tau_min` reduction, as detailed per certificate in `constructions.csv`).",
        "",
        "Who made each starting array:",
    ]
    for cr, fns in sorted(by_creator.items()):
        how_lines.append(f"- {cr}: " + ", ".join(fns))

    how_lines.extend([
        "",
        "## Program",
        "",
        "All source code and group generator files are included in `programs/`:",
        "- `programs/Wave31NonBinGroupQuilt.cs`: C# 5 (.NET 4.x / Mono) non-binary generalized short-orbit permutation-group WSC solver with exhaustive verification.",
        "- `programs/Wave26TauQuilt.cs`: C# 5 (.NET 4.x / Mono) PAWS breakout-weighted Hamming-1 tabu `tau`-quilting reducer with exhaustive verification.",
        "- `programs/wave31_relabel_const.py`: Python 3 utility that finds maximum cliques of pairwise-disjoint rows and applies per-column symbol relabeling to isolate constant rows.",
        "- `programs/wave31_build_powercz.py`: Python 3 builder that assembles the 8 `powercz-1` certificates, computes exact canonical SHA-256 hashes, checks Pareto optimality and open-PR disjointness, and writes `constructions.csv` and `HOW.md`.",
        "- `programs/q23_PSL2_7_14_8_1_nc.grp` and `programs/q27_3e3_C6_nc.grp`: column-permutation generator files for `PSL(2,7)` on `14 + 8 + 1` points and `3^3 : C_6` on 27 points.",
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

    # Check HOW.md problems and file sizes/encodings
    how_txt = open(os.path.join(OUT_DIR, "HOW.md"), encoding="utf-8").read()
    hp = provenance.how_problems(how_txt, "mohamed-wave31-2026-12")
    assert not hp, f"HOW.md problems: {hp}"
    for root, _, files in os.walk(OUT_DIR):
        for fn in files:
            fp = os.path.join(root, fn)
            sz = os.path.getsize(fp)
            assert sz < 1024 * 1024, f"File >= 1 MiB: {fp} ({sz})"
            raw = open(fp, "rb").read()
            assert not raw.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM in {fp}"
            assert b"\r\n" not in raw, f"CRLF in {fp}"

    print(f"\nBuilt {len(summary)} Wave 31 certificates in {OUT_DIR} (total saved: -{tot_saved:,d} rows, total quilting work: {total_work/1e6:.1f}M).")
    print("HOW.md problems: [] | Encoding/LF/Size checks: PASS")


if __name__ == "__main__":
    main()
