#!/usr/bin/env python3
"""
Wave 12 Deterministic Generator: Corollary 4.3 + PCA x Bose OA + General PCA x PCA.

Constructs all Pareto-optimal Wave 12 cascade world records built on the live
ca-tools table/arrays/ frontier, and saves exact deterministic recipes for
byte-for-byte reproduction.
"""

import csv
import glob
import hashlib
import json
import os
import re
import wave12_scan as ws


def make_gf_tables(q):
    if q in (3, 5, 7, 11, 13, 17, 19, 23):
        add = [[(a + b) % q for b in range(q)] for a in range(q)]
        mul = [[(a * b) % q for b in range(q)] for a in range(q)]
        return add, mul
    gf2_polys = {4: (2, 0b111), 8: (3, 0b1011), 16: (4, 0b10011)}
    deg, poly = gf2_polys[q]
    add = [[a ^ b for b in range(q)] for a in range(q)]
    mul = [[0] * q for _ in range(q)]
    for a in range(q):
        for b in range(q):
            res, aa, bb = 0, a, b
            for _ in range(deg):
                if bb & 1:
                    res ^= aa
                bb >>= 1
                aa <<= 1
                if aa & (1 << deg):
                    aa ^= poly
            mul[a][b] = res
    return add, mul


def build_bose_oa_nonconst(q):
    add, mul = make_gf_tables(q)
    rows = []
    for a in range(1, q):
        for b in range(q):
            row = [add[mul[a][j]][b] for j in range(q)]
            row.append(a)
            rows.append(row)
    return rows


def normalize_disjoint(rows, v, keep_cols, const_row_indices, target_symbols):
    """Permute symbols per column so const_row_indices become constant target_symbols."""
    N = len(rows)
    ks = len(keep_cols)
    c_len = len(const_row_indices)
    const_set = set(const_row_indices)
    out = [[0] * ks for _ in range(N)]
    for ci, orig_c in enumerate(keep_cols):
        used_vals = set()
        col_vals = []
        for r in const_row_indices:
            val = rows[r][orig_c]
            if val >= 0:
                assert val not in used_vals, f"Disjoint collision at col {orig_c}"
                used_vals.add(val)
            col_vals.append(val)
        free_vals = [x for x in range(v) if x not in used_vals]
        fi = 0
        for m in range(c_len):
            if col_vals[m] < 0:
                col_vals[m] = free_vals[fi]
                fi += 1
        perm = {col_vals[m]: target_symbols[m] for m in range(c_len)}
        used_targets = set(target_symbols)
        for o, t in zip([x for x in range(v) if x not in perm], [x for x in range(v) if x not in used_targets]):
            perm[o] = t
        const_map = {const_row_indices[m]: target_symbols[m] for m in range(c_len)}
        for r in range(N):
            if r in const_map:
                out[r][ci] = const_map[r]
            else:
                val = rows[r][orig_c]
                out[r][ci] = perm[val] if val >= 0 else 0
    return out, [out[r] for r in range(N) if r not in const_set]


def normalize_const1_zero(rows, v, keep_cols, const_row_indices):
    """
    For columns taking at most 1 concrete symbol across const_row_indices, permute
    symbols in each column so that all const_row_indices map to symbol 0.
    """
    N = len(rows)
    ks = len(keep_cols)
    const_set = set(const_row_indices)
    out = [[0] * ks for _ in range(N)]
    for ci, orig_c in enumerate(keep_cols):
        seen = {rows[r][orig_c] for r in const_row_indices if rows[r][orig_c] >= 0}
        assert len(seen) <= 1, f"Not single-symbol on const rows at col {orig_c}: {seen}"
        sym0 = next(iter(seen)) if seen else 0
        perm = {sym0: 0}
        rem_o = [x for x in range(v) if x != sym0]
        rem_t = list(range(1, v))
        for o, t in zip(rem_o, rem_t):
            perm[o] = t
        for r in range(N):
            if r in const_set:
                out[r][ci] = 0
            else:
                val = rows[r][orig_c]
                out[r][ci] = perm[val] if val >= 0 else 0
    return out, [out[r] for r in range(N) if r not in const_set]


def build_cor43(rows1, rows2, v, c1, ridx1, cols1, c2, ridx2, cols2):
    _, A_prime = normalize_disjoint(rows1, v, cols1, ridx1, list(range(0, c1)))
    _, B_prime = normalize_disjoint(rows2, v, cols2, ridx2, list(range(c1, c1 + c2)))
    ks1, ks2 = len(cols1), len(cols2)
    prod = [r * ks2 for r in A_prime]
    for r in B_prime:
        row = []
        for val in r:
            row.extend([val] * ks1)
        prod.append(row)
    return prod


def build_pca_bose(rows1, q, ridx1, const_cols):
    N1, k1 = len(rows1), len(rows1[0])
    const_set = set(const_cols)
    other_cols = [c for c in range(k1) if c not in const_set]
    kc, ko = len(const_cols), len(other_cols)
    ridx_set = set(ridx1)
    row_order = list(ridx1) + [r for r in range(N1) if r not in ridx_set]
    A1_full, _ = normalize_disjoint(rows1, q, const_cols, ridx1, list(range(q)))
    A1_ord = [A1_full[r] for r in row_order]
    if ko > 0:
        A2_full, _ = normalize_disjoint(rows1, q, other_cols, [ridx1[0]], [0])
        A2_ord = [A2_full[r] for r in row_order]
    else:
        A2_ord = [[] for _ in range(N1)]
    prod = []
    for r in range(N1):
        blk3 = ([0] * kc) if r < q else A1_ord[r]
        prod.append(A1_ord[r] * q + A2_ord[r] * q + blk3)
    for oar in build_bose_oa_nonconst(q):
        row = []
        for j in range(q):
            row.extend([oar[j]] * kc)
        for j in range(q):
            row.extend([oar[j]] * ko)
        row.extend([oar[q]] * kc)
        prod.append(row)
    return prod


def build_pca_pca(rows1, rows2, v, ridx1, a_const_cols, ridx2, b_disj_cols, b_c1_cols):
    """
    General Colbourn & Torres-Jimenez (2013) PCA(A) x PCA(B) product:
      A = CA(N1; 2, k1, v) with v disjoint rows ridx1 on a_const_cols (size kc1), remaining ko1 = k1 - kc1 cols.
      B = CA(N2; 2, k2, v) with v rows ridx2 that are pairwise disjoint on b_disj_cols (size kd2)
      and single-symbol constant on b_c1_cols (size kc2).
    Produces CA(N1 + N2 - v; 2, kd2 * k1 + kc2 * kc1, v).
    """
    N1, k1 = len(rows1), len(rows1[0])
    a_const_set = set(a_const_cols)
    a_other_cols = [c for c in range(k1) if c not in a_const_set]
    kc1, ko1 = len(a_const_cols), len(a_other_cols)
    kd2, kc2 = len(b_disj_cols), len(b_c1_cols)

    ridx1_set = set(ridx1)
    row_order1 = list(ridx1) + [r for r in range(N1) if r not in ridx1_set]
    A1_full, _ = normalize_disjoint(rows1, v, a_const_cols, ridx1, list(range(v)))
    A1_ord = [A1_full[r] for r in row_order1]
    if ko1 > 0:
        A2_full, _ = normalize_disjoint(rows1, v, a_other_cols, [ridx1[0]], [0])
        A2_ord = [A2_full[r] for r in row_order1]
    else:
        A2_ord = [[] for _ in range(N1)]

    _, B1_prime = normalize_disjoint(rows2, v, b_disj_cols, ridx2, list(range(v)))
    _, B2_prime = normalize_const1_zero(rows2, v, b_c1_cols, ridx2)
    assert len(B1_prime) == len(rows2) - v and len(B2_prime) == len(rows2) - v

    # Top N1 rows:
    #   kd2 copies of A1_ord, kd2 copies of A2_ord, kc2 copies of A1_ord (with first v rows set to 0!)
    prod = []
    for r in range(N1):
        blk1 = A1_ord[r] * kd2
        blk2 = A2_ord[r] * kd2
        blk3 = ([0] * kc1 if r < v else A1_ord[r]) * kc2
        prod.append(blk1 + blk2 + blk3)

    # Bottom N2 - v rows:
    for b1r, b2r in zip(B1_prime, B2_prime):
        row = []
        for val in b1r:
            row.extend([val] * kc1)
        for val in b1r:
            row.extend([val] * ko1)
        for val in b2r:
            row.extend([val] * kc1)
        prod.append(row)
    return prod


def mask_to_cols(mask, k):
    return [c for c in range(k) if (mask >> c) & 1]


def eval_pca_masks(rows, v, rlist):
    k = len(rows[0])
    all_mask = (1 << k) - 1
    masks = [[0] * v for _ in range(len(rows))]
    for r in rlist:
        for c, val in enumerate(rows[r]):
            if val >= 0:
                masks[r][val] |= (1 << c)
    S_sym = [0] * v
    good = all_mask
    for r in rlist:
        mr = masks[r]
        cm = 0
        for s in range(v):
            cm |= (mr[s] & S_sym[s])
            S_sym[s] |= mr[s]
        good &= ~cm
    seen1, seen2 = 0, 0
    for s in range(v):
        seen2 |= (seen1 & S_sym[s])
        seen1 |= S_sym[s]
    const1 = (all_mask & ~seen2) & ~good
    return mask_to_cols(good, k), mask_to_cols(const1, k)


def main():
    seed_dir = "wave12_prod_seeds"
    out_dir = "wave12_out"
    os.makedirs(out_dir, exist_ok=True)

    with open("ca_table.csv", newline="", encoding="utf-8") as f:
        rows_all = list(csv.DictReader(f))
    derived = {}
    with open("ca_derived.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            derived.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))

    pending_ours = {}
    for slug in ["mohamed-t2-2026-12", "mohamed-t3-v12-2026-12"]:
        if not any(slug in (r.get("notes") or "") for r in rows_all):
            cf = os.path.join(slug, "claims.csv")
            if os.path.exists(cf):
                for r in csv.DictReader(open(cf, newline="", encoding="utf-8")):
                    if int(r["t"]) == 2:
                        pending_ours.setdefault(int(r["v"]), []).append((int(r["N"]), int(r["k"])))

    table = {}
    for r in rows_all:
        if int(r["t"]) == 2:
            table.setdefault(int(r["v"]), []).append(r)

    def conflicts_pending(v, N, k):
        for oN, ok in pending_ours.get(v, []):
            if oN == N or (oN <= N and ok >= k) or (N <= oN and k >= ok):
                return True
        return False

    by_v = {}
    for path in sorted(glob.glob(os.path.join(seed_dir, "CA_*_2_*_*.txt"))):
        m = re.search(r"CA_(\d+)_2_(\d+)_(\d+)\.txt$", path)
        if not m:
            continue
        N, k, v = int(m.group(1)), int(m.group(2)), int(m.group(3))
        rows = ws.load_ca(path, v)
        if len(rows) != N or len(rows[0]) != k:
            continue
        cl, pca = ws.find_cliques_and_pca(rows, v)
        by_v.setdefault(v, []).append((N, k, os.path.basename(path), rows, cl, pca))

    prime_powers = [3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23]
    recipes = []

    for v in sorted(by_v):
        rows_t = table.get(v, [])
        all_pts = [(int(r["k"]), int(r["N"])) for r in rows_t] + derived.get((2, v), [])

        def best_N(k_val):
            c = [n for kk, n in all_pts if kk >= k_val]
            return min(c) if c else 10**9

        arrs = by_v[v]
        best_per_N = {}

        # 1. Corollary 4.3
        for i in range(len(arrs)):
            n1, k1, fn1, rows1, cl1, _ = arrs[i]
            for j in range(i, len(arrs)):
                n2, k2, fn2, rows2, cl2, _ = arrs[j]
                for c1, (ks1, ridx1, gm1) in cl1.items():
                    for c2, (ks2, ridx2, gm2) in cl2.items():
                        c = c1 + c2
                        if c == 0 or c > v:
                            continue
                        N = n1 + n2 - c
                        k = ks1 * ks2
                        if ws.est_bytes(v, N, k) > 1040000:
                            continue
                        liveN = best_N(k)
                        if N >= liveN or conflicts_pending(v, N, k):
                            continue
                        if k > best_per_N.get(N, (0,))[0]:
                            best_per_N[N] = (k, liveN, "Cor4.3", (fn1, rows1, c1, ridx1, mask_to_cols(gm1, k1), fn2, rows2, c2, ridx2, mask_to_cols(gm2, k2)))

        # 2. PCA x Bose OA
        if v in prime_powers:
            for n1, k1, fn1, rows1, cl1, _ in arrs:
                if v not in cl1:
                    continue
                kc, ridx1, gm1 = cl1[v]
                N = n1 + v * v - v
                k = v * k1 + kc
                if ws.est_bytes(v, N, k) > 1040000:
                    continue
                liveN = best_N(k)
                if N >= liveN or conflicts_pending(v, N, k):
                    continue
                if k > best_per_N.get(N, (0,))[0]:
                    best_per_N[N] = (k, liveN, "PCAxBose", (fn1, rows1, k1, ridx1, mask_to_cols(gm1, k1)))

        # 3. General PCA(A) x PCA(B)
        for n1, k1, fn1, rows1, cl1, _ in arrs:
            if v not in cl1:
                continue
            kc1, ridx1, gm1 = cl1[v]
            for n2, k2, fn2, rows2, _, pca2 in arrs:
                for kd2, kc2_1, ridx2 in pca2:
                    N = n1 + n2 - v
                    k = kd2 * k1 + kc2_1 * kc1
                    if ws.est_bytes(v, N, k) > 1040000:
                        continue
                    liveN = best_N(k)
                    if N >= liveN or conflicts_pending(v, N, k):
                        continue
                    if k > best_per_N.get(N, (0,))[0]:
                        best_per_N[N] = (k, liveN, "PCAxPCA", (fn1, rows1, k1, ridx1, mask_to_cols(gm1, k1), fn2, rows2, k2, ridx2))

        max_k = 0
        for N in sorted(best_per_N):
            k, liveN, kind, payload = best_per_N[N]
            if k <= max_k:
                continue
            max_k = k
            out_fn = f"CA_{N}_2_{k}_{v}.txt"
            if kind == "Cor4.3":
                fn1, rows1, c1, ridx1, cols1, fn2, rows2, c2, ridx2, cols2 = payload
                mat = build_cor43(rows1, rows2, v, c1, ridx1, cols1, c2, ridx2, cols2)
                drop1 = [c for c in range(len(rows1[0])) if c not in set(cols1)]
                drop2 = [c for c in range(len(rows2[0])) if c not in set(cols2)]
                rec = {
                    "file": out_fn, "kind": "Cor4.3", "v": v, "k": k, "N": N,
                    "live_N": liveN, "saved_rows": liveN - N,
                    "ing1": fn1, "c1": c1, "ks1": len(cols1), "ridx1": ridx1, "drop1": drop1,
                    "ing2": fn2, "c2": c2, "ks2": len(cols2), "ridx2": ridx2, "drop2": drop2,
                }
            elif kind == "PCAxBose":
                fn1, rows1, k1, ridx1, const_cols = payload
                mat = build_pca_bose(rows1, v, ridx1, const_cols)
                other_cols = [c for c in range(k1) if c not in set(const_cols)]
                rec = {
                    "file": out_fn, "kind": "PCAxBose", "v": v, "k": k, "N": N,
                    "live_N": liveN, "saved_rows": liveN - N,
                    "ing1": fn1, "k1": k1, "kc1": len(const_cols), "ridx1": ridx1, "other_cols": other_cols,
                }
            else:
                fn1, rows1, k1, ridx1, a_const_cols, fn2, rows2, k2, ridx2 = payload
                b_disj_cols, b_c1_cols = eval_pca_masks(rows2, v, ridx2)
                mat = build_pca_pca(rows1, rows2, v, ridx1, a_const_cols, ridx2, b_disj_cols, b_c1_cols)
                a_other_cols = [c for c in range(k1) if c not in set(a_const_cols)]
                rec = {
                    "file": out_fn, "kind": "PCAxPCA", "v": v, "k": k, "N": N,
                    "live_N": liveN, "saved_rows": liveN - N,
                    "ing1": fn1, "k1": k1, "kc1": len(a_const_cols), "ridx1": ridx1, "a_other_cols": a_other_cols,
                    "ing2": fn2, "k2": k2, "kd2": len(b_disj_cols), "kc2": len(b_c1_cols),
                    "ridx2": ridx2, "b_disj_cols": b_disj_cols, "b_c1_cols": b_c1_cols,
                }

            assert len(mat) == N and len(mat[0]) == k
            data = "".join(" ".join(map(str, r)) + "\n" for r in mat).encode("ascii")
            assert len(data) < 1048576, f"{out_fn} exceeded 1 MiB ({len(data)} bytes)"
            sha = hashlib.sha256(data).hexdigest()
            with open(os.path.join(out_dir, out_fn), "wb") as f:
                f.write(data)
            rec["bytes"] = len(data)
            rec["sha256"] = sha
            recipes.append(rec)
            print(f"  BUILT {out_fn:22s} ({len(data):7d} B, -{liveN-N:2d} vs {liveN:3d}) [{kind:8s}] sha={sha[:12]}", flush=True)

    with open(os.path.join(out_dir, "wave12_recipes.json"), "w", encoding="utf-8") as f:
        json.dump(recipes, f, indent=2)
    print(f"\nGenerated {len(recipes)} arrays in {out_dir}/ and saved wave12_recipes.json.")


if __name__ == "__main__":
    main()
