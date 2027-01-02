#!/usr/bin/env python3
r"""
Starting lists for k = p + 2 columns over GF(p), p an odd prime (needs numpy and scipy).
Usage: python3 start_lists.py OUTDIR 7 11 13 17 19

Each symbol of column a is given a full horizontal line of AG(2, p), or a Redei-type blocking set
taken from the projective triangle: with its point at infinity on a side (type I, one point on one
pure-b line and two on each of (p - 1)/2 others, the apex sets of Justus Jeserigk) or at a vertex
(type II, (p + 1)/2 points on one pure-b line and one on each of (p - 1)/2 others).
A small integer program chooses the sets. The line d = 0 is completed by a Konig edge colouring.

The skeleton (heavy line d = 0, pure-a and pure-b lines), the type I sets with a common apex, the
integer program that packs them and the vertex splitting with edge colouring follow Justus Jeserigk
(covering-arrays-theory, docs/PHASE8_ARGUMENTE.md sections 1.2 and 1.3, scripts/phase8/ls_pack.py
and scripts/phase8/apex.py). Added here: the type II sets, their place in the packing, and the
overflow absorption on d = 0.
"""
import json
import os
import sys
import time
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds


def chi(x, p):
    x %= p
    return 0 if x == 0 else (1 if pow(x, (p - 1) // 2, p) == 1 else -1)


def konig_edge_color(left_nodes, right_nodes, edges, num_colors):
    L = {u: i for i, u in enumerate(left_nodes)}
    R = {v: i for i, v in enumerate(right_nodes)}
    nL, nR = len(left_nodes), len(right_nodes)
    color_L = [[-1] * num_colors for _ in range(nL)]
    color_R = [[-1] * num_colors for _ in range(nR)]
    edge_col = [-1] * len(edges)
    e_uv = [(L[u], R[v]) for u, v in edges]

    for ei, (u, v) in enumerate(e_uv):
        c_free = -1
        for c in range(num_colors):
            if color_L[u][c] == -1 and color_R[v][c] == -1:
                c_free = c
                break
        if c_free != -1:
            edge_col[ei] = c_free
            color_L[u][c_free] = ei
            color_R[v][c_free] = ei
            continue
        c1 = next(c for c in range(num_colors) if color_L[u][c] == -1)
        c2 = next(c for c in range(num_colors) if color_R[v][c] == -1)
        path = []
        cur_side = 1
        cur_node = v
        cur_c = c1
        while True:
            nxt_e = color_R[cur_node][cur_c] if cur_side == 1 else color_L[cur_node][cur_c]
            if nxt_e == -1:
                break
            path.append(nxt_e)
            eu, ev = e_uv[nxt_e]
            cur_node = eu if cur_side == 1 else ev
            cur_side ^= 1
            cur_c = c2 if cur_c == c1 else c1
        for pe in path:
            pu, pv = e_uv[pe]
            pc = edge_col[pe]
            color_L[pu][pc] = -1
            color_R[pv][pc] = -1
        for pe in path:
            pu, pv = e_uv[pe]
            nc = c2 if edge_col[pe] == c1 else c1
            edge_col[pe] = nc
            color_L[pu][nc] = pe
            color_R[pv][nc] = pe
        assert color_L[u][c1] == -1 and color_R[v][c1] == -1
        edge_col[ei] = c1
        color_L[u][c1] = ei
        color_R[v][c1] = ei
    return edge_col


def build_heavy_line_with_absorption(p, H_a, H_b, A_req, absorb_pairs):
    """
    Build d = 0 using Konig edge-coloring, AND simultaneously absorb as many
    overflow pairs (a_sym, b_ext) as possible into redundant slots on d = 0!
    A slot (a, u) is redundant if we place it in chunk >= 1 for BOTH a AND u
    (i.e. removing it still leaves a with deg >= hb and u with deg >= hb!).

    Specifically: if we want to absorb a list `absorb_pairs = [(a_1, b_1), ...]`,
    for each (a_i, b_i) we pick an available u in 0..p-1 such that:
      - a_i in A_star[u]
      - remaining degree of u after removing (a_i, u) is still >= hb
      - remaining degree of a_i after removing (a_i, u) is still >= hb
    We remove those absorbed edges BEFORE Konig coloring, Konig-color the remaining
    edges with H_b (still min-degree >= hb everywhere!), and add (u, 0, a_i, b_i) directly!
    Returns (reps_d0, remaining_unabsorbed_pairs).
    """
    hb = len(H_b)
    A_star = []
    for u in range(p):
        cur = list(A_req[u])
        if len(cur) < hb:
            cur_set = set(cur)
            for a in H_a:
                if a not in cur_set:
                    cur.append(a)
                    cur_set.add(a)
                    if len(cur) == hb:
                        break
        A_star.append(cur)

    deg_u = [len(A_star[u]) for u in range(p)]
    deg_a = {a: 0 for a in H_a}
    for u in range(p):
        for a in A_star[u]:
            deg_a[a] += 1

    absorbed_edges = set()  # (a, u)
    absorbed_reps = []
    unabsorbed = []
    for a_sym, b_ext in absorb_pairs:
        # Find any u with a_sym in A_star[u], (a_sym, u) not yet absorbed, deg_u[u] > hb, deg_a[a_sym] > hb
        chosen_u = None
        if deg_a.get(a_sym, 0) > hb:
            # Prefer u with largest surplus deg_u[u]
            cands = [u for u in range(p)
                     if deg_u[u] > hb and a_sym in A_star[u] and (a_sym, u) not in absorbed_edges]
            if cands:
                cands.sort(key=lambda u: -deg_u[u])
                chosen_u = cands[0]
        if chosen_u is not None:
            absorbed_edges.add((a_sym, chosen_u))
            deg_u[chosen_u] -= 1
            deg_a[a_sym] -= 1
            absorbed_reps.append((chosen_u, 0, a_sym, b_ext))
        else:
            unabsorbed.append((a_sym, b_ext))

    # Remaining edges all still have deg_u[u] >= hb and deg_a[a] >= hb!
    for u in range(p):
        assert deg_u[u] >= hb
    for a, d in deg_a.items():
        assert d >= hb, f"deg({a})={d} < hb={hb}"

    edges_raw = [(a, u) for u in range(p) for a in A_star[u] if (a, u) not in absorbed_edges]
    a_cnt = {a: 0 for a in H_a}
    u_cnt = {u: 0 for u in range(p)}
    left_nodes = set()
    right_nodes = set()
    split_edges = []
    for a, u in edges_raw:
        la = (a, a_cnt[a] // hb)
        a_cnt[a] += 1
        ru = (u, u_cnt[u] // hb)
        u_cnt[u] += 1
        left_nodes.add(la)
        right_nodes.add(ru)
        split_edges.append((la, ru))

    cols = konig_edge_color(sorted(left_nodes), sorted(right_nodes), split_edges, hb)
    reps = [(u, 0, a, H_b[c]) for (a, u), c in zip(edges_raw, cols)] + absorbed_reps
    return reps, unabsorbed


def verify_MR(p, R):
    if len(R) != len(set(R)):
        return f"duplicates: {len(R)} vs {len(set(R))}"
    if len({(c, d) for c, d, a, b in R}) != p * p:
        return "missing (c,d)"
    if len({(a, b) for c, d, a, b in R}) != p * p:
        return "missing (a,b)"
    for al in range(p):
        if len({((c + al * d) % p, a) for c, d, a, b in R}) != p * p:
            return f"missing (c+{al}*d, a)"
        if len({((c + al * d) % p, b) for c, d, a, b in R}) != p * p:
            return f"missing (c+{al}*d, b)"
    return "OK"


def build_list_v2(p, j, chosen_t1, chosen_t2):
    sq0 = {(x * x) % p for x in range(p)}
    nonsq = [x for x in range(1, p) if x not in sq0]
    n0 = nonsq[0]
    d0 = (-pow(n0, p - 2, p)) % p
    Delta = sorted(pow((s - n0) % p, p - 2, p) for s in sq0)
    Delta_rest = [d for d in Delta if d != d0]
    non_Delta = [d for d in range(1, p) if d not in Delta]

    EB = non_Delta[:j]
    DA = non_Delta[j:]
    DB = Delta + EB
    xa, xb = len(DA), len(DB)
    n1, n2 = len(chosen_t1), len(chosen_t2)
    H_a = list(range(xa, p))
    H_b = list(range(xb, p))
    ha, hb = len(H_a), len(H_b)
    t1_syms = H_a[:n1]
    t2_syms = H_a[n1:n1 + n2]
    full_ha = H_a[n1 + n2:]

    reps = []

    # 1. Pure a-lines DA
    for i, d in enumerate(DA):
        for c in range(p):
            reps.append((c, d, i, c))

    # 2. Pure b-lines DB (collect overflow on d0 to try absorbing on d=0!)
    overflow_d0 = []  # (a_sym, b_d0)
    b_d0 = None
    for idx_b, d in enumerate(DB):
        b_sym = idx_b
        if d in Delta_rest:
            used = {}
            for sym, (f1, f2) in zip(t1_syms, chosen_t1):
                for f in (f1, f2):
                    c = (f * n0 * (d - d0)) % p
                    assert c not in used
                    used[c] = sym
            for sym, (f, sgn) in zip(t2_syms, chosen_t2):
                c = (f * n0 * (d - d0)) % p
                assert c not in used
                used[c] = sym
            free_cs = [c for c in range(p) if c not in used]
            assert len(free_cs) >= len(full_ha)
            for sym, c in zip(full_ha, free_cs):
                used[c] = sym
            for c in free_cs[len(full_ha):]:
                used[c] = H_a[0]
            for c, sym in used.items():
                reps.append((c, d, sym, b_sym))
        elif d == d0:
            b_d0 = b_sym
            if n1 + n2 > 0:
                for sym in t1_syms + t2_syms:
                    reps.append((0, d0, sym, b_sym))
            else:
                reps.append((0, d0, full_ha[0], b_sym))
            pts_on_d0 = {c: [] for c in range(1, p)}
            for sym, (f, sgn) in zip(t2_syms, chosen_t2):
                k = 1 if sgn == 1 else n0
                for t in nonsq:
                    pts_on_d0[(k * t) % p].append(sym)
            empty_cs = [c for c in range(1, p) if not pts_on_d0[c]]
            for idx_f, sym in enumerate(full_ha):
                if idx_f < len(empty_cs):
                    pts_on_d0[empty_cs[idx_f]].append(sym)
                else:
                    # Defer to overflow absorption on d = 0!
                    overflow_d0.append((sym, b_sym))
            for c in range(1, p):
                if not pts_on_d0[c]:
                    pts_on_d0[c].append(H_a[0])
                for sym in pts_on_d0[c]:
                    reps.append((c, d0, sym, b_sym))
        else:
            for c in range(p):
                sym = H_a[c] if c < ha else H_a[0]
                reps.append((c, d, sym, b_sym))

    # 3. Heavy line d = 0 with overflow absorption!
    A_req = []
    for u in range(p):
        req = list(full_ha)
        for sym, (f1, f2) in zip(t1_syms, chosen_t1):
            if chi((u - f1) * (u - f2), p) != -1:
                req.append(sym)
        for sym, (f, sgn) in zip(t2_syms, chosen_t2):
            inv_k = 1 if sgn == 1 else pow(n0, p - 2, p)
            if chi((u - f) * inv_k, p) != -1:
                req.append(sym)
        A_req.append(req)

    reps_d0, unabsorbed = build_heavy_line_with_absorption(p, H_a, H_b, A_req, overflow_d0)
    reps.extend(reps_d0)
    # Any unabsorbed overflow pairs go back onto d0 \ {O}
    for idx_u, (sym, b_sym) in enumerate(unabsorbed):
        target_c = 1 + (idx_u % (p - 1))
        reps.append((target_c, d0, sym, b_sym))

    return reps, len(overflow_d0) - len(unabsorbed), len(unabsorbed)


def optimize_and_build_v2(p, out_dir, time_limit=15.0):
    t0 = time.time()
    sq0 = {(x * x) % p for x in range(p)}
    nonsq = [x for x in range(1, p) if x not in sq0]
    n0 = nonsq[0]
    d0 = (-pow(n0, p - 2, p)) % p

    t1 = [(f1, f2, frozenset(u for u in range(p) if chi((u - f1) * (u - f2), p) == -1))
          for f1 in range(p) for f2 in range(f1 + 1, p)]
    t2 = [(f, sgn, frozenset(u for u in range(p) if chi(u - f, p) == (-1 if sgn == 1 else 1)))
          for f in range(p) for sgn in (1, -1)]
    nt1, nt2 = len(t1), len(t2)

    best = (999999, None)
    for j in range(0, min(4, (p - 3) // 2)):
        xb = (p + 1) // 2 + j
        xa = p - 1 - xb
        ha = p - xa
        hb = p - xb
        cap = ha - hb
        if hb < 1:
            continue
        for n2_sq, n2_ns in [(0, 0), (1, 0), (1, 1)]:
            n2 = n2_sq + n2_ns
            for n1 in range(max(0, xa - 2), xa + 1):
                if n1 + n2 > ha or 2 * n1 + n2 > p:
                    continue
                if n2 == 0:
                    ed0_raw = 0
                elif n2 == 1:
                    ed0_raw = max(0, (ha - n1 - 1) - (p - 1) // 2)
                else:
                    ed0_raw = max(0, ha - n1 - 2)
                apex = max(0, n1 + n2 - 1)

                # With overflow absorption:
                #   m0 = p*ha - gain (where gain = sum_u z[u], z[u] <= cap, so m0 >= p*hb)
                #   surplus on d=0 = m0 - p*hb = p*cap - gain
                #   net_cost_d0_and_ed0 = m0 + max(0, ed0_raw - (m0 - p*hb))
                #                       = max(m0, p*hb + ed0_raw)
                # So minimizing m0 also minimizes the net cost.
                max_gain = min(p * cap, (n1 + n2) * ((p - 1) // 2))
                min_m0 = p * ha - max_gain
                lb_m = (p - 1) * p + apex + max(min_m0, p * hb + ed0_raw)
                if lb_m >= best[0]:
                    continue

                nvars = nt1 + nt2 + p
                c_obj = np.zeros(nvars)
                c_obj[nt1 + nt2:] = -1.0

                rows_M, lbs, ubs = [], [], []
                r = np.zeros(nvars); r[:nt1] = 1.0
                rows_M.append(r); lbs.append(n1); ubs.append(n1)
                r = np.zeros(nvars)
                for i, (_, sgn, _) in enumerate(t2):
                    if sgn == 1: r[nt1 + i] = 1.0
                rows_M.append(r); lbs.append(n2_sq); ubs.append(n2_sq)
                r = np.zeros(nvars)
                for i, (_, sgn, _) in enumerate(t2):
                    if sgn == -1: r[nt1 + i] = 1.0
                rows_M.append(r); lbs.append(n2_ns); ubs.append(n2_ns)
                for f in range(p):
                    r = np.zeros(nvars)
                    for i, (f1, f2, _) in enumerate(t1):
                        if f == f1 or f == f2: r[i] = 1.0
                    for i, (ff, _, _) in enumerate(t2):
                        if f == ff: r[nt1 + i] = 1.0
                    rows_M.append(r); lbs.append(0.0); ubs.append(1.0)
                for u in range(p):
                    r = np.zeros(nvars); r[nt1 + nt2 + u] = 1.0
                    for i, (_, _, dels) in enumerate(t1):
                        if u in dels: r[i] = -1.0
                    for i, (_, _, dels) in enumerate(t2):
                        if u in dels: r[nt1 + i] = -1.0
                    rows_M.append(r); lbs.append(-np.inf); ubs.append(0.0)

                b_lo = np.zeros(nvars)
                b_hi = np.concatenate([np.ones(nt1 + nt2), np.full(p, cap)])
                res = milp(c=c_obj, integrality=np.ones(nvars),
                           bounds=Bounds(b_lo, b_hi),
                           constraints=LinearConstraint(np.array(rows_M), lb=np.array(lbs), ub=np.array(ubs)),
                           options={'time_limit': time_limit})
                if res.x is not None:
                    gain = int(round(-res.fun))
                    m0 = p * ha - gain
                    m_tot = (p - 1) * p + apex + max(m0, p * hb + ed0_raw)
                    if m_tot < best[0]:
                        c1 = [(t1[i][0], t1[i][1]) for i in range(nt1) if res.x[i] > 0.5]
                        c2 = [(t2[i][0], t2[i][1]) for i in range(nt2) if res.x[nt1 + i] > 0.5]
                        best = (m_tot, (j, n1, n2_sq, n2_ns, gain, apex, ed0_raw, m0, c1, c2))

    m_tot, info = best
    j, n1, n2_sq, n2_ns, gain, apex, ed0_raw, m0, c1, c2 = info
    R, n_abs, n_unabs = build_list_v2(p, j, c1, c2)
    status = verify_MR(p, R)
    assert status == "OK", f"Verification failed for p={p}: {status}"
    assert len(R) == m_tot, f"Size mismatch: {len(R)} vs {m_tot}"

    os.makedirs(out_dir, exist_ok=True)
    rep_path = os.path.join(out_dir, f"R_q{p}_alg2_m{m_tot}.txt")
    with open(rep_path, "w") as fh:
        for r in R:
            fh.write(" ".join(map(str, r)) + "\n")
    cert_path = os.path.join(out_dir, f"cert_q{p}_alg2_m{m_tot}.json")
    cert = {
        "q": p, "m": m_tot, "ratio": round(m_tot / (p * p), 6),
        "construction": "unified_type1_type2_redei_konig_overflow_absorption",
        "n0": n0, "d0": d0, "j": j,
        "n_type1": n1, "n_type2_sq": n2_sq, "n_type2_ns": n2_ns,
        "gain": gain, "m0": m0, "apex_extra": apex,
        "ed0_raw": ed0_raw, "ed0_absorbed": n_abs, "ed0_remaining": n_unabs,
        "type1_feet": c1, "type2_feet_sgn": c2,
        "MR_check": status, "elapsed_s": round(time.time() - t0, 2)
    }
    with open(cert_path, "w") as fh:
        json.dump(cert, fh, indent=2)
    print(f"p={p:>2}: BUILT & VERIFIED |R|={m_tot:>4} (ratio={m_tot/p**2:.4f}) j={j} n1={n1} n2={n2_sq}+{n2_ns} "
          f"gain={gain} m0={m0} ap={apex} ed0={ed0_raw}(abs={n_abs},rem={n_unabs}) check={status} ({cert['elapsed_s']}s)")
    return cert


if __name__ == "__main__":
    out_dir = sys.argv[1]
    primes = [int(x) for x in sys.argv[2:]] if len(sys.argv) > 2 else [7, 11, 13, 17, 19, 23, 29, 31]
    for p in primes:
        optimize_and_build_v2(p, out_dir, time_limit=15.0)
