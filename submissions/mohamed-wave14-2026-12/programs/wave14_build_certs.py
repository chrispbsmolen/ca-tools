#!/usr/bin/env python3
"""
Wave 14 Construction Certificate Generator (2-factor & nested 3-factor `product-ctj-1`).

Combines remaining 2-factor `A x B` and nested 3-factor `A x (B x C)` product-ctj-1
world records across 14 alphabets (v = 4,5,6,7,8,9,10,12,13,15,16,18,22,23) strictly
disjoint from and non-dominating with open PRs #452 and #453, verifies every single
certificate locally via the official `tools/construction_cert.py`, and writes a manifest.
"""

import csv
import gzip
import json
import os
import sys
import urllib.request

BASE_URL = "https://raw.githubusercontent.com/chrispbsmolen/ca-tools/main/"
LOCAL_TABLE = os.path.abspath("ca_tools_local/table")
OUT_DIR = os.path.abspath("wave14_certs_out")


def load_ca_clean(path, v):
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
    if target_size <= 0:
        return []
    if target_size == 1:
        return [0]
    N = len(rows)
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
    return sorted(best[:target_size]) if len(best) >= target_size else sorted(best)


def ensure_ingredient(gref):
    dst = os.path.join("ca_tools_local", gref.replace("/", os.sep))
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return dst
    os.makedirs(os.path.dirname(dst), exist_ok=True)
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
            with open(cand, "rb") as sf, open(dst, "wb") as df:
                df.write(sf.read())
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

    # Strictly avoid any overlap/domination with open PR #452 AND open PR #453!
    open_ours = {}
    for cf in ["mohamed-wave12-2026-12/claims.csv", "mohamed-wave13-2026-12/constructions.csv"]:
        for r in csv.DictReader(open(cf, newline="", encoding="utf-8")):
            open_ours.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["N"]), int(r["k"])))

    def conflicts_open(t, v, N, k):
        for oN, ok in open_ours.get((t, v), []):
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

    bad_dc = {"table/arrays/CA_65_2_221_5.txt", "table/arrays/CA_104_2_34_8.txt", "table/arrays/CA_337_2_238_12.txt"}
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
        stored_t2.setdefault(v, []).append((N, k, cr, sh, gref, builds))

    # Unified Pareto frontier per v combining 2-factor AND nested 3-factor A x (B x C)!
    all_pareto = {}
    for v in sorted(stored_t2):
        arrs = sorted(stored_t2[v])
        best_per_N = {}

        # A. 2-factor (up to 145M entries to capture v=16 -32 rows, v=18 -12 rows, v=23 -7 rows!)
        for i in range(len(arrs)):
            n1, k1, c1, sh1, g1, b1 = arrs[i]
            for j in range(i, len(arrs)):
                n2, k2, c2, sh2, g2, b2 = arrs[j]
                c = min(v, c1 + c2)
                N = n1 + n2 - c
                k = k1 * k2
                if N * k > 145_000_000:
                    continue
                live = best_N_live(2, v, k)
                if live is None or N >= live or conflicts_open(2, v, N, k):
                    continue
                if k > best_per_N.get(N, (0,))[0]:
                    best_per_N[N] = (k, live - N, live, "2f", (arrs[i], arrs[j], c))

        # B. Nested 3-factor A x (B x C) (inner <= 15M, outer <= 100M)
        inner_best = {}
        for i in range(len(arrs)):
            n1, k1, c1, sh1, g1, b1 = arrs[i]
            for j in range(i, len(arrs)):
                n2, k2, c2, sh2, g2, b2 = arrs[j]
                c = min(v, c1 + c2)
                np = n1 + n2 - c
                kp = k1 * k2
                if np * kp > 15_000_000:
                    continue
                if kp > inner_best.get(np, (0,))[0]:
                    inner_best[np] = (kp, (arrs[i], arrs[j], c))
        inners = []
        mk = 0
        for np in sorted(inner_best):
            kp, pinfo = inner_best[np]
            if kp > mk:
                mk = kp
                inners.append((np, kp, pinfo))

        for a_item in arrs:
            na, ka, ca, sha, ga, ba = a_item
            c_out = min(v, ca + 1)
            for np, kp, (b_item, c_item, c_in) in inners:
                N = na + np - c_out
                k = ka * kp
                if N * k > 100_000_000:
                    continue
                live = best_N_live(2, v, k)
                if live is None or N >= live or conflicts_open(2, v, N, k):
                    continue
                if k > best_per_N.get(N, (0,))[0]:
                    best_per_N[N] = (k, live - N, live, "3f", (a_item, b_item, c_item, c_in, np, kp))

        mk = 0
        plist = []
        for N in sorted(best_per_N):
            k, beat, live, kind, payload = best_per_N[N]
            if k > mk:
                mk = k
                plist.append({
                    "v": v, "N": N, "k": k, "beat": beat, "live": live,
                    "entries": N * k, "kind": kind, "payload": payload,
                })
        if plist:
            all_pareto[v] = plist

    # Pick a high-impact ~75-cert batch across ALL 14 alphabets!
    per_v_cap = {
        4: 7, 5: 6, 6: 1, 7: 6, 8: 6, 9: 6,
        10: 7, 12: 7, 13: 7, 15: 3, 16: 7, 18: 5, 22: 2, 23: 1,
    }
    selected = []
    for v, plist in sorted(all_pareto.items()):
        cap = per_v_cap.get(v, 5)
        if len(plist) <= cap:
            chosen = plist
        else:
            chosen = sorted(plist, key=lambda x: (-x["beat"], x["entries"]))[:cap]
            chosen.sort(key=lambda x: x["N"])
        selected.extend(chosen)

    n3f = sum(1 for x in selected if x["kind"] == "3f")
    print(
        f"Selected {len(selected)} Wave 14 certs ({len(selected)-n3f} 2-factor + {n3f} nested 3-factor) "
        f"across {len(all_pareto)} alphabets (total entries={sum(x['entries'] for x in selected)/1e6:.1f}M)!",
        flush=True,
    )

    # Fetch needed unique ingredients
    needed = {}
    for rec in selected:
        v = rec["v"]
        if rec["kind"] == "2f":
            a1, a2, _ = rec["payload"]
            needed[(v, a1[4])] = a1
            needed[(v, a2[4])] = a2
        else:
            a1, b1, c1, _, _, _ = rec["payload"]
            needed[(v, a1[4])] = a1
            needed[(v, b1[4])] = b1
            needed[(v, c1[4])] = c1

    print(f"Checking/fetching {len(needed)} unique verified ingredients...", flush=True)
    ing_rows = {}
    ing_cliques = {}
    for (v, gref), a in sorted(needed.items()):
        N1, k1, c_rec, sh, _, _ = a
        try:
            lp = ensure_ingredient(gref)
            rows = load_ca_clean(lp, v)
            if rows is None:
                print(f"  SKIP {gref}: contains don't-care tokens!", flush=True)
                continue
            if len(rows) != N1 or len(rows[0]) != k1:
                print(f"  SKIP {gref}: shape mismatch!", flush=True)
                continue
            ing_rows[(v, gref)] = rows
            ing_cliques[(v, gref)] = find_full_disjoint_clique(rows, v, c_rec)
        except Exception as e:
            print(f"  ERR {gref}: {e}", flush=True)

    sys.path.insert(0, os.path.abspath("ca_tools_local/tools"))
    import construction_cert as ccert

    verified = []
    skipped = 0
    for rec in selected:
        v, k, live, kind = rec["v"], rec["k"], rec["live"], rec["kind"]
        if kind == "2f":
            a1, a2, _ = rec["payload"]
            if (v, a1[4]) not in ing_rows or (v, a2[4]) not in ing_rows:
                skipped += 1
                continue
            cl1, cl2 = ing_cliques[(v, a1[4])], ing_cliques[(v, a2[4])]
            s1 = min(len(cl1), v)
            s2 = min(len(cl2), v - s1)
            S, T = cl1[:s1], cl2[:s2]
            N = a1[0] + a2[0] - (s1 + s2)
            if N >= live or conflicts_open(2, v, N, k):
                skipped += 1
                continue
            cert_obj = {
                "format": "construction-cert-1",
                "construction": "product-ctj-1",
                "t": 2, "v": v,
                "first": {"table": a1[3]},
                "second": {"table": a2[3]},
                "constant": [S, T],
                "expected": {"N": N, "k": k, "array_sha256": "0" * 64},
            }
            ings_meta = [
                {"gref": a1[4], "sha": a1[3], "N": a1[0], "k": a1[1], "b": a1[5], "s": s1},
                {"gref": a2[4], "sha": a2[3], "N": a2[0], "k": a2[1], "b": a2[5], "s": s2},
            ]
            desc_s = f"s={s1}+{s2}"
        else:
            a1, b1, c1, _, _, kp = rec["payload"]
            if (v, a1[4]) not in ing_rows or (v, b1[4]) not in ing_rows or (v, c1[4]) not in ing_rows:
                skipped += 1
                continue
            cla, clb, clc = ing_cliques[(v, a1[4])], ing_cliques[(v, b1[4])], ing_cliques[(v, c1[4])]
            sb = min(len(clb), v)
            sc = min(len(clc), v - sb)
            Sb, Tc = clb[:sb], clc[:sc]
            np = b1[0] + c1[0] - (sb + sc)
            sa = min(len(cla), v)
            sp = min(1, v - sa)
            Sa = cla[:sa]
            Tp = [0] if sp == 1 else []
            N = a1[0] + np - (sa + sp)
            if N >= live or conflicts_open(2, v, N, k):
                skipped += 1
                continue
            cert_obj = {
                "format": "construction-cert-1",
                "construction": "product-ctj-1",
                "t": 2, "v": v,
                "first": {"table": a1[3]},
                "second": {
                    "product": {
                        "first": {"table": b1[3]},
                        "second": {"table": c1[3]},
                        "constant": [Sb, Tc],
                    },
                    "N": np, "k": kp,
                },
                "constant": [Sa, Tp],
                "expected": {"N": N, "k": k, "array_sha256": "0" * 64},
            }
            ings_meta = [
                {"gref": a1[4], "sha": a1[3], "N": a1[0], "k": a1[1], "b": a1[5], "s": sa},
                {"gref": b1[4], "sha": b1[3], "N": b1[0], "k": b1[1], "b": b1[5], "s": sb},
                {"gref": c1[4], "sha": c1[3], "N": c1[0], "k": c1[1], "b": c1[5], "s": sc},
            ]
            desc_s = f"outer={sa}+{sp}, inner={sb}+{sc} (np={np},kp={kp})"

        tmp_cert = os.path.join(OUT_DIR, f"_tmp_{N}_2_{k}_{v}.cert.json")
        with open(tmp_cert, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert_obj, f, indent=1)
            f.write("\n")

        res = ccert.run(tmp_cert, None, None, LOCAL_TABLE)
        rebuilt_sha = res.get("sha256")
        os.remove(tmp_cert)
        if not rebuilt_sha:
            print(f"  FAIL sha256 CA({N};2,{k},{v}): {res.get('failures')}", flush=True)
            skipped += 1
            continue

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

        print(
            f"  OFFICIAL PASS [{kind}]: {cert_fn:26s} [-{live-N:2d} vs {live:4d}, {N*k/1e6:5.1f}M, {res2['seconds']:.2f}s] {desc_s} sha={rebuilt_sha[:12]}",
            flush=True,
        )
        verified.append({
            "file": cert_fn, "t": 2, "v": v, "k": k, "N": N,
            "live_N": live, "saved_rows": live - N, "entries": N * k,
            "kind": kind, "desc_s": desc_s, "ings": ings_meta,
            "array_sha256": rebuilt_sha, "cert_sha256": res2["cert_sha256"],
        })

    # Final strict Pareto pass per v
    final_rows = []
    by_v = {}
    for m in verified:
        by_v.setdefault(m["v"], []).append(m)
    for v, lst in sorted(by_v.items()):
        lst.sort(key=lambda x: (x["N"], -x["k"]))
        mk = 0
        for m in lst:
            if m["k"] > mk:
                mk = m["k"]
                final_rows.append(m)
            else:
                p = os.path.join(OUT_DIR, m["file"])
                if os.path.exists(p):
                    os.remove(p)

    with open(os.path.join(OUT_DIR, "wave14_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(final_rows, f, indent=2)
    n3_ok = sum(1 for x in final_rows if x["kind"] == "3f")
    print(f"\nDONE! Officially verified {len(final_rows)} Wave 14 Pareto certs ({len(final_rows)-n3_ok} 2f + {n3_ok} nested 3f; skipped={skipped}).")


if __name__ == "__main__":
    main()
