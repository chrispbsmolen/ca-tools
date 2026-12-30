#!/usr/bin/env python3
"""
Wave 26 Higher-Strength Construction Certificate Generator (`powercz-1`, Colbourn & Zhou 2012,
Theorem 2.2 + Lemma 2.3) featuring tau-stratified multi-species quilting across strengths
t = 3, 5, 6 and alphabets v = 2, 3, 4, 6.

In Lemma 2.3, every species S of size t over v symbols must be declared in at least
(e - 1) * tau(S) + 1 rows of the hash family. Beyond constant-row stripping (tau = 0 needs
only 1 block), higher-tau blocks (e.g., rainbow (1,1,1) for t=3; weight-3 and weights [2,4]
for t=6,v=2; (2,2,2) and tau>=11 for t=6,v=3; tau=9 for t=5,v=4) are replaced by compact
bespoke tau-quilting arrays built via group-orbit set cover (Wave26OrbitQuilt.cs) and
PAWS breakout-weighted focused tabu row-reduction (Wave26TauQuilt.cs).

Every certificate is verified locally with tools/construction_cert.py and
tools/check_constructions.py --light (zero Torres-Jimenez ingredients, zero open-PR conflicts,
N * k <= 10^9).
"""

import csv
import glob
import gzip
import hashlib
import json
import math
import os
import shutil
import sys
import urllib.request

BASE_URL = "https://raw.githubusercontent.com/chrispbsmolen/ca-tools/main/"
LOCAL_REPO = os.path.abspath("ca_tools_local")
LOCAL_TABLE = os.path.join(LOCAL_REPO, "table")
QA_DIR = os.path.abspath("wave26_qa")
SUB_SLUG = "mohamed-wave26-2026-12"
SUB_DIR = os.path.abspath(SUB_SLUG)

sys.path.insert(0, os.path.join(LOCAL_REPO, "tools"))
import check_constructions as chk
import construction_cert as cc
import provenance

FIELD_INFO = {
    11:  (11, 1, None),
    13:  (13, 1, None),
    19:  (19, 1, None),
    23:  (23, 1, None),
    31:  (31, 1, None),
    43:  (43, 1, None),
    121: (11, 2, [1, 0, 1]),  # x^2 + 1 irreducible over GF(11) since 11 == 3 (mod 4)
}

# Verified creator attribution for starting table arrays (resolved from submissions/*/claims.csv)
CREATORS = {
    "CA_45_3_14_3.txt": "Christopher Smolen",
    "CA_128_3_32_4.txt": "Giovanni Arangio",
    "CA_725_3_122_6.txt": "Christopher Smolen (the starting array CA(726; 3, 122, 6)), Bai XunDi (the post-optimisation)",
    "CA_64_5_14_2.txt": "Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010 (via Aaron Dwyer's CA_Database)",
    "CA_136_5_68_2.txt": "Christopher Smolen",
    "CA_4489_5_23_4.txt": "Jack Yuan",
    "CA_260_6_19_2.txt": "Ossama Moustafa",
    "CA_492_6_43_2.txt": "Ossama Moustafa",
    "CA_3620_6_19_3.txt": "Jack Yuan",
}


def ensure_file(gref):
    dst = os.path.join(LOCAL_REPO, gref.replace("/", os.sep))
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return dst
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    urllib.request.urlretrieve(BASE_URL + gref, dst)
    return dst


def load_ca(path):
    op = gzip.open if path.endswith(".gz") else open
    rows = []
    with op(path, "rt", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            rows.append([int(x) for x in s.split()])
    return rows


def find_max_disjoint_clique(rows, v, col_cap):
    N = len(rows)
    masks = [[0] * v for _ in range(N)]
    for r in range(N):
        rm = masks[r]
        row = rows[r]
        for c in range(col_cap):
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
    best = []
    for r in range(N):
        if adj[r].bit_count() + 1 <= len(best):
            continue
        clq = [r]
        cand = adj[r]
        while cand:
            bu, bd, tmp = -1, -1, cand
            while tmp:
                lsb = tmp & -tmp
                u = lsb.bit_length() - 1
                tmp ^= lsb
                dg = (cand & adj[u]).bit_count()
                if dg > bd:
                    bd, bu = dg, u
            clq.append(bu)
            cand &= adj[bu]
        if len(clq) > len(best):
            best = clq
            if len(best) >= v:
                return sorted(best[:v])
    return sorted(best[:v])


def relabel_and_strip(rows, v, q):
    trunc = [r[:q] for r in rows]
    clq = find_max_disjoint_clique(trunc, v, q)
    d = len(clq)
    if d == 0:
        return trunc, trunc, 0
    perms = []
    for c in range(q):
        p = {}
        used = set()
        for s, r_idx in enumerate(clq):
            val = trunc[r_idx][c]
            p[val] = s
            used.add(val)
        for s_out, val in zip(range(d, v), [x for x in range(v) if x not in used]):
            p[val] = s_out
        perms.append(p)
    clq_set = set(clq)
    full_rel, stripped = [], []
    for r_idx, row in enumerate(trunc):
        nr = [perms[c][row[c]] for c in range(q)]
        full_rel.append(nr)
        if r_idx not in clq_set:
            stripped.append(nr)
    return full_rel, stripped, d


def write_matrix_file(path, rows):
    text = "".join(" ".join(map(str, r)) + "\n" for r in rows)
    raw = text.encode("ascii")
    with open(path, "wb") as f:
        f.write(raw)
    return hashlib.sha256(raw).hexdigest(), len(raw)


def covers_for_tau_ge(t, v, tau_min):
    if tau_min == 0:
        return {"all": True}
    if v == 2:
        # For v=2, tau(w, t-w) = w*(t-w), which is unimodal in w -> interval [lo, hi]
        ws = [w for w in range(t + 1) if w * (t - w) >= tau_min]
        return {"weights": [min(ws), max(ws)]}
    sps = [list(sp) for sp in cc.species_list(t, v) if cc.tau(sp) >= tau_min]
    return {"species": sps}


def find_best_qa(t, v, q, tau_min):
    """Pick the smallest pre-solved verified QA file in wave26_qa/ matching (t, v, q, tau_min)."""
    pat = os.path.join(QA_DIR, f"*_t{t}_v{v}_q{q}_tau{tau_min}*.txt")
    cands = []
    for p in glob.glob(pat):
        # ensure exact tau_min match (e.g., tau1 doesn't match tau11)
        bn = os.path.basename(p)
        tag = f"_t{t}_v{v}_q{q}_tau{tau_min}"
        idx = bn.find(tag)
        if idx < 0:
            continue
        after = bn[idx + len(tag):]
        if after and after[0].isdigit():
            continue
        rows = load_ca(p)
        if rows and len(rows[0]) == q:
            cands.append((len(rows), p, rows))
    if not cands:
        return None
    cands.sort(key=lambda x: x[0])
    return cands[0]  # (N_qa, path, rows)


def normalize_builds_on(bstr, extra_refs):
    out = ["power-cz2012"]
    seen = set(out)
    for tok in (bstr or "").split(";"):
        tok = tok.strip()
        if not tok:
            continue
        if tok.startswith("new http"):
            tok = "from " + tok[4:]
        if tok not in seen:
            seen.add(tok)
            out.append(tok)
    for tok in extra_refs:
        if tok not in seen:
            seen.add(tok)
            out.append(tok)
    return ";".join(out)


def main():
    with open(os.path.join(LOCAL_TABLE, "ca_table.csv"), newline="", encoding="utf-8") as f:
        tab = list(csv.DictReader(f))
    with open(os.path.join(LOCAL_TABLE, "ca_frame.csv"), newline="", encoding="utf-8") as f:
        frm = list(csv.DictReader(f))
    derived = {}
    with open(os.path.join(LOCAL_TABLE, "derived.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            derived.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))

    oe = json.load(open("open_prs_wave26.json", encoding="utf-8"))

    def conflicts_open(t, v, N, k):
        for oN, ok, pr in oe.get(f"{t},{v}", []):
            if oN == N or (oN <= N and ok >= k) or (N <= oN and k >= ok):
                return pr
        return None

    tab_all, ver_by_key = {}, {}
    for r in tab:
        t, v, k, N = int(r["t"]), int(r["v"]), int(r["k"]), int(r["N"])
        tab_all.setdefault((t, v), []).append((k, N))
        sh = (r.get("array_sha256") or "").strip().lower()
        if r.get("tier") == "VERIFIED" and sh:
            ver_by_key[(t, v, k, N)] = (sh, r.get("notes") or "", r.get("builds_on") or "")

    live_front = {}
    for (t, v) in set(tab_all) | set(derived):
        pts = tab_all.get((t, v), []) + derived.get((t, v), [])
        best_at_N = {}
        for kk, nn in pts:
            if kk > best_at_N.get(nn, 0):
                best_at_N[nn] = kk
        fr, mk = [], 0
        for nn in sorted(best_at_N):
            if best_at_N[nn] > mk:
                mk = best_at_N[nn]
                fr.append((nn, mk))
        live_front[(t, v)] = fr

    def best_N_live(t, v, k):
        for nn, mk in live_front.get((t, v), []):
            if mk >= k:
                return nn
        return None

    ver_by_bn = {}
    for fr in frm:
        if fr["get"] != "file":
            continue
        t, v, k, N = int(fr["t"]), int(fr["v"]), int(fr["k"]), int(fr["N"])
        info = ver_by_key.get((t, v, k, N))
        if not info:
            continue
        bn = os.path.basename(fr["get_ref"])
        if provenance.TJ_DATA.search(chk.manifest_source(bn)):
            continue
        ver_by_bn[bn] = {"t": t, "v": v, "k": k, "N": N, "gref": fr["get_ref"], "sha": info[0], "builds": info[2]}

    # Wave 26 specs:
    # (t, v, e, q, base_bn, use_strip, hi_taus_to_try, allow_col_limit)
    # Note: for t=5,v=4,q=23 we keep use_strip=False so the 17 lower blocks use pure "table"
    # (zero quilting check time) and ONLY the 2 tau=9 blocks use a bespoke file ingredient!
    specs = [
        (3, 3, 4, 11,  "CA_45_3_14_3.txt",   True,  [3],      False),
        (3, 4, 3, 31,  "CA_128_3_32_4.txt",  True,  [3],      False),
        (3, 6, 2, 121, "CA_725_3_122_6.txt", True,  [3],      False),
        (5, 2, 3, 13,  "CA_64_5_14_2.txt",   True,  [6],      False),
        (5, 2, 3, 43,  "CA_136_5_68_2.txt",  True,  [],       False),  # keep N=1744 > PR#498 (1742)
        (5, 4, 3, 23,  "CA_4489_5_23_4.txt", False, [9],      True),   # column_limit <= 10^9, saves -3817+!
        (6, 2, 3, 19,  "CA_260_6_19_2.txt",  True,  [8, 9],   False),  # saves -70+ rows!
        (6, 2, 3, 43,  "CA_492_6_43_2.txt",  False, [],       False),  # pure table, -4 rows
        (6, 3, 2, 19,  "CA_3620_6_19_3.txt", True,  [11, 12], False),  # saves -1,440+ rows!
    ]

    if os.path.exists(SUB_DIR):
        shutil.rmtree(SUB_DIR)
    os.makedirs(os.path.join(SUB_DIR, "programs"), exist_ok=True)
    shutil.copyfile(os.path.abspath(__file__), os.path.join(SUB_DIR, "programs", "wave26_build_powercz.py"))
    shutil.copyfile(os.path.abspath("Wave26TauQuilt.cs"), os.path.join(SUB_DIR, "programs", "Wave26TauQuilt.cs"))
    shutil.copyfile(os.path.abspath("Wave26OrbitQuilt.cs"), os.path.join(SUB_DIR, "programs", "Wave26OrbitQuilt.cs"))

    csv_rows, how_rows = [], []
    creators_used = {}
    built_ok = 0
    total_entries = 0

    for (t, v, e, q, base_bn, use_strip, hi_taus, allow_col_limit) in specs:
        assert base_bn in ver_by_bn, f"Missing or TJ base array: {base_bn}"
        ing_f = ver_by_bn[base_bn]
        assert not provenance.TJ_DATA.search(chk.manifest_source(base_bn)), f"Rule 6 fail: {base_bn}"
        dst_ing = ensure_file(ing_f["gref"])

        sps = cc.species_list(t, v)
        taus = sorted(set(cc.tau(sp) for sp in sps))
        tm = taus[-1]
        M = (e - 1) * tm + 1
        assert M <= q + 1

        # Determine blocks needed for each tau tier:
        # Block 0 covers tau >= 0 ("all").
        # For each tau level tau_i in taus[1:], Lemma 2.3 needs >= (e-1)*tau_i + 1 rows covering species with tau == tau_i.
        # Equivalently, if block index j (0..M-1) covers all species with tau >= tau_threshold(j):
        #   j = 0 -> tau >= 0
        #   j in [1 .. (e-1)*taus[1]] -> tau >= taus[1]
        #   j in [(e-1)*taus[r-1]+1 .. (e-1)*taus[r]] -> tau >= taus[r]
        block_tau_min = [0]
        for r_idx in range(1, len(taus)):
            prev_t = taus[r_idx - 1]
            cur_t = taus[r_idx]
            cnt = (e - 1) * (cur_t - prev_t)
            block_tau_min.extend([cur_t] * cnt)
        assert len(block_tau_min) == M

        # Prepare base ingredients ("full" and optional "strip")
        ingredients = {}
        extra_refs = set()
        tier_ing = {}  # tau_min -> (ing_name, N_rows)

        if ing_f["k"] == q:
            ingredients["full"] = {"table": ing_f["sha"], "covers": {"all": True}}
            N_full = ing_f["N"]
        else:
            rows_raw = load_ca(dst_ing)
            full_q, strip_q, d_clq = relabel_and_strip(rows_raw, v, q)
            fn_full = f"ing_full_t{t}_v{v}_q{q}.txt"
            sh_full, sz_full = write_matrix_file(os.path.join(SUB_DIR, fn_full), full_q)
            assert sz_full < 1024 * 1024
            ingredients["full"] = {"file": fn_full, "sha256": sh_full, "covers": {"all": True}}
            N_full = len(full_q)
        tier_ing[0] = ("full", N_full)

        if use_strip:
            rows_raw = load_ca(dst_ing)
            full_q, strip_q, d_clq = relabel_and_strip(rows_raw, v, q)
            if d_clq > 0:
                fn_st = f"ing_strip_t{t}_v{v}_q{q}.txt"
                sh_st, sz_st = write_matrix_file(os.path.join(SUB_DIR, fn_st), strip_q)
                assert sz_st < 1024 * 1024
                ingredients["strip"] = {"file": fn_st, "sha256": sh_st, "covers": covers_for_tau_ge(t, v, taus[1])}
                tier_ing[taus[1]] = ("strip", len(strip_q))
            else:
                tier_ing[taus[1]] = ("full", N_full)
        else:
            tier_ing[taus[1]] = ("full", N_full)

        # Load any bespoke hi-tau quilting arrays that strictly beat the lower tier!
        best_so_far_name, best_so_far_N = tier_ing[taus[1]]
        tier_desc_parts = []
        if best_so_far_name == "strip":
            tier_desc_parts.append(f"strip N={best_so_far_N}")
        for ti in taus[2:]:
            cand = find_best_qa(t, v, q, ti) if ti in hi_taus else None
            if cand is not None and cand[0] < best_so_far_N:
                N_qa, qa_path, qa_rows = cand
                ing_name = f"tau{ti}"
                fn_qa = f"ing_tau{ti}_t{t}_v{v}_q{q}.txt"
                sh_qa, sz_qa = write_matrix_file(os.path.join(SUB_DIR, fn_qa), qa_rows)
                assert sz_qa < 1024 * 1024
                ingredients[ing_name] = {"file": fn_qa, "sha256": sh_qa, "covers": covers_for_tau_ge(t, v, ti)}
                tier_ing[ti] = (ing_name, N_qa)
                best_so_far_name, best_so_far_N = ing_name, N_qa
                tier_desc_parts.append(f"tau>={ti} N={N_qa}")
                bn_qa = os.path.basename(qa_path)
                if any(tok in bn_qa for tok in ("orb", "o2", "o3")) or (t, v, q) in ((6, 3, 19), (5, 4, 23)):
                    extra_refs.add("group-ms2005")
                if any(tok in bn_qa for tok in ("paws", "w26", "best", "seed", "test")):
                    extra_refs.add("tabu-n2004")
            else:
                tier_ing[ti] = (best_so_far_name, best_so_far_N)

        # Assign family rows
        pts = list(range(min(M, q))) + (["inf"] if M == q + 1 else [])
        fam_rows = []
        N_out = 0
        used_ings = set()
        for j, pt in enumerate(pts):
            ing_name, ing_N = tier_ing[block_tau_min[j]]
            fam_rows.append({"point": pt, "forbidden": [], "ingredient": ing_name})
            N_out += ing_N
            used_ings.add(ing_name)

        # Remove any unused ingredients from dict + disk
        for name in list(ingredients.keys()):
            if name not in used_ings:
                if "file" in ingredients[name]:
                    fp = os.path.join(SUB_DIR, ingredients[name]["file"])
                    if os.path.exists(fp):
                        os.remove(fp)
                del ingredients[name]

        k_out = q ** e
        col_limit = None
        if N_out * k_out > 10**9:
            if allow_col_limit:
                col_limit = (10**9 - 1) // N_out
                k_out = col_limit
            else:
                print(f"  SKIP (t={t}, v={v}, q={q}): N*k={N_out*k_out} > 10^9", flush=True)
                for ing in ingredients.values():
                    if "file" in ing and os.path.exists(os.path.join(SUB_DIR, ing["file"])):
                        os.remove(os.path.join(SUB_DIR, ing["file"]))
                continue

        live = best_N_live(t, v, k_out)
        conf = conflicts_open(t, v, N_out, k_out)
        if live is None or N_out >= live or conf is not None:
            print(f"  SKIP CA({N_out}; {t}, {k_out}, {v}): live={live}, conflict={conf}", flush=True)
            for ing in ingredients.values():
                if "file" in ing and os.path.exists(os.path.join(SUB_DIR, ing["file"])):
                    os.remove(os.path.join(SUB_DIR, ing["file"]))
            continue

        beat = live - N_out
        p_prime, m_deg, mod_poly = FIELD_INFO[q]
        field_obj = {"q": q, "p": p_prime, "m": m_deg}
        if mod_poly is not None:
            field_obj["modulus"] = mod_poly

        fam_obj = {"type": "reed-solomon", "rows": fam_rows}
        if col_limit is not None:
            fam_obj["column_limit"] = col_limit

        strat_str = (", ".join(tier_desc_parts)) if tier_desc_parts else "pure table"
        mode_desc = f"RS(GF({q}), e={e}, M={M}; {strat_str})"
        cert_name = f"CA_{N_out}_{t}_{k_out}_{v}.cert.json"
        cert_path = os.path.join(SUB_DIR, cert_name)
        cert_obj = {
            "format": "construction-cert-1",
            "construction": "powercz-1",
            "t": t, "v": v, "e": e,
            "field": field_obj,
            "family": fam_obj,
            "ingredients": ingredients,
            "expected": {"N": N_out, "k": k_out, "array_sha256": "0" * 64},
            "notes": f"Wave 26 tau-stratified powercz-1 ({mode_desc}) from table/arrays/{base_bn}; saves -{beat} rows vs live N={live}.",
        }
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert_obj, f, indent=2)
            f.write("\n")

        # Assemble to compute exact canonical SHA-256
        c_obj = cc.load_certificate(cert_path, LOCAL_TABLE)
        cc.build_family(c_obj)
        cc.assemble(c_obj, write=None)
        assert c_obj["N"] == N_out and c_obj["k"] == k_out
        cert_obj["expected"]["array_sha256"] = c_obj["sha256"]
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cert_obj, f, indent=2)
            f.write("\n")

        res = cc.run(cert_path, None, None, LOCAL_TABLE)
        if not res["ok"]:
            print(f"  FAIL OFFICIAL CHECK {cert_name}: {res['failures']}", flush=True)
            os.remove(cert_path)
            continue

        built_ok += 1
        total_entries += N_out * k_out
        cred_str = CREATORS[base_bn]
        creators_used.setdefault(cred_str, set()).add(base_bn)
        bo = normalize_builds_on(ing_f["builds"], sorted(extra_refs))
        csv_rows.append({
            "t": t, "v": v, "k": k_out, "N": N_out, "file": cert_name,
            "source_detail": f"programs/wave26_build_powercz.py, programs/Wave26OrbitQuilt.cs, and programs/Wave26TauQuilt.cs in this submission folder ({mode_desc} from table/arrays/{base_bn})",
            "construction": f"Tau-stratified power construction of Colbourn and Zhou 2012 (Theorem 2.2, Lemma 2.3; powercz-1 {mode_desc}) from table/arrays/{base_bn}",
            "builds_on": bo,
            "credit": "Muhamat Mohamed and Antigravity",
            "notes": f"Verified by tools/construction_cert.py ({res['seconds']:.2f}s); saves -{beat} rows vs live N={live}",
        })
        how_rows.append(
            f"| `{cert_name}` | {t} | {v} | {k_out} | {N_out} | {mode_desc} | -{beat} | `{c_obj['sha256']}` |"
        )
        print(
            f"  [{built_ok:2d}] PASS {cert_name:30s} (t={t}, v={v}, -{beat:4d} rows, {res['seconds']:5.1f}s, ent={N_out*k_out/1e6:5.1f}M)",
            flush=True,
        )

    csv_rows.sort(key=lambda r: (r["t"], r["v"], r["N"]))
    cols = ["t", "v", "k", "N", "file", "source_detail", "construction", "builds_on", "credit", "notes"]
    with open(os.path.join(SUB_DIR, "constructions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in csv_rows:
            w.writerow(r)

    creator_lines = []
    for cred in sorted(creators_used, key=lambda c: (-len(creators_used[c]), c)):
        fns = ", ".join(f"`{fn}`" for fn in sorted(creators_used[cred]))
        creator_lines.append(f"- {cred}: {fns}")

    strengths_used = sorted(set(r["t"] for r in csv_rows))
    alphas_used = sorted(set(r["v"] for r in csv_rows))
    how_md = (
        f"Construction: Tau-stratified multi-species power construction of Colbourn and Zhou 2012 "
        f"(`powercz-1`, Theorem 2.2 with Lemma 2.3) using Reed-Solomon hash families over `GF(q)` "
        f"(`e = 2, 3, 4`) across {built_ok} higher-strength certificates "
        f"(`t = {', '.join(map(str, strengths_used))}`; `v = {', '.join(map(str, alphas_used))}`). "
        f"By Lemma 2.3, species `S` needs only `(e - 1) * tau(S) + 1` rows declaring it: constant rows "
        f"(`tau = 0`) are stripped from `M - 1` blocks, and higher-`tau` blocks (such as rainbow `(1,1,1)` "
        f"triples at `t = 3`, weights `[2, 4]` and `[3]` at `t = 6, v = 2`, `(2,2,2)` and `tau >= 11` at "
        f"`t = 6, v = 3`, and `tau = 9` at `t = 5, v = 4`) use compact bespoke quilting arrays constructed "
        f"by group-orbit set cover (`programs/Wave26OrbitQuilt.cs`) and breakout-weighted focused tabu "
        f"row reduction (`programs/Wave26TauQuilt.cs`), each verified exhaustively by `tools/construction_cert.py`.\n\n"
        f"Built from: Counted VERIFIED covering arrays stored in `table/arrays/` (referenced by exact canonical "
        f"`array_sha256` or stripped/stratified into ASCII quilting files verified exhaustively by "
        f"`tools/construction_cert.py`; zero Torres-Jimenez ingredients).\n\n"
        f"Who made each starting array:\n"
        + "\n".join(creator_lines) + "\n\n"
        f"Program: `programs/wave26_build_powercz.py`, `programs/Wave26OrbitQuilt.cs`, and "
        f"`programs/Wave26TauQuilt.cs` (all included in this submission folder), verified with "
        f"`tools/construction_cert.py` and `tools/check_constructions.py --light`.\n\n"
        f"Contributors: Muhamat Mohamed and Antigravity\n\n"
        f"AI tools used: yes\n\n"
        f"## Reproduction & Verification\n\n"
        f"```bash\n"
        f"python3 tools/check_constructions.py submissions/{SUB_SLUG} --light\n"
        f"```\n\n"
        f"## Verified Certificates ({built_ok})\n\n"
        f"| Certificate | t | v | k | N | Construction Detail | Rows Saved | Canonical Array SHA-256 |\n"
        f"|---|---:|---:|---:|---:|---|---:|---|\n"
        + "\n".join(how_rows) + "\n"
    )
    with open(os.path.join(SUB_DIR, "HOW.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(how_md)

    print(
        f"\nDONE! Built & officially verified {built_ok} Wave 26 tau-stratified powercz-1 certificates "
        f"(total entries = {total_entries/1e9:.2f}B) in {SUB_DIR}/!",
        flush=True,
    )


if __name__ == "__main__":
    main()
