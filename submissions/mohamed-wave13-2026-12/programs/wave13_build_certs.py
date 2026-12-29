#!/usr/bin/env python3
"""
Wave 13 Construction Certificate Generator (`product-ctj-1`).

Selects high-impact, strictly-beating, Pareto-optimal strength-2 covering arrays
across all 15 alphabets (v = 3..24) beyond the 1 MiB array-file cap, downloads
their verified ingredients from table/arrays/, finds exact pairwise-disjoint row
cliques S and T, builds construction-cert-1 JSON certificates, and verifies every
certificate using the official ca-tools `tools/construction_cert.py`.
"""

import csv
import gzip
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

BASE_URL = "https://raw.githubusercontent.com/chrispbsmolen/ca-tools/main/"
LOCAL_TABLE = os.path.abspath("ca_tools_local/table")
CERT_TOOL = os.path.abspath("ca_tools_local/tools/construction_cert.py")
OUT_DIR = os.path.abspath("wave13_certs_out")


def load_ca_clean(path, v):
    """Load plain or .gz array; return None if it contains any don't-care / invalid token."""
    opener = gzip.open if path.endswith(".gz") else open
    rows = []
    with opener(path, "rt", encoding="utf-8") as f:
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


def find_full_disjoint_clique(rows, v, target_size):
    """Find an exact clique of pairwise-disjoint rows of size `target_size` across ALL columns."""
    if target_size <= 0:
        return []
    if target_size == 1:
        return [0]
    N = len(rows)
    k = len(rows[0])
    masks = [[0] * v for _ in range(N)]
    for r in range(N):
        rm = masks[r]
        for c, val in enumerate(rows[r]):
            rm[val] |= (1 << c)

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

    best = []
    steps = [0]

    def bk(R, P):
        nonlocal best
        steps[0] += 1
        if steps[0] > 200000:
            return
        if len(R) > len(best):
            best = list(R)
            if len(best) >= target_size:
                return
        if len(R) + P.bit_count() < target_size:
            return
        # Order P by degree inside P descending (fast pivot heuristic)
        pp = P
        while pp:
            lsb = pp & -pp
            u = lsb.bit_length() - 1
            pp ^= lsb
            P ^= lsb
            bk(R + [u], P & adj[u])
            if len(best) >= target_size or steps[0] > 200000:
                return

    active = 0
    for r in range(N):
        if adj[r].bit_count() >= target_size - 1:
            active |= (1 << r)
    bk([], active)
    if len(best) >= target_size:
        return sorted(best[:target_size])
    return sorted(best)


def ensure_ingredient(gref):
    """Ensure table/arrays/... file exists locally inside ca_tools_local/."""
    dst = os.path.join("ca_tools_local", gref.replace("/", os.sep))
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return dst
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    # Also check local caches first
    bn = os.path.basename(gref)
    for cache_dir in [
        "wave12_prod_seeds", "wave11_prod_seeds",
        "mohamed-t2-2026-12", "mohamed-products-2026-12",
        "mohamed-wave7-2026-12", "mohamed-wave8-2026-12",
        "mohamed-wave9-2026-12", "mohamed-wave10-2026-12",
        "mohamed-wave11-2026-12",
    ]:
        cand = os.path.join(cache_dir, bn)
        if os.path.exists(cand) and os.path.getsize(cand) > 0:
            with open(cand, "rb") as src_f, open(dst, "wb") as dst_f:
                dst_f.write(src_f.read())
            return dst
    urllib.request.urlretrieve(BASE_URL + gref, dst)
    return dst


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(LOCAL_TABLE, "ca_frame.csv"), newline="", encoding="utf-8") as f:
        frame = list(csv.DictReader(f))
    with open(os.path.join(LOCAL_TABLE, "ca_table.csv"), newline="", encoding="utf-8") as f:
        tab = list(csv.DictReader(f))
    derived = {}
    with open(os.path.join(LOCAL_TABLE, "derived.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            derived.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))

    # Avoid ANY overlap/domination with open PR #452 (mohamed-wave12-2026-12)
    pr452 = {}
    for r in csv.DictReader(open("mohamed-wave12-2026-12/claims.csv", newline="", encoding="utf-8")):
        pr452.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["N"]), int(r["k"])))

    def conflicts_452(t, v, N, k):
        for oN, ok in pr452.get((t, v), []):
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

    def best_N_live(t, v, k):
        pts = tab_all.get((t, v), []) + derived.get((t, v), [])
        c = [n for kk, n in pts if kk >= k]
        return min(c) if c else None

    stored_t2 = {}
    for r in frame:
        t, v, k, N = int(r["t"]), int(r["v"]), int(r["k"]), int(r["N"])
        if t != 2:
            continue
        gref = (r.get("get_ref") or "").strip()
        if "table/arrays/" not in gref:
            continue
        cr_s = (r.get("constant_rows") or "").strip()
        cr = int(cr_s) if cr_s.isdigit() else 1
        info = ver_by_key.get((t, v, k, N))
        if not info:
            continue
        sh, notes, builds = info
        if "don't-care" in notes.lower() or "wildcard" in notes.lower():
            continue
        stored_t2.setdefault(v, []).append((N, k, cr, sh, gref, builds))

    # Collect ALL Pareto-optimal strictly-beating records with N*k <= 45,000,000
    all_pareto = {}  # v -> list of dicts
    for v in sorted(stored_t2):
        arrs = sorted(stored_t2[v])
        best_per_N = {}
        for i in range(len(arrs)):
            n1, k1, c1, sh1, g1, b1 = arrs[i]
            for j in range(i, len(arrs)):
                n2, k2, c2, sh2, g2, b2 = arrs[j]
                c = min(v, c1 + c2)
                N = n1 + n2 - c
                k = k1 * k2
                if N * k > 45_000_000:
                    continue
                live = best_N_live(2, v, k)
                if live is None or N >= live:
                    continue
                if conflicts_452(2, v, N, k):
                    continue
                if k > best_per_N.get(N, (0,))[0]:
                    best_per_N[N] = (k, live - N, live, arrs[i], arrs[j], c)
        mk = 0
        plist = []
        for N in sorted(best_per_N):
            k, beat, live, a1, a2, c = best_per_N[N]
            if k > mk:
                mk = k
                plist.append({
                    "v": v, "N": N, "k": k, "beat": beat, "live": live,
                    "entries": N * k, "a1": a1, "a2": a2, "c": c,
                })
        if plist:
            all_pareto[v] = plist

    # Select a super-high-impact, fast-verifying Wave 13 batch (~60 records across ALL 15 alphabets!):
    # Take ALL records from smaller-count alphabets (v=3,4,5,6,15,18,22,24) where <= 10,
    # and the TOP highest-savings Pareto subset from the huge alphabets (v=7,8,9,10,12,13,16)!
    per_v_cap = {
        3: 6, 4: 8, 5: 6, 6: 3, 7: 6, 8: 6, 9: 6,
        10: 6, 12: 6, 13: 6, 15: 2, 16: 6, 18: 5, 22: 4, 24: 1,
    }
    selected = []
    for v, plist in sorted(all_pareto.items()):
        cap = per_v_cap.get(v, 5)
        if len(plist) <= cap:
            chosen = plist
        else:
            # Pick top `cap` by biggest row savings (tie-break smaller entries for speed), then sort by N!
            chosen = sorted(plist, key=lambda x: (-x["beat"], x["entries"]))[:cap]
            chosen.sort(key=lambda x: x["N"])
        # Ensure strict Pareto among chosen (automatically holds since chosen is subset of plist!)
        selected.extend(chosen)

    print(f"Selected {len(selected)} high-impact Wave 13 certificates across {len(all_pareto)} alphabets (total entries={sum(x['entries'] for x in selected)/1e6:.1f}M)!", flush=True)

    # Download needed unique ingredients
    needed_ings = {}
    for rec in selected:
        for a in (rec["a1"], rec["a2"]):
            needed_ings[(rec["v"], a[4])] = a
    print(f"Fetching {len(needed_ings)} unique verified ingredient arrays...", flush=True)
    ing_rows_cache = {}
    ing_clique_cache = {}
    for (v, gref), a in sorted(needed_ings.items()):
        N1, k1, c_rec, sh, _, _ = a
        try:
            local_p = ensure_ingredient(gref)
            rows = load_ca_clean(local_p, v)
            if rows is None:
                print(f"  SKIP {gref}: contains don't-care tokens!", flush=True)
                continue
            if len(rows) != N1 or len(rows[0]) != k1:
                print(f"  SKIP {gref}: shape mismatch!", flush=True)
                continue
            ing_rows_cache[(v, gref)] = rows
            cl = find_full_disjoint_clique(rows, v, c_rec)
            ing_clique_cache[(v, gref)] = cl
            if len(cl) < c_rec:
                print(f"  NOTE {gref}: frame constant_rows={c_rec}, found clique={len(cl)}", flush=True)
        except Exception as e:
            print(f"  ERR fetching {gref}: {e}", flush=True)

    # Import official construction_cert module to compute exact expected sha256 AND verify every certificate!
    sys.path.insert(0, os.path.abspath("ca_tools_local/tools"))
    import construction_cert as ccert

    verified_manifest = []
    skipped = 0
    for rec in selected:
        v, N_tgt, k, live = rec["v"], rec["N"], rec["k"], rec["live"]
        n1, k1, c1_exp, sh1, g1, b1 = rec["a1"]
        n2, k2, c2_exp, sh2, g2, b2 = rec["a2"]
        if (v, g1) not in ing_rows_cache or (v, g2) not in ing_rows_cache:
            skipped += 1
            continue
        cl1 = ing_clique_cache[(v, g1)]
        cl2 = ing_clique_cache[(v, g2)]
        s1 = min(len(cl1), v)
        s2 = min(len(cl2), v - s1)
        S = cl1[:s1]
        T = cl2[:s2]
        N = n1 + n2 - (s1 + s2)
        if N >= live or conflicts_452(2, v, N, k):
            skipped += 1
            continue

        # Compute exact array_sha256 using the exact official product-ctj-1 permutation & row order!
        cert_obj = {
            "format": "construction-cert-1",
            "construction": "product-ctj-1",
            "t": 2,
            "v": v,
            "first": {"table": sh1},
            "second": {"table": sh2},
            "constant": [S, T],
            "expected": {"N": N, "k": k, "array_sha256": "0" * 64},
        }
        tmp_cert = os.path.join(OUT_DIR, f"_tmp_{N}_2_{k}_{v}.cert.json")
        with open(tmp_cert, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert_obj, f, indent=1)
            f.write("\n")

        # Run official construction_cert.run() once to get exact canonical sha256!
        res = ccert.run(tmp_cert, None, None, LOCAL_TABLE)
        rebuilt_sha = res.get("sha256")
        os.remove(tmp_cert)
        if not rebuilt_sha:
            print(f"  FAIL getting sha256 for CA({N};2,{k},{v}): {res.get('failures')}", flush=True)
            skipped += 1
            continue

        # Write final certificate with exact expected sha256 and RE-VERIFY with official construction_cert.run()!
        cert_obj["expected"]["array_sha256"] = rebuilt_sha
        cert_fn = f"CA_{N}_2_{k}_{v}.cert.json"
        cert_path = os.path.join(OUT_DIR, cert_fn)
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert_obj, f, indent=1)
            f.write("\n")

        res2 = ccert.run(cert_path, None, None, LOCAL_TABLE)
        if not res2.get("ok"):
            print(f"  OFFICIAL CHECK FAILED on {cert_fn}: {res2.get('failures')}", flush=True)
            os.remove(cert_path)
            skipped += 1
            continue

        cert_sha = res2["cert_sha256"]
        print(f"  OFFICIAL PASS: {cert_fn:26s} [-{live-N:2d} vs {live:4d}, {N*k/1e6:5.1f}M entries, {res2['seconds']:.2f}s] s={s1}+{s2} sha={rebuilt_sha[:12]}", flush=True)
        verified_manifest.append({
            "file": cert_fn, "t": 2, "v": v, "k": k, "N": N,
            "live_N": live, "saved_rows": live - N, "entries": N * k,
            "ing1": os.path.basename(g1), "gref1": g1, "sha1": sh1, "n1": n1, "k1": k1, "s1": s1, "S": S, "b1": b1,
            "ing2": os.path.basename(g2), "gref2": g2, "sha2": sh2, "n2": n2, "k2": k2, "s2": s2, "T": T, "b2": b2,
            "array_sha256": rebuilt_sha, "cert_sha256": cert_sha,
        })

    # Final strict Pareto pass per v in case any clique was slightly smaller than frame constant_rows!
    final_rows = []
    by_v = {}
    for m in verified_manifest:
        by_v.setdefault(m["v"], []).append(m)
    for v, lst in sorted(by_v.items()):
        lst.sort(key=lambda x: (x["N"], -x["k"]))
        mk = 0
        for m in lst:
            if m["k"] > mk:
                mk = m["k"]
                final_rows.append(m)
            else:
                # remove dominated cert
                p = os.path.join(OUT_DIR, m["file"])
                if os.path.exists(p):
                    os.remove(p)

    with open(os.path.join(OUT_DIR, "wave13_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(final_rows, f, indent=2)
    print(f"\nDONE! Officially verified {len(final_rows)} Pareto-optimal product-ctj-1 certificates (skipped={skipped}).")


if __name__ == "__main__":
    main()
