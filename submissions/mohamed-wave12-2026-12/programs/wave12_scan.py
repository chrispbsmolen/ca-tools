#!/usr/bin/env python3
"""Fast Wave 12 cascade scanner: Corollary 4.3 + PCA x Bose OA + General PCA x PCA with 1-swap refinement."""

import csv
import glob
import os
import re
import time


def load_ca(path, v):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            rows.append([int(tok) if (tok.isdigit() and int(tok) < v) else -1 for tok in s.split()])
    return rows


def find_cliques_and_pca(rows, v):
    N = len(rows)
    k = len(rows[0])
    all_mask = (1 << k) - 1
    res = {0: (k, [], all_mask), 1: (k, [0], all_mask)}
    pca_profiles = []
    if N > 700 or (N > 450 and k > 1500):
        return res, pca_profiles

    masks = [[0] * v for _ in range(N)]
    for r in range(N):
        row = rows[r]
        rm = masks[r]
        for c, val in enumerate(row):
            if val >= 0:
                rm[val] |= (1 << c)

    # 1. Bounded exact max clique on full-disjointness (capped at 15,000 nodes so it NEVER hangs!)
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
    steps = [0]

    def bk(R, P):
        nonlocal best_full
        steps[0] += 1
        if steps[0] > 15000:
            return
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
            if len(best_full) == v or steps[0] > 15000:
                return

    if any(full_adj):
        # Order vertices by degree descending for fast clique discovery
        active = 0
        for r in range(N):
            if full_adj[r]:
                active |= (1 << r)
        bk([], active)
    for c in range(2, len(best_full) + 1):
        res[c] = (k, best_full[:c], all_mask)

    def eval_set(S):
        S_sym = [0] * v
        good = all_mask
        for r in S:
            mr = masks[r]
            cm = 0
            for s in range(v):
                cm |= (mr[s] & S_sym[s])
                S_sym[s] |= mr[s]
            good &= ~cm
        return good.bit_count(), good

    def eval_pca_const1(S, disj_mask):
        S_sym = [0] * v
        for r in S:
            mr = masks[r]
            for s in range(v):
                S_sym[s] |= mr[s]
        seen1 = 0
        seen2 = 0
        for s in range(v):
            seen2 |= (seen1 & S_sym[s])
            seen1 |= S_sym[s]
        const1_mask = (all_mask & ~seen2) & ~disj_mask
        return const1_mask.bit_count(), const1_mask

    # 2. Greedy from start rows (all N if N<=260, else deterministic stride of 140 start rows)
    starts = list(range(N)) if N <= 260 else list(range(0, N, max(1, N // 140)))
    for r0 in starts:
        S = [r0]
        S_sym = list(masks[r0])
        good = all_mask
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
            if best_cnt > res.get(step, (0, [], 0))[0]:
                res[step] = (best_cnt, list(S), good)

    # 3. Fast 1-swap refinement on every best clique c = 2..v (capped at 4 passes)
    for c in range(2, v + 1):
        if c not in res:
            continue
        cnt, S, gm = res[c]
        if cnt == k:
            continue
        S = list(S)
        for _ in range(4):
            improved = False
            for idx in range(c):
                others = S[:idx] + S[idx + 1:]
                o_sym = [0] * v
                o_good = all_mask
                used_set = set(S)
                for r in others:
                    mr = masks[r]
                    cm = 0
                    for s in range(v):
                        cm |= (mr[s] & o_sym[s])
                        o_sym[s] |= mr[s]
                    o_good &= ~cm
                if o_good.bit_count() <= cnt:
                    continue
                best_r = -1
                best_c = cnt
                best_g = gm
                for r in range(N):
                    if r in used_set:
                        continue
                    mr = masks[r]
                    cm = 0
                    for s in range(v):
                        cm |= (mr[s] & o_sym[s])
                    ng = o_good & ~cm
                    nc = ng.bit_count()
                    if nc > best_c:
                        best_c = nc
                        best_r = r
                        best_g = ng
                if best_r >= 0:
                    S[idx] = best_r
                    cnt = best_c
                    gm = best_g
                    res[c] = (cnt, list(S), gm)
                    improved = True
                    break
            if not improved:
                break

    # 4. PCA (k_disj, k_const1) profiles on v-row sets (including constant-column induced v-row sets!)
    checked_sets = set()
    cand_v_sets = []
    if v in res:
        cand_v_sets.append(tuple(sorted(res[v][1])))
    # Also check rows 0..v-1 (where PCA products put their constant rows!)
    if N >= v:
        cand_v_sets.append(tuple(range(v)))
    if k <= 300:
        for col in range(k):
            by_s = [[] for _ in range(v)]
            for r in range(N):
                val = rows[r][col]
                if val >= 0:
                    by_s[val].append(r)
            for s in range(v):
                if len(by_s[s]) == v:
                    cand_v_sets.append(tuple(by_s[s]))
    for tup in cand_v_sets:
        if tup in checked_sets:
            continue
        checked_sets.add(tup)
        kd, dm = eval_set(tup)
        kc1, c1m = eval_pca_const1(tup, dm)
        if kc1 > 0 and kd > 0:
            pca_profiles.append((kd, kc1, list(tup)))
    pca_profiles.sort(key=lambda x: (-x[0], -x[1]))
    pareto_pca = []
    max_c1 = 0
    for kd, kc1, rlist in pca_profiles:
        if kc1 > max_c1:
            max_c1 = kc1
            pareto_pca.append((kd, kc1, rlist))
    return res, pareto_pca


def est_bytes(v, N, k):
    if v <= 10:
        return N * k * 2
    return int(N * k * (2.0 + (v - 10.0) / v) * 1.02)


def main():
    t0 = time.time()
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
            if oN == N:
                return True
            if oN <= N and ok >= k:
                return True
            if N <= oN and k >= ok:
                return True
        return False

    by_v = {}
    files = sorted(glob.glob("wave12_prod_seeds/CA_*_2_*_*.txt"))
    for idx, path in enumerate(files):
        m = re.search(r"CA_(\d+)_2_(\d+)_(\d+)\.txt$", path)
        if not m:
            continue
        N, k, v = int(m.group(1)), int(m.group(2)), int(m.group(3))
        rows = load_ca(path, v)
        if len(rows) != N or len(rows[0]) != k:
            continue
        cl, pca = find_cliques_and_pca(rows, v)
        by_v.setdefault(v, []).append((N, k, os.path.basename(path), cl, pca))
        if (idx + 1) % 30 == 0:
            print(f"  analyzed {idx+1}/{len(files)} arrays ({time.time()-t0:.1f}s)...", flush=True)
    print(f"Analyzed {sum(len(x) for x in by_v.values())} arrays in {time.time()-t0:.1f}s.", flush=True)

    prime_powers = [3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23]
    print("\n================ WAVE 12 CASCADE PRODUCT RECORDS (COR 4.3 + PCA x BOSE + PCA x PCA) ================")
    grand = 0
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
            n1, k1, fn1, cl1, _ = arrs[i]
            for j in range(i, len(arrs)):
                n2, k2, fn2, cl2, _ = arrs[j]
                for c1, (ks1, _, _) in cl1.items():
                    for c2, (ks2, _, _) in cl2.items():
                        c = c1 + c2
                        if c == 0 or c > v:
                            continue
                        N = n1 + n2 - c
                        k = ks1 * ks2
                        if est_bytes(v, N, k) > 1040000:
                            continue
                        liveN = best_N(k)
                        if N >= liveN:
                            continue
                        if conflicts_pending(v, N, k):
                            continue
                        if k > best_per_N.get(N, (0,))[0]:
                            best_per_N[N] = (k, liveN - N, liveN, "Cor4.3", f"{fn1}(c={c1},ks={ks1}) x {fn2}(c={c2},ks={ks2})")

        # 2. PCA x Bose OA
        if v in prime_powers:
            for n1, k1, fn1, cl1, _ in arrs:
                if v not in cl1:
                    continue
                kc, _, _ = cl1[v]
                N = n1 + v * v - v
                k = v * k1 + kc
                if est_bytes(v, N, k) > 1040000:
                    continue
                liveN = best_N(k)
                if N >= liveN:
                    continue
                if conflicts_pending(v, N, k):
                    continue
                if k > best_per_N.get(N, (0,))[0]:
                    best_per_N[N] = (k, liveN - N, liveN, "PCAxBose", f"{fn1}(k={k1},c{v}={kc}) x OA({v*v};2,{v+1},{v})")

        # 3. General PCA(A) x PCA(B)
        for n1, k1, fn1, cl1, _ in arrs:
            if v not in cl1:
                continue
            kc1, _, _ = cl1[v]
            for n2, k2, fn2, _, pca2 in arrs:
                for kd2, kc2_1, _ in pca2:
                    N = n1 + n2 - v
                    k = kd2 * k1 + kc2_1 * kc1
                    if est_bytes(v, N, k) > 1040000:
                        continue
                    liveN = best_N(k)
                    if N >= liveN:
                        continue
                    if conflicts_pending(v, N, k):
                        continue
                    if k > best_per_N.get(N, (0,))[0]:
                        best_per_N[N] = (k, liveN - N, liveN, "PCAxPCA", f"{fn1}(k={k1},c{v}={kc1}) x {fn2}(kd={kd2},c1={kc2_1})")

        if best_per_N:
            pareto = []
            max_k = 0
            for N in sorted(best_per_N):
                k, beat, liveN, kind, desc = best_per_N[N]
                if k > max_k:
                    max_k = k
                    pareto.append((N, k, beat, liveN, kind, desc))
            print(f"\n*** v={v}: {len(pareto)} WAVE 12 PARETO CASCADE RECORDS! ***")
            for N, k, beat, liveN, kind, desc in pareto:
                kb = est_bytes(v, N, k) / 1024.0
                print(f"  CA({N:3d}; 2, {k:5d}, {v:2d}) [-{beat:2d} rows vs {liveN:3d}, ~{kb:5.0f} KB] [{kind:8s}] {desc}")
                grand += 1
    print(f"\nGRAND TOTAL WAVE 12 CASCADE PRODUCT RECORDS: {grand}")


if __name__ == "__main__":
    main()
