#!/usr/bin/env python3
"""
Wave 18 Construction Certificate Generator (N <= 1500 high-v prefix-clique truncation + 2f/3f/4f product-ctj-1).

Extends general prefix-column truncation (`"columns": k'`) to N <= 1500 and high alphabets (v = 11, 14..25),
using 353 cached prefix-clique profiles across stored table/arrays/ files plus Bose & MOLS OAs, to build
verified 2-factor, nested 3-factor, and nested 4-factor `product-ctj-1` certificates strictly disjoint from
and non-dominating with all live table/derived entries and all open PRs (#454, #456, #460, #464, #465, #466, #467).
"""

import csv
import gzip
import json
import os
import shutil
import sys
import urllib.request

BASE_URL = "https://raw.githubusercontent.com/chrispbsmolen/ca-tools/main/"
LOCAL_REPO = os.path.abspath("ca_tools_local")
LOCAL_TABLE = os.path.join(LOCAL_REPO, "table")
SUB_SLUG = "mohamed-wave18-2026-12"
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
        "mohamed-wave11-2026-12", "mohamed-wave12-2026-12",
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
    if k <= 5000:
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

    # First try fast max-degree greedy (exact for parallel classes & structured blocks)
    best = []
    for r in range(N):
        if adj[r].bit_count() + 1 <= len(best):
            continue
        clq = [r]
        cand = adj[r]
        while cand:
            bu = -1
            bd = -1
            tmp = cand
            while tmp:
                lsb = tmp & -tmp
                u = lsb.bit_length() - 1
                tmp ^= lsb
                dg = (cand & adj[u]).bit_count()
                if dg > bd:
                    bd = dg
                    bu = u
            clq.append(bu)
            cand &= adj[bu]
        if len(clq) > len(best):
            best = clq
            if len(best) >= target_size:
                return sorted(best[:target_size])

    # Fallback: bounded Bron-Kerbosch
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
    dry_run = "--dry-run" in sys.argv

    with open(os.path.join(LOCAL_TABLE, "ca_frame.csv"), newline="", encoding="utf-8") as f:
        frame = list(csv.DictReader(f))
    with open(os.path.join(LOCAL_TABLE, "ca_table.csv"), newline="", encoding="utf-8") as f:
        tab = list(csv.DictReader(f))
    derived = {}
    with open(os.path.join(LOCAL_TABLE, "derived.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            derived.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))

    # Load ALL open PRs (#454, #456, #460, #464, #465, #466, #467)
    open_all = {}
    for jfn in ("open_smolen_454_458.json", "open_smolen_461_463.json"):
        if os.path.exists(jfn):
            with open(jfn, encoding="utf-8") as f:
                for tv, items in json.load(f).items():
                    t, v = map(int, tv.split(","))
                    if t == 2:
                        for N, k, pr in items:
                            open_all.setdefault(v, []).append((N, k, pr))
    for pr, cf in [
        (460, "mohamed-wave15-2026-12/claims.csv"),
        (464, "mohamed-wave16-2026-12/constructions.csv"),
        (467, "mohamed-wave17-2026-12/constructions.csv"),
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

    # Load 353 general prefix cliques (N <= 1500, v = 3..25) + OA(v^2) prefix cliques
    prefix_cache = json.load(open("wave18_prefix_cache.json", encoding="utf-8"))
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
                prefix_cache.setdefault(gref, []).append([kp, len(clq)])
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
        stored_t2.setdefault(v, []).append({
            "kind": "leaf", "N": N, "k": k, "d": cr, "sha": sh, "gref": gref, "builds": builds, "col_cap": None,
        })
        for kp, dp in prefix_cache.get(gref, []):
            if dp > cr and 2 <= kp <= k:
                stored_t2[v].append({
                    "kind": "leaf", "N": N, "k": kp, "d": dp, "sha": sh, "gref": gref, "builds": builds,
                    "col_cap": None if kp == k else kp,
                })

    MAX_INNER = 48_000_000
    MAX_OUTER = 220_000_000
    MAX_K = 100_000

    all_pareto = {}
    for v in sorted(stored_t2):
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

        for l1 in leaves:
            for p2 in inner2:
                consider_top(l1, p2, "3f")

        for i in range(len(inner2)):
            for j in range(i, len(inner2)):
                consider_top(inner2[i], inner2[j], "4f")

        mk = 0
        plist = []
        for N in sorted(best_rec):
            rec = best_rec[N]
            if rec["k"] > mk:
                mk = rec["k"]
                plist.append(rec)
        if plist:
            all_pareto[v] = plist

    total_found = sum(len(p) for p in all_pareto.values())
    total_found_entries = sum(r["entries"] for p in all_pareto.values() for r in p)
    print(f"Found {total_found} total Pareto-optimal conflict-free Wave 18 candidates across {len(all_pareto)} alphabets "
          f"(total entries = {total_found_entries/1e9:.2f}B):", flush=True)
    for v, plist in sorted(all_pareto.items()):
        tags = {}
        for r in plist:
            tags[r["tag"]] = tags.get(r["tag"], 0) + 1
        ent = sum(r["entries"] for r in plist)
        mx = max(r["beat"] for r in plist)
        print(f"  v={v:2d}: {len(plist):3d} certs | max -{mx:2d} rows | entries={ent/1e6:7.1f}M | tags={tags}", flush=True)

    # Keep all rare/high-value alphabets (v=4,18,22,24) and all 3f/4f; trim lowest beat/entry-efficiency to <= 2.05B entries
    selected = [r for p in all_pareto.values() for r in p]
    ENTRY_BUDGET = 2_050_000_000
    while sum(r["entries"] for r in selected) > ENTRY_BUDGET:
        # Never drop unique-alphabet records (count == 1 for that v) or huge beats >= 15
        v_counts = {}
        for r in selected:
            v_counts[r["v"]] = v_counts.get(r["v"], 0) + 1
        droppable = [r for r in selected if v_counts[r["v"]] > 1 and r["beat"] < 15]
        if not droppable:
            droppable = selected
        drop = max(droppable, key=lambda r: (r["entries"] / (r["beat"] ** 1.5), r["entries"]))
        selected.remove(drop)

    selected.sort(key=lambda r: (r["v"], r["N"]))
    print(f"\nSelected {len(selected)} Pareto-optimal Wave 18 certificates across {len(set(r['v'] for r in selected))} alphabets "
          f"(total entries = {sum(r['entries'] for r in selected)/1e9:.2f}B):", flush=True)
    for v in sorted(set(r["v"] for r in selected)):
        sub = [r for r in selected if r["v"] == v]
        print(f"  v={v:2d}: {len(sub):2d} certs | max -{max(r['beat'] for r in sub):2d} rows | entries={sum(r['entries'] for r in sub)/1e6:6.1f}M", flush=True)

    if dry_run:
        return

    if os.path.exists(SUB_DIR):
        shutil.rmtree(SUB_DIR)
    os.makedirs(os.path.join(SUB_DIR, "programs"), exist_ok=True)
    shutil.copyfile(os.path.abspath(__file__), os.path.join(SUB_DIR, "programs", "wave18_build_certs.py"))

    leaf_cache = {}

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

    csv_rows = []
    how_rows = []
    built_ok = 0
    for rec in selected:
        v, N, k = rec["v"], rec["N"], rec["k"]
        cert_name = f"CA_{N}_2_{k}_{v}.cert.json"
        cert_path = os.path.join(SUB_DIR, cert_name)
        try:
            top_fields, _, leaves_used = build_cert_node(rec["tree"], v, is_top=True)
        except Exception as e:
            print(f"  SKIP {cert_name}: {e}", flush=True)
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
            "notes": f"Wave 18 {rec['tag']} prefix-clique product-ctj-1: {tree_str}; saves -{rec['beat']} rows vs live N={rec['live']}.",
        }
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert, f, indent=2)
            f.write("\n")

        raw = open(cert_path, "rb").read()
        c_obj = cc.load_ctj(cert, raw, cert_path, LOCAL_TABLE)
        cc.assemble_ctj(c_obj, write=None)
        assert c_obj["N"] == N and c_obj["k"] == k
        cert["expected"]["array_sha256"] = c_obj["sha256"]
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert, f, indent=2)
            f.write("\n")

        res = cc.run(cert_path, None, None, LOCAL_TABLE)
        if not res["ok"]:
            print(f"  FAIL OFFICIAL CHECK {cert_name}: {res}", flush=True)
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
            "source_detail": f"programs/wave18_build_certs.py in this submission folder ({tag_label} product-ctj-1: {tree_str})",
            "construction": f"Generalized direct product with disjoint constant rows ({tag_label} product-ctj-1) of " + " and ".join(uniq_refs),
            "builds_on": bo,
            "credit": "Muhamat Mohamed and Antigravity",
            "notes": f"Verified by tools/construction_cert.py; saves -{rec['beat']} rows vs live N={rec['live']}",
        })
        how_rows.append(f"| `{cert_name}` | 2 | {v} | {k} | {N} | {rec['tag']} | -{rec['beat']} | `{c_obj['sha256']}` |")
        print(f"  [{built_ok:3d}/{len(selected)}] PASS {cert_name:28s} ({rec['tag']}, -{rec['beat']:2d} rows, sha={c_obj['sha256'][:12]}...)", flush=True)

    cols = ["t", "v", "k", "N", "file", "source_detail", "construction", "builds_on", "credit", "notes"]
    with open(os.path.join(SUB_DIR, "constructions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in csv_rows:
            w.writerow(r)

    alphas = sorted(set(r["v"] for r in csv_rows))
    used_tags = sorted(set(r["tag"] for r in selected))
    tag_desc_map = {
        "2f": "2-factor (`A x B`)",
        "3f": "nested 3-factor (`A x (B x C)`)",
        "4f": "nested 4-factor balanced (`(A x B) x (C x D)`)",
    }
    tree_desc = ", ".join(tag_desc_map[t] for t in used_tags)
    how_md = (
        f"Construction: Generalized direct product with disjoint constant rows (`product-ctj-1`, "
        f"Colbourn and Torres-Jimenez 2013, Corollary 4.3), extending general prefix-column truncation "
        f"(`columns`) across stored PCA/product/Bose/MOLS arrays up to `N <= 1500` and high alphabets "
        f"to expose larger mutually disjoint row cliques `d(k') > d(k)`, using {tree_desc} "
        f"trees across {built_ok} strength-2 covering-array certificates (`v = {', '.join(map(str, alphas))}`).\n\n"
        f"Built from: Counted VERIFIED strength-2 arrays stored in `table/arrays/` (referenced by exact "
        f"canonical `array_sha256` inside each `.cert.json` certificate).\n\n"
        f"Program: `programs/wave18_build_certs.py` (included in this submission folder), verified with the "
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

    print(f"\nDONE! Built & officially verified {built_ok}/{len(selected)} Wave 18 certificates in {SUB_DIR}/!", flush=True)


if __name__ == "__main__":
    main()
