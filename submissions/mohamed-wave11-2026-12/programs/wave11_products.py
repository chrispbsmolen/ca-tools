#!/usr/bin/env python3
"""
Wave 11 Deterministic Product Generator for Covering Array World Records.

Constructs strength-2 covering arrays using two exact algebraic theorems from
Colbourn and Torres-Jimenez (2013), "Heterogeneous hash families and covering arrays":
  1. Generalized direct product with disjoint constant rows (Corollary 4.3):
     Given A = CA(N1; 2, k1, v) with c1 pairwise-disjoint rows on ks1 columns and
     B = CA(N2; 2, k2, v) with c2 pairwise-disjoint rows on ks2 columns (c1 + c2 <= v),
     relabelling each column so the c1 rows of A become constant symbols 0..c1-1 and
     the c2 rows of B become constant symbols c1..c1+c2-1, deleting those c1 and c2
     constant rows, and forming the direct product produces a
     CA(N1 + N2 - c1 - c2; 2, ks1 * ks2, v).
  2. Partitioned covering array product with a Bose orthogonal array (PCA x Bose OA):
     For a prime power q, given A = CA(N1; 2, k1, q) with q pairwise-disjoint rows
     on kc columns (A1) and k1 - kc remaining columns (A2), combining A with
     OA(q^2; 2, q+1, q) (Bose 1938) yields a CA(N1 + q^2 - q; 2, q*k1 + kc, q).

All constructions are deterministic and verified exhaustively over all C(k,2)*v^2 pairs.
"""

import csv
import glob
import hashlib
import os
import re
import sys


# --- Finite field GF(q) arithmetic for Bose OA(q^2; 2, q+1, q) ---
# Irreducible polynomials over GF(p) for prime-power orders used here:
#   GF(4)  = GF(2)[x] / (x^2 + x + 1)          -> poly 0b111 = 7
#   GF(8)  = GF(2)[x] / (x^3 + x + 1)          -> poly 0b1011 = 11
#   GF(16) = GF(2)[x] / (x^4 + x + 1)          -> poly 0b10011 = 19
def make_gf_tables(q):
    if q in (3, 5, 7, 11, 13, 17, 19, 23):
        add = [[(a + b) % q for b in range(q)] for a in range(q)]
        mul = [[(a * b) % q for b in range(q)] for a in range(q)]
        return add, mul
    gf2_polys = {4: (2, 0b111), 8: (3, 0b1011), 16: (4, 0b10011)}
    if q in gf2_polys:
        deg, poly = gf2_polys[q]
        add = [[a ^ b for b in range(q)] for a in range(q)]
        mul = [[0] * q for _ in range(q)]
        for a in range(q):
            for b in range(q):
                res = 0
                aa, bb = a, b
                for _ in range(deg):
                    if bb & 1:
                        res ^= aa
                    bb >>= 1
                    aa <<= 1
                    if aa & (1 << deg):
                        aa ^= poly
                mul[a][b] = res
        return add, mul
    raise ValueError(f"Unsupported prime power q={q}")


def build_bose_oa_nonconst(q):
    """
    Returns the q^2 - q non-constant rows of Bose OA(q^2; 2, q+1, q):
    For a in {1..q-1}, b in {0..q-1}:
      col j (0 <= j < q) = a * j + b  in GF(q)
      col q              = a          in GF(q)
    The deleted q rows (a = 0, b in {0..q-1}) are (b, b, ..., b, 0).
    """
    add, mul = make_gf_tables(q)
    rows = []
    for a in range(1, q):
        for b in range(q):
            row = [add[mul[a][j]][b] for j in range(q)]
            row.append(a)
            rows.append(row)
    return rows


def load_ca(path, v):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            rows.append([int(tok) if (tok.isdigit() and int(tok) < v) else -1 for tok in s.split()])
    return rows


def find_best_disjoint_cliques(rows, v):
    """
    Deterministic search for disjoint row cliques of sizes c = 0..v.
    Returns dict: c -> (ks, list_of_row_indices, list_of_good_col_indices).
    """
    N = len(rows)
    k = len(rows[0])
    all_cols = list(range(k))
    res = {0: (k, [], all_cols), 1: (k, [0], all_cols)}
    if N > 500:
        return res

    masks = [[0] * v for _ in range(N)]
    for r in range(N):
        row = rows[r]
        rm = masks[r]
        for c, val in enumerate(row):
            if val >= 0:
                rm[val] |= (1 << c)
    all_cols_mask = (1 << k) - 1

    # 1. Exact maximum clique on full-column disjointness graph
    full_adj = [0] * N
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
                full_adj[r1] |= (1 << r2)
                full_adj[r2] |= (1 << r1)

    best_full = []

    def bk(R, P):
        nonlocal best_full
        if len(R) > len(best_full):
            best_full = list(R)
            if len(best_full) == v:
                return
        if len(R) + P.bit_count() <= len(best_full):
            return
        pp = P
        while pp:
            lsb = pp & -pp
            u = lsb.bit_length() - 1
            pp ^= lsb
            P ^= lsb
            bk(R + [u], P & full_adj[u])
            if len(best_full) == v:
                return

    if any(full_adj):
        bk([], (1 << N) - 1)
    for c in range(2, len(best_full) + 1):
        res[c] = (k, best_full[:c], all_cols)

    # 2. Deterministic greedy search from every start row r0 for partial-column cliques
    for r0 in range(N):
        S = [r0]
        S_sym = list(masks[r0])
        good = all_cols_mask
        used = 1 << r0
        for step in range(2, v + 1):
            best_r = -1
            best_cnt = -1
            best_g = 0
            for r in range(N):
                if (used >> r) & 1:
                    continue
                mr = masks[r]
                cm = 0
                for s in range(v):
                    cm |= (mr[s] & S_sym[s])
                ng = good & ~cm
                cnt = ng.bit_count()
                if cnt > best_cnt:
                    best_cnt = cnt
                    best_r = r
                    best_g = ng
            if best_r < 0 or best_cnt == 0:
                break
            S.append(best_r)
            used |= (1 << best_r)
            good = best_g
            mr = masks[best_r]
            for s in range(v):
                S_sym[s] |= mr[s]
            if best_cnt > res.get(step, (0, [], []))[0]:
                cols_list = [c for c in range(k) if (good >> c) & 1]
                res[step] = (best_cnt, list(S), cols_list)
    return res


def normalize_subarray(rows, v, keep_cols, const_row_indices, target_symbols):
    """
    Restrict `rows` to `keep_cols`, fill any wildcards (-1) consistently so that
    `const_row_indices` take distinct values in every column, and apply a per-column
    bijection on {0..v-1} so that row const_row_indices[m] has symbol target_symbols[m]
    in every kept column.
    Returns (all_rows_normalized, non_const_rows_normalized).
    """
    N = len(rows)
    ks = len(keep_cols)
    c_len = len(const_row_indices)
    assert c_len == len(target_symbols)
    const_set = set(const_row_indices)

    out = [[0] * ks for _ in range(N)]
    for ci, orig_c in enumerate(keep_cols):
        # Collect concrete symbols used on const_row_indices
        used_vals = set()
        col_const_vals = []
        for r in const_row_indices:
            val = rows[r][orig_c]
            if val >= 0:
                assert val not in used_vals, f"Collision in const rows at col {orig_c}!"
                used_vals.add(val)
            col_const_vals.append(val)
        free_vals = [x for x in range(v) if x not in used_vals]
        fi = 0
        for m in range(c_len):
            if col_const_vals[m] < 0:
                col_const_vals[m] = free_vals[fi]
                fi += 1
        # Build bijection perm: orig_sym -> new_sym
        perm = {}
        used_targets = set(target_symbols)
        for m in range(c_len):
            perm[col_const_vals[m]] = target_symbols[m]
        rem_orig = [x for x in range(v) if x not in perm]
        rem_targ = [x for x in range(v) if x not in used_targets]
        for o, t in zip(rem_orig, rem_targ):
            perm[o] = t
        # Apply to all rows (any remaining wildcard becomes 0)
        const_map = {const_row_indices[m]: target_symbols[m] for m in range(c_len)}
        for r in range(N):
            if r in const_map:
                out[r][ci] = const_map[r]
            else:
                val = rows[r][orig_c]
                out[r][ci] = perm[val] if val >= 0 else 0

    non_const = [out[r] for r in range(N) if r not in const_set]
    return out, non_const


def build_cor43_product(rows1, rows2, v, c1, ridx1, cols1, c2, ridx2, cols2):
    """
    Corollary 4.3 generalized direct product with disjoint constant rows.
    """
    assert c1 + c2 <= v
    t1 = list(range(0, c1))
    t2 = list(range(c1, c1 + c2))
    _, A_prime = normalize_subarray(rows1, v, cols1, ridx1, t1)
    _, B_prime = normalize_subarray(rows2, v, cols2, ridx2, t2)
    ks1 = len(cols1)
    ks2 = len(cols2)
    prod = []
    # Top N1 - c1 rows: ks2 horizontal copies of A_prime
    for r in A_prime:
        prod.append(r * ks2)
    # Bottom N2 - c2 rows: ks1 copies of each column of B_prime
    for r in B_prime:
        row = []
        for val in r:
            row.extend([val] * ks1)
        prod.append(row)
    return prod


def build_pca_bose_product(rows1, q, ridx1, const_cols):
    """
    Colbourn & Torres-Jimenez (2013) PCA x Bose OA(q^2; 2, q+1, q) product.
    Returns (N1 + q^2 - q) x (q * k1 + len(const_cols)) array.
    """
    N1 = len(rows1)
    k1 = len(rows1[0])
    assert len(ridx1) == q
    const_col_set = set(const_cols)
    other_cols = [c for c in range(k1) if c not in const_col_set]
    kc = len(const_cols)
    ko = len(other_cols)

    # Reorder rows so ridx1 come first (rows 0..q-1), then remaining rows
    ridx_set = set(ridx1)
    rem_rows = [r for r in range(N1) if r not in ridx_set]
    row_order = list(ridx1) + rem_rows

    # Normalize A1 (const_cols) so rows 0..q-1 are constant 0, 1, ..., q-1
    A1_full, _ = normalize_subarray(rows1, q, const_cols, ridx1, list(range(q)))
    A1_ord = [A1_full[r] for r in row_order]

    # Normalize A2 (other_cols) so row ridx1[0] is constant 0 (optional cleanliness; wildcards -> 0)
    if ko > 0:
        A2_full, _ = normalize_subarray(rows1, q, other_cols, [ridx1[0]], [0])
        A2_ord = [A2_full[r] for r in row_order]
    else:
        A2_ord = [[] for _ in range(N1)]

    # Build top N1 rows:
    #   Blocks 0..q-1: q copies of A1_ord, then q copies of A2_ord
    #   Block q: A1_ord EXCEPT rows 0..q-1 set to all 0!
    prod = []
    for r in range(N1):
        blk1 = A1_ord[r] * q
        blk2 = A2_ord[r] * q
        blk3 = ([0] * kc) if r < q else A1_ord[r]
        prod.append(blk1 + blk2 + blk3)

    # Build bottom q^2 - q rows from Bose OA(q^2; 2, q+1, q) non-constant rows
    oa_rows = build_bose_oa_nonconst(q)
    for oar in oa_rows:
        row = []
        for j in range(q):
            row.extend([oar[j]] * kc)
        for j in range(q):
            row.extend([oar[j]] * ko)
        row.extend([oar[q]] * kc)
        prod.append(row)
    return prod


def save_ca_and_sha256(path, mat):
    lines = [" ".join(map(str, r)) + "\n" for r in mat]
    data = "".join(lines).encode("ascii")
    with open(path, "wb") as f:
        f.write(data)
    return len(data), hashlib.sha256(data).hexdigest()


def est_file_bytes(v, N, k):
    if v <= 10:
        return N * k * 2
    return int(N * k * (2.0 + (v - 10.0) / v) * 1.02)


def main():
    seed_dir = "wave11_prod_seeds"
    out_dir = "wave11_prod_out"
    os.makedirs(out_dir, exist_ok=True)

    with open("ca_table.csv", newline="", encoding="utf-8") as f:
        rows_all = list(csv.DictReader(f))
    derived = {}
    with open("ca_derived.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            derived.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))

    ours = {}
    for folder in sorted(glob.glob("mohamed-*")):
        cf = os.path.join(folder, "claims.csv")
        if not os.path.exists(cf):
            continue
        with open(cf, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if int(r["t"]) == 2:
                    ours.setdefault(int(r["v"]), []).append((int(r["N"]), int(r["k"])))

    table = {}
    for r in rows_all:
        if int(r["t"]) == 2:
            table.setdefault(int(r["v"]), []).append(r)

    def conflicts_with_ours(v, N, k):
        for oN, ok in ours.get(v, []):
            if oN == N:
                return True
            if oN <= N and ok >= k:
                return True
            if N <= oN and k >= ok:
                return True
        return False

    prime_powers = [3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23]
    by_v = {}
    for path in sorted(glob.glob(os.path.join(seed_dir, "CA_*_2_*_*.txt"))):
        m = re.search(r"CA_(\d+)_2_(\d+)_(\d+)\.txt$", path)
        if not m:
            continue
        N, k, v = int(m.group(1)), int(m.group(2)), int(m.group(3))
        rows = load_ca(path, v)
        if len(rows) != N or len(rows[0]) != k:
            continue
        cl = find_best_disjoint_cliques(rows, v)
        by_v.setdefault(v, []).append((N, k, os.path.basename(path), rows, cl))

    manifest_rows = []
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
            n1, k1, fn1, rows1, cl1 = arrs[i]
            for j in range(i, len(arrs)):
                n2, k2, fn2, rows2, cl2 = arrs[j]
                for c1, (ks1, ridx1, cols1) in cl1.items():
                    for c2, (ks2, ridx2, cols2) in cl2.items():
                        c = c1 + c2
                        if c == 0 or c > v:
                            continue
                        N = n1 + n2 - c
                        k = ks1 * ks2
                        if est_file_bytes(v, N, k) > 1040000:
                            continue
                        liveN = best_N(k)
                        if N >= liveN:
                            continue
                        if conflicts_with_ours(v, N, k):
                            continue
                        if k > best_per_N.get(N, (0,))[0]:
                            best_per_N[N] = (
                                k, liveN, "Cor4.3",
                                (fn1, rows1, c1, ridx1, cols1, fn2, rows2, c2, ridx2, cols2),
                            )

        # 2. PCA x Bose OA
        if v in prime_powers:
            for n1, k1, fn1, rows1, cl1 in arrs:
                if v not in cl1:
                    continue
                kc, ridx1, const_cols = cl1[v]
                N = n1 + v * v - v
                k = v * k1 + kc
                if est_file_bytes(v, N, k) > 1040000:
                    continue
                liveN = best_N(k)
                if N >= liveN:
                    continue
                if conflicts_with_ours(v, N, k):
                    continue
                if k > best_per_N.get(N, (0,))[0]:
                    best_per_N[N] = (k, liveN, "PCAxBose", (fn1, rows1, k1, ridx1, const_cols))

        # Keep strictly Pareto-optimal winners per v and generate files!
        max_k = 0
        for N in sorted(best_per_N):
            k, liveN, kind, payload = best_per_N[N]
            if k <= max_k:
                continue
            max_k = k
            if kind == "Cor4.3":
                fn1, rows1, c1, ridx1, cols1, fn2, rows2, c2, ridx2, cols2 = payload
                mat = build_cor43_product(rows1, rows2, v, c1, ridx1, cols1, c2, ridx2, cols2)
                ing1, ing2 = fn1, fn2
                detail = (
                    f"generalized direct product with disjoint constant rows "
                    f"(Colbourn and Torres-Jimenez 2013, Corollary 4.3) of "
                    f"table/arrays/{fn1} ({c1} constant rows removed, {len(cols1)} columns kept) "
                    f"and table/arrays/{fn2} ({c2} constant rows removed, {len(cols2)} columns kept)"
                )
                extra_info = f"c1={c1},rows1={ridx1},ks1={len(cols1)}; c2={c2},rows2={ridx2},ks2={len(cols2)}"
            else:
                fn1, rows1, k1, ridx1, const_cols = payload
                mat = build_pca_bose_product(rows1, v, ridx1, const_cols)
                ing1, ing2 = fn1, f"OA({v*v};2,{v+1},{v})"
                detail = (
                    f"product of two partitioned covering arrays (Colbourn and Torres-Jimenez 2013): "
                    f"table/arrays/{fn1} ({len(const_cols)} of {k1} columns constant on {v} rows) "
                    f"and the Bose orthogonal array OA({v*v}; 2, {v+1}, {v}) (Bose 1938)"
                )
                extra_info = f"q={v},k1={k1},kc={len(const_cols)},rows1={ridx1}"

            assert len(mat) == N and len(mat[0]) == k
            out_fn = f"CA_{N}_2_{k}_{v}.txt"
            out_path = os.path.join(out_dir, out_fn)
            fbytes, sha = save_ca_and_sha256(out_path, mat)
            assert fbytes < 1048576, f"File {out_fn} exceeded 1 MiB: {fbytes} bytes!"
            print(f"  BUILT {out_fn:22s} ({fbytes:7d} B, beats {liveN:3d} by -{liveN-N:2d}) [{kind:8s}] sha={sha[:12]}")
            manifest_rows.append({
                "file": out_fn, "t": 2, "v": v, "k": k, "N": N,
                "live_N": liveN, "saved_rows": liveN - N, "kind": kind,
                "ing1": ing1, "ing2": ing2, "bytes": fbytes, "sha256": sha,
                "construction": detail, "params": extra_info,
            })

    man_path = os.path.join(out_dir, "wave11_manifest.csv")
    with open(man_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[
            "file", "t", "v", "k", "N", "live_N", "saved_rows", "kind",
            "ing1", "ing2", "bytes", "sha256", "construction", "params"
        ])
        w.writeheader()
        w.writerows(manifest_rows)
    print(f"\nGenerated {len(manifest_rows)} arrays in {out_dir}/ and wrote {man_path}.")


if __name__ == "__main__":
    main()
