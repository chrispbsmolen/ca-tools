#!/usr/bin/env python3
"""
Wave 16 Construction Certificate Generator (prefix-truncated Bose/MOLS leaves + smart 2f/3f/4f product-ctj-1).

Discovers and builds Pareto-optimal `product-ctj-1` covering-array certificates across 13 alphabets
(v = 5, 6, 7, 8, 9, 10, 12, 13, 15, 16, 17, 18, 22), leveraging:
  1. Prefix column truncation (`"columns": q` / `k-1`) on stored Bose & MOLS OAs to unlock full
     `d = v` parallel classes of mutually disjoint rows (up to -48 rows saved on v = 13).
  2. Exact disjoint-row preservation (`d_out = max(d1 - s1, d2 - s2)`) through inner product nodes
     for 3-factor `A x (B x C)` and 4-factor balanced `(A x B) x (C x D)` / chain `A x (B x (C x D))` trees.
  3. Strict zero-collision & zero-domination filtering against all open PRs (#452..#460).

Verifies every certificate with the official `tools/construction_cert.py` and packages
`mohamed-wave16-2026-12/` for `tools/check_constructions.py --light`.
"""

import csv
import gzip
import hashlib
import json
import os
import shutil
import sys
import urllib.request

BASE_URL = "https://raw.githubusercontent.com/chrispbsmolen/ca-tools/main/"
LOCAL_REPO = os.path.abspath("ca_tools_local")
LOCAL_TABLE = os.path.join(LOCAL_REPO, "table")
SUB_SLUG = "mohamed-wave16-2026-12"
SUB_DIR = os.path.abspath(SUB_SLUG)

sys.path.insert(0, os.path.join(LOCAL_REPO, "tools"))
import construction_cert as cc


def ensure_ingredient(gref):
    dst = os.path.join(LOCAL_REPO, gref.replace("/", os.sep))
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return dst
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    bn = os.path.basename(gref)
    for cache_dir in [
        "wave15_seeds", "wave15b_seeds", "wave15c_seeds",
        "wave12_prod_seeds", "wave11_prod_seeds",
        "mohamed-t2-2026-12", "mohamed-products-2026-12",
        "mohamed-wave7-2026-12", "mohamed-wave8-2026-12",
        "mohamed-wave9-2026-12", "mohamed-wave10-2026-12",
        "mohamed-wave11-2026-12",
    ]:
        cand = os.path.join(cache_dir, bn)
        if os.path.exists(cand) and os.path.getsize(cand) > 0:
            shutil.copyfile(cand, dst)
            return dst
    urllib.request.urlretrieve(BASE_URL + gref, dst)
    return dst


def load_ca_clean(path, v):
    op = gzip.open if path.endswith(".gz") else open
    rows = []
    with op(path, "rt", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            toks = s.split()
            row = []
            for tok in toks:
                if not tok.isdigit():
                    return None
                val = int(tok)
                if val < 0 or val >= v:
                    return None
                row.append(val)
            rows.append(row)
    return rows


def find_disjoint_clique(rows, v, target_size, col_cap=None):
    if target_size <= 0:
        return []
    if target_size == 1:
        return [0]
    N = len(rows)
    k = col_cap if col_cap is not None else len(rows[0])
    # Fast exact bitmask adjacency on first k columns
    if k <= 1500:
        masks = [[0] * v for _ in range(N)]
        for r in range(N):
            rm = masks[r]
            row = rows[r]
            for c in range(k):
                rm[row[c]] |= (1 << c)
        adj = [0] * N
        for r1 in range(N):
            m1 = masks[r1]
            for r2 in range(r1 + 1, N):
                m2 = masks[r2]
                cm = 0
                for s in range(v):
                    cm |= (m1[s] & m2[s])
                    if cm:
                        break
                if cm == 0:
                    adj[r1] |= (1 << r2)
                    adj[r2] |= (1 << r1)
    else:
        adj = [0] * N
        for r1 in range(N):
            a = rows[r1]
            for r2 in range(r1 + 1, N):
                b = rows[r2]
                ok = True
                for c in range(k):
                    if a[c] == b[c]:
                        ok = False
                        break
                if ok:
                    adj[r1] |= (1 << r2)
                    adj[r2] |= (1 << r1)

    best = []
    steps = [0]

    def bk(R, P):
        nonlocal best
        steps[0] += 1
        if steps[0] > 250000:
            return
        if len(R) > len(best):
            best = list(R)
            if len(best) >= target_size:
                return
        if len(R) + P.bit_count() < target_size:
            return
        pp = P
        while pp:
            lsb = pp & -pp
            u = lsb.bit_length() - 1
            pp ^= lsb
            P ^= lsb
            bk(R + [u], P & adj[u])
            if len(best) >= target_size or steps[0] > 250000:
                return

    active = 0
    for r in range(N):
        if adj[r].bit_count() >= target_size - 1:
            active |= (1 << r)
    bk([], active)
    return sorted(best[:target_size]) if len(best) >= target_size else sorted(best)


def normalize_builds_on(builds_list):
    out = ["pca-ct2013", "product-cmmssy2006"]
    seen = set(out)
    for bstr in builds_list:
        for tok in (bstr or "").split(";"):
            tok = tok.strip()
            if not tok:
                continue
            if tok.startswith("new http"):
                tok = "from " + tok[4:]
            if tok not in seen:
                seen.add(tok)
                out.append(tok)
    return ";".join(out)


def main():
    with open(os.path.join(LOCAL_TABLE, "ca_frame.csv"), newline="", encoding="utf-8") as f:
        frame = list(csv.DictReader(f))
    with open(os.path.join(LOCAL_TABLE, "ca_table.csv"), newline="", encoding="utf-8") as f:
        tab = list(csv.DictReader(f))
    derived = {}
    with open(os.path.join(LOCAL_TABLE, "derived.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            derived.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))

    # Load ALL open PRs (#452, #453, #454..458, #459, #460)
    open_all = {}
    with open("open_smolen_454_458.json", encoding="utf-8") as f:
        for tv, items in json.load(f).items():
            t, v = map(int, tv.split(","))
            if t == 2:
                for N, k, pr in items:
                    open_all.setdefault(v, []).append((N, k, pr))
    for pr, cf in [
        (452, "mohamed-wave12-2026-12/claims.csv"),
        (453, "mohamed-wave13-2026-12/constructions.csv"),
        (459, "mohamed-wave14-2026-12/constructions.csv"),
        (460, "mohamed-wave15-2026-12/claims.csv"),
    ]:
        with open(cf, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if int(r["t"]) == 2:
                    open_all.setdefault(int(r["v"]), []).append((int(r["N"]), int(r["k"]), pr))

    def conflicts_open(v, N, k):
        for oN, ok, _ in open_all.get(v, []):
            if oN == N or (oN <= N and ok >= k) or (N <= oN and k >= ok):
                return True
        return False

    tab_all = {}
    ver_by_key = {}
    for r in tab:
        t, v, k, N = int(r["t"]), int(r["v"]), int(r["k"]), int(r["N"])
        tab_all.setdefault((t, v), []).append((k, N))
        sh = (r.get("array_sha256") or "").strip().lower()
        if r.get("tier") == "VERIFIED" and sh:
            ver_by_key[(t, v, k, N)] = (sh, r.get("notes") or "", r.get("builds_on") or "")

    live_front = {}
    for v in range(3, 26):
        pts = tab_all.get((2, v), []) + derived.get((2, v), [])
        if not pts:
            continue
        best_at_N = {}
        for kk, nn in pts:
            if kk > best_at_N.get(nn, 0):
                best_at_N[nn] = kk
        fr, mk = [], 0
        for nn in sorted(best_at_N):
            if best_at_N[nn] > mk:
                mk = best_at_N[nn]
                fr.append((nn, mk))
        live_front[v] = fr

    def best_N_live(v, k):
        for nn, mk in live_front.get(v, []):
            if mk >= k:
                return nn
        return None

    # Compute prefix cliques for all OA(v^2; 2, k, v)
    extra_pref = {}
    for r in frame:
        t, v, k, N = int(r["t"]), int(r["v"]), int(r["k"]), int(r["N"])
        gref = (r.get("get_ref") or "").strip()
        if t != 2 or N != v * v or "table/arrays/" not in gref:
            continue
        dst = ensure_ingredient(gref)
        rows = load_ca_clean(dst, v)
        if not rows:
            continue
        for kp in (k - 1, k - 2):
            if kp < 2:
                continue
            clq = find_disjoint_clique(rows, v, v, col_cap=kp)
            if len(clq) >= 2:
                extra_pref[(v, gref)] = (kp, len(clq), clq)
                if len(clq) == v:
                    break

    bad_dc = {
        "table/arrays/CA_65_2_221_5.txt",
        "table/arrays/CA_104_2_34_8.txt",
        "table/arrays/CA_106_2_35_8.txt",
        "table/arrays/CA_291_2_104_12.txt",
        "table/arrays/CA_337_2_238_12.txt",
    }

    stored_t2 = {}
    for r in frame:
        t, v, k, N = int(r["t"]), int(r["v"]), int(r["k"]), int(r["N"])
        if t != 2:
            continue
        gref = (r.get("get_ref") or "").strip()
        if "table/arrays/" not in gref or gref in bad_dc:
            continue
        cr_s = (r.get("constant_rows") or "").strip()
        cr = int(cr_s) if cr_s.isdigit() else 1
        info = ver_by_key.get((t, v, k, N))
        if not info:
            continue
        sh, notes, builds = info
        if "don't-care" in notes.lower() or "wildcard" in notes.lower():
            continue
        # Node dict for leaf
        leaf = {"kind": "leaf", "N": N, "k": k, "d": cr, "sha": sh, "gref": gref, "builds": builds, "col_cap": None}
        stored_t2.setdefault(v, []).append(leaf)
        if (v, gref) in extra_pref:
            kp, dp, _ = extra_pref[(v, gref)]
            if dp > cr:
                stored_t2[v].append({
                    "kind": "leaf", "N": N, "k": kp, "d": dp, "sha": sh,
                    "gref": gref, "builds": builds, "col_cap": kp,
                })

    MAX_INNER = 45_000_000
    MAX_OUTER = 160_000_000
    MAX_K = 100_000

    all_pareto = {}
    for v in sorted(stored_t2):
        # Deduplicate & Pareto-filter leaves in (N, -d, -k)
        leaf_best = {}
        for lf in stored_t2[v]:
            key = (lf["N"], lf["d"])
            if lf["k"] > leaf_best.get(key, {"k": 0})["k"]:
                leaf_best[key] = lf
        leaves = []
        for (N, d), lf in leaf_best.items():
            k = lf["k"]
            if any(N2 <= N and d2 >= d and lf2["k"] >= k and (N2, d2, lf2["k"]) != (N, d, k)
                   for (N2, d2), lf2 in leaf_best.items()):
                continue
            leaves.append(lf)
        leaves.sort(key=lambda x: (x["N"], x["k"]))

        best_rec = {}

        def make_node(n1, n2, a1, a2, tag):
            N = n1["N"] + n2["N"] - a1 - a2
            k = n1["k"] * n2["k"]
            d_out = max(1, n1["d"] - a1, n2["d"] - a2)
            return {
                "kind": "prod", "tag": tag, "N": N, "k": k, "d": d_out,
                "first": n1, "second": n2, "a1": a1, "a2": a2,
            }

        def consider_top(n1, n2, tag):
            k = n1["k"] * n2["k"]
            if k > MAX_K:
                return
            s_max = min(v, n1["d"] + n2["d"])
            a1 = min(n1["d"], s_max)
            a2 = s_max - a1
            N = n1["N"] + n2["N"] - s_max
            if N * k > MAX_OUTER:
                return
            live = best_N_live(v, k)
            if live is None or N >= live:
                return
            if conflicts_open(v, N, k):
                return
            if k > best_rec.get(N, {"k": 0})["k"]:
                best_rec[N] = {
                    "v": v, "N": N, "k": k, "live": live, "beat": live - N,
                    "entries": N * k, "tag": tag,
                    "tree": make_node(n1, n2, a1, a2, tag),
                }

        # 1. 2-factor top & inner
        inner2_map = {}
        for i in range(len(leaves)):
            l1 = leaves[i]
            for j in range(i, len(leaves)):
                l2 = leaves[j]
                k = l1["k"] * l2["k"]
                if k > MAX_K:
                    continue
                consider_top(l1, l2, "2f")
                s_max = min(v, l1["d"] + l2["d"])
                opts = {(0, min(v, l2["d"])), (min(v, l1["d"]), 0)}
                if l1["d"] >= l2["d"]:
                    s2c = min(l2["d"], s_max); opts.add((s_max - s2c, s2c))
                else:
                    s1c = min(l1["d"], s_max); opts.add((s1c, s_max - s1c))
                for a1, a2 in opts:
                    nd = make_node(l1, l2, a1, a2, "2f")
                    if nd["N"] * nd["k"] > MAX_INNER:
                        continue
                    key = (nd["N"], nd["d"])
                    if nd["k"] > inner2_map.get(key, {"k": 0})["k"]:
                        inner2_map[key] = nd

        inner2 = []
        for (N, d), nd in inner2_map.items():
            k = nd["k"]
            if any(N2 <= N and d2 >= d and nd2["k"] >= k and (N2, d2, nd2["k"]) != (N, d, k)
                   for (N2, d2), nd2 in inner2_map.items()):
                continue
            inner2.append(nd)
        inner2.sort(key=lambda x: (x["N"], x["k"]))

        # 2. Smart 3-factor A x (B x C)
        for l1 in leaves:
            for p2 in inner2:
                consider_top(l1, p2, "3f")

        # 3. 4-factor balanced (A x B) x (C x D)
        for i in range(len(inner2)):
            for j in range(i, len(inner2)):
                consider_top(inner2[i], inner2[j], "4f")

        # Pareto filter per v
        mk = 0
        plist = []
        for N in sorted(best_rec):
            rec = best_rec[N]
            if rec["k"] > mk:
                mk = rec["k"]
                plist.append(rec)
        if plist:
            all_pareto[v] = plist

    # Select high-impact batch (~75 certs, total N*k <= 2.3B so CI verify finishes fast!)
    # Prioritize: ALL 4f, ALL 3f, ALL top-beat records across every alphabet v!
    per_v_cap = {
        5: 3, 6: 1, 7: 8, 8: 8, 9: 8, 10: 8, 12: 8, 13: 15, 15: 1, 16: 8, 17: 1, 18: 4, 22: 2,
    }
    selected = []
    for v, plist in sorted(all_pareto.items()):
        cap = per_v_cap.get(v, 5)
        # Always include 4f and 3f records, plus highest-beat 2f records (breaking ties by smaller entries)
        must = [r for r in plist if r["tag"] in ("4f", "3f")]
        rest = [r for r in plist if r["tag"] == "2f"]
        rest.sort(key=lambda r: (-r["beat"], r["entries"]))
        chosen = must + rest[:max(0, cap - len(must))]
        chosen.sort(key=lambda r: r["N"])
        selected.extend(chosen)

    # Cap total entries <= 2.35B if needed (dropping largest-entry lowest-beat 2f first)
    while sum(r["entries"] for r in selected) > 2_350_000_000:
        drop = max((r for r in selected if r["tag"] == "2f"), key=lambda r: (r["entries"] / max(1, r["beat"]), r["entries"]))
        selected.remove(drop)

    selected.sort(key=lambda r: (r["v"], r["N"]))
    print(f"Selected {len(selected)} Pareto-optimal certificates across {len(set(r['v'] for r in selected))} alphabets "
          f"(total entries = {sum(r['entries'] for r in selected)/1e9:.2f}B)!")

    # Clean & prepare submission folder
    if os.path.exists(SUB_DIR):
        shutil.rmtree(SUB_DIR)
    os.makedirs(os.path.join(SUB_DIR, "programs"), exist_ok=True)
    shutil.copyfile(os.path.abspath(__file__), os.path.join(SUB_DIR, "programs", "wave16_build_certs.py"))

    # Cache loaded leaf matrices & cliques
    leaf_cache = {}  # (gref, v, col_cap, d) -> (rows, clique)

    def get_leaf_clique(lf, v):
        key = (lf["gref"], v, lf["col_cap"], lf["d"])
        if key not in leaf_cache:
            dst = ensure_ingredient(lf["gref"])
            rows = load_ca_clean(dst, v)
            if rows is None:
                raise ValueError(f"Don't-care found in {lf['gref']}!")
            clq = find_disjoint_clique(rows, v, lf["d"], col_cap=lf["col_cap"])
            if len(clq) < lf["d"]:
                raise ValueError(f"Clique {len(clq)} < {lf['d']} for {lf['gref']} col_cap={lf['col_cap']}")
            leaf_cache[key] = clq
        return leaf_cache[key]

    def build_cert_node(nd, v, is_top=False):
        """Returns (json_obj, kept_disjoint_rows_in_this_node, list_of_leaf_dicts)."""
        if nd["kind"] == "leaf":
            clq = get_leaf_clique(nd, v)
            obj = {"table": nd["sha"]}
            if nd["col_cap"] is not None:
                obj["columns"] = nd["col_cap"]
            return obj, clq, [nd]
        o1, clq1, lfs1 = build_cert_node(nd["first"], v, is_top=False)
        o2, clq2, lfs2 = build_cert_node(nd["second"], v, is_top=False)
        a1, a2 = nd["a1"], nd["a2"]
        S = sorted(clq1[:a1])
        T = sorted(clq2[:a2])
        assert len(S) == a1 and len(T) == a2 and a1 + a2 <= v

        # Compute surviving disjoint row indices in this product node
        n1_kept = nd["first"]["N"] - len(S)
        rem1 = [r - sum(1 for s in S if s < r) for r in clq1[a1:]]
        rem2 = [n1_kept + r - sum(1 for t in T if t < r) for r in clq2[a2:]]
        kept_clq = rem1 if len(rem1) >= len(rem2) else rem2
        if not kept_clq:
            kept_clq = [0]

        if is_top:
            return {"first": o1, "second": o2, "constant": [S, T]}, kept_clq, lfs1 + lfs2
        else:
            return {
                "product": {"first": o1, "second": o2, "constant": [S, T]},
                "N": nd["N"],
                "k": nd["k"],
            }, kept_clq, lfs1 + lfs2

    def fmt_tree(nd):
        if nd["kind"] == "leaf":
            bn = os.path.basename(nd["gref"])
            return f"{bn}[:{nd['col_cap']}]" if nd["col_cap"] is not None else bn
        return f"({fmt_tree(nd['first'])} x {fmt_tree(nd['second'])})"

    # Build, compute exact sha256 via official assemble_ctj, and verify EVERY cert with cc.run()!
    csv_rows = []
    how_rows = []
    built_ok = 0
    for idx, rec in enumerate(selected, 1):
        v, N, k = rec["v"], rec["N"], rec["k"]
        cert_name = f"CA_{N}_2_{k}_{v}.cert.json"
        cert_path = os.path.join(SUB_DIR, cert_name)
        try:
            top_fields, _, leaves_used = build_cert_node(rec["tree"], v, is_top=True)
        except Exception as e:
            print(f"  SKIP {cert_name}: {e}")
            continue

        tree_str = fmt_tree(rec["tree"])
        cert = {
            "format": "construction-cert-1",
            "construction": "product-ctj-1",
            "t": 2,
            "v": v,
            "first": top_fields["first"],
            "second": top_fields["second"],
            "constant": top_fields["constant"],
            "expected": {"N": N, "k": k, "array_sha256": "0" * 64},
            "notes": f"Wave 16 {rec['tag']} product-ctj-1: {tree_str}; saves -{rec['beat']} rows vs live N={rec['live']}.",
        }
        # Write placeholder, load & assemble via official construction_cert to compute exact canonical sha256!
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert, f, indent=2)
            f.write("\n")

        raw = open(cert_path, "rb").read()
        c_obj = cc.load_ctj(cert, raw, cert_path, LOCAL_TABLE)
        cc.assemble_ctj(c_obj, write=None)
        assert c_obj["N"] == N and c_obj["k"] == k, f"Shape mismatch {cert_name}: got {c_obj['N']}x{c_obj['k']}"
        cert["expected"]["array_sha256"] = c_obj["sha256"]
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert, f, indent=2)
            f.write("\n")

        # Full official verification!
        res = cc.run(cert_path, None, None, LOCAL_TABLE)
        if not res["ok"]:
            print(f"  FAIL OFFICIAL CHECK {cert_name}: {res}")
            os.remove(cert_path)
            continue

        built_ok += 1
        bo = normalize_builds_on([lf["builds"] for lf in leaves_used])
        uniq_refs = []
        for lf in leaves_used:
            s = f"table/arrays/{os.path.basename(lf['gref'])}"
            if lf["col_cap"] is not None:
                s += f" (first {lf['col_cap']} columns)"
            if s not in uniq_refs:
                uniq_refs.append(s)

        tag_label = {
            "2f": "2-factor",
            "3f": "nested 3-factor",
            "4f": "nested 4-factor balanced",
        }[rec["tag"]]
        csv_rows.append({
            "t": 2,
            "v": v,
            "k": k,
            "N": N,
            "file": cert_name,
            "source_detail": f"programs/wave16_build_certs.py in this submission folder ({tag_label} product-ctj-1: {tree_str})",
            "construction": f"Generalized direct product with disjoint constant rows ({tag_label} product-ctj-1) of " + " and ".join(uniq_refs),
            "builds_on": bo,
            "credit": "Muhamat Mohamed and Antigravity",
            "notes": f"Verified by tools/construction_cert.py; saves -{rec['beat']} rows vs live N={rec['live']}",
        })
        how_rows.append(f"| `{cert_name}` | 2 | {v} | {k} | {N} | {rec['tag']} | -{rec['beat']} | `{c_obj['sha256']}` |")
        print(f"  [{built_ok:2d}/{len(selected)}] PASS {cert_name:28s} ({rec['tag']}, -{rec['beat']:2d} rows, sha={c_obj['sha256'][:12]}...)")

    # Write constructions.csv (LF, UTF-8 no BOM)
    cols = ["t", "v", "k", "N", "file", "source_detail", "construction", "builds_on", "credit", "notes"]
    with open(os.path.join(SUB_DIR, "constructions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in csv_rows:
            w.writerow(r)

    # Write HOW.md
    alphas = sorted(set(r["v"] for r in csv_rows))
    how_md = (
        f"Construction: Generalized direct product with disjoint constant rows (`product-ctj-1`, "
        f"Colbourn and Torres-Jimenez 2013, Corollary 4.3), including 2-factor (`A x B`), nested 3-factor "
        f"(`A x (B x C)` with exact preserved disjoint-row sets on inner products), and nested 4-factor balanced "
        f"(`(A x B) x (C x D)`) trees, plus prefix column truncation (`columns`) on stored Bose and MOLS "
        f"orthogonal arrays to expose full parallel classes of mutually disjoint rows across {built_ok} "
        f"strength-2 covering-array certificates (`v = {', '.join(map(str, alphas))}`).\n\n"
        f"Built from: Counted VERIFIED strength-2 arrays stored in `table/arrays/` (referenced by exact "
        f"canonical `array_sha256` inside each `.cert.json` certificate).\n\n"
        f"Program: `programs/wave16_build_certs.py` (included in this submission folder), verified with the "
        f"repository's `tools/construction_cert.py` and `tools/check_constructions.py --light`.\n\n"
        f"Contributors: Muhamat Mohamed and Antigravity\n\n"
        f"AI tools used: yes\n\n"
        f"## Reproduction & Verification\n\n"
        f"```bash\n"
        f"python3 tools/check_constructions.py submissions/{SUB_SLUG} --light\n"
        f"```\n\n"
        f"## Verified Certificates ({built_ok})\n\n"
        f"| Certificate | t | v | k | N | Tree | Rows Saved | Canonical Array SHA-256 |\n"
        f"|---|---:|---:|---:|---:|---|---:|---|\n"
        + "\n".join(how_rows)
        + "\n"
    )
    with open(os.path.join(SUB_DIR, "HOW.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(how_md)

    print(f"\nDONE! Built & officially verified {built_ok}/{len(selected)} certificates in {SUB_DIR}/!")


if __name__ == "__main__":
    main()
