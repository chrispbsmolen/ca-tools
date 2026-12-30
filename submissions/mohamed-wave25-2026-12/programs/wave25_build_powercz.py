#!/usr/bin/env python3
"""
Wave 25 Higher-Strength Construction Certificate Generator (`powercz-1`, Colbourn & Zhou 2012,
Theorem 2.2 + Lemma 2.3) across strengths t = 3, 4, 5, 6 and alphabets v = 2, 3, 4.

Extends Wave 24 with:
  1. Forbidden-symbol width matching (`"forbidden": [0..f-1]`) so non-prime-power verified table
     arrays (`k_table = q - f`) act directly as exact-width `"table"` ingredients with zero
     quilting-check overhead,
  2. Constant-row-stripped quilting ingredients (permuting a maximal disjoint clique of size d <= v
     to constant rows and omitting them from M - 1 blocks), and
  3. Built-in Rule-6 Torres-Jimenez exclusion (`provenance.TJ_DATA`) and open-PR conflict audit.
"""

import csv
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
SUB_SLUG = "mohamed-wave25-2026-12"
SUB_DIR = os.path.abspath(SUB_SLUG)

sys.path.insert(0, os.path.join(LOCAL_REPO, "tools"))
import check_constructions as chk
import construction_cert as cc
import provenance

FIELD_INFO = {
    9: (3, 2, [1, 0, 1]),
    11: (11, 1, None),
    13: (13, 1, None),
    17: (17, 1, None),
    23: (23, 1, None),
    27: (3, 3, [1, 2, 0, 1]),
    29: (29, 1, None),
    32: (2, 5, [1, 0, 1, 0, 0, 1]),
    37: (37, 1, None),
    109: (109, 1, None),
}


def ensure_file(gref):
    dst = os.path.join(LOCAL_REPO, gref.replace("/", os.sep))
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return dst
    os.makedirs(os.path.dirname(dst), exist_ok=True)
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
            row = []
            for tok in s.split():
                if not tok.isdigit():
                    return None
                val = int(tok)
                if val < 0 or val >= v:
                    return None
                row.append(val)
            rows.append(row)
    return rows


def find_max_disjoint_clique(rows, v, col_cap):
    N = len(rows)
    k = col_cap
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
        used_vals = set()
        for s, r_idx in enumerate(clq):
            val = trunc[r_idx][c]
            p[val] = s
            used_vals.add(val)
        rem_syms = [x for x in range(v) if x not in used_vals]
        for s_out, val in zip(range(d, v), rem_syms):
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


def max_tau(t, v):
    q, r = divmod(t, v)
    return t * (t - 1) // 2 - (r * (q + 1) * q // 2 + (v - r) * q * (q - 1) // 2)


def normalize_builds_on(bstr):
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
    return ";".join(out)


def write_matrix_file(path, rows):
    text = "".join(" ".join(map(str, r)) + "\n" for r in rows)
    raw = text.encode("ascii")
    with open(path, "wb") as f:
        f.write(raw)
    return hashlib.sha256(raw).hexdigest(), len(raw)


def main():
    with open(os.path.join(LOCAL_TABLE, "ca_table.csv"), newline="", encoding="utf-8") as f:
        tab = list(csv.DictReader(f))
    with open(os.path.join(LOCAL_TABLE, "ca_frame.csv"), newline="", encoding="utf-8") as f:
        frm = list(csv.DictReader(f))
    derived = {}
    with open(os.path.join(LOCAL_TABLE, "derived.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            derived.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))

    open_entries = json.load(open("open_prs_wave25.json", encoding="utf-8"))

    def conflicts_open(t, v, N, k):
        for oN, ok, pr in open_entries.get(f"{t},{v}", []):
            if oN == N or (oN <= N and ok >= k) or (N <= oN and k >= ok):
                return pr
        return None

    tab_all = {}
    ver_by_key = {}
    for r in tab:
        t, v, k, N = int(r["t"]), int(r["v"]), int(r["k"]), int(r["N"])
        tab_all.setdefault((t, v), []).append((k, N))
        sh = (r.get("array_sha256") or "").strip().lower()
        if r.get("tier") == "VERIFIED" and sh and r.get("status", "CURRENT") != "SUPERSEDED":
            ver_by_key[(t, v, k, N)] = (
                sh, r.get("notes") or "", r.get("builds_on") or "", (r.get("credit") or "Unknown").strip()
            )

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

    ver_files = {}
    for fr in frm:
        if fr["get"] != "file":
            continue
        t, v, k, N = int(fr["t"]), int(fr["v"]), int(fr["k"]), int(fr["N"])
        if t < 3:
            continue
        info = ver_by_key.get((t, v, k, N))
        if not info:
            continue
        if "don't-care" in info[1].lower() or "wildcard" in info[1].lower():
            continue
        bn = os.path.basename(fr["get_ref"])
        if provenance.TJ_DATA.search(chk.manifest_source(bn)):
            continue
        ver_files.setdefault((t, v), []).append({
            "t": t, "v": v, "k": k, "N": N, "gref": fr["get_ref"],
            "sha": info[0], "builds": info[2], "credit": info[3],
        })

    # Wave 25 specs: (t, v, e, q, mode, forb_f)
    # mode = "strip" (constant-row stripped file ing) or "table" (exact/forbidden-symbol pure table ing)
    specs = [
        (3, 2, 4, 9,   "strip", 0),   # CA(72?; 3, 6561, 2) if d=2 on first 9 cols
        (4, 2, 4, 17,  "strip", 0),   # CA(483; 4, 83521, 2) -11 (Rule-6 clean CA_39_4_20_2!)
        (4, 3, 4, 17,  "strip", 0),   # CA(4083; 4, 83521, 3) -77
        (4, 4, 3, 32,  "strip", 0),   # CA(13108; 4, 32768, 4) -1085!
        (5, 2, 2, 109, "table", 1),   # CA(1498; 5, 11124, 2) -23 (forbidden=[0], CA_214_5_108_2!)
        (5, 2, 3, 37,  "table", 1),   # CA(1742; 5, 35676, 2) -13 (forbidden=[0], CA_134_5_36_2!)
        (5, 3, 3, 23,  "strip", 0),   # CA(16578; 5, 12167, 3) -31
        (5, 3, 3, 27,  "table", 0),   # CA(22950; 5, 19683, 3) -697!
        (5, 3, 3, 29,  "table", 0),   # CA(23664; 5, 24389, 3) -761!
        (6, 2, 3, 37,  "table", 0),   # CA(8436; 6, 50653, 2) -893!
    ]

    if os.path.exists(SUB_DIR):
        shutil.rmtree(SUB_DIR)
    os.makedirs(os.path.join(SUB_DIR, "programs"), exist_ok=True)
    shutil.copyfile(os.path.abspath(__file__), os.path.join(SUB_DIR, "programs", "wave25_build_powercz.py"))

    csv_rows = []
    how_rows = []
    creators = {}
    built_ok = 0
    total_entries = 0

    for (t, v, e, q, mode, forb_f) in specs:
        tm = max_tau(t, v)
        M = (e - 1) * tm + 1
        assert M <= q + 1
        w_need = q - forb_f

        if mode == "table":
            exact = [f for f in ver_files.get((t, v), []) if f["k"] == w_need]
            if not exact:
                print(f"  SKIP (t={t}, v={v}, q={q}, f={forb_f}): no clean k=={w_need} table file")
                continue
            ing_f = min(exact, key=lambda x: x["N"])
        else:
            cands = [f for f in ver_files.get((t, v), []) if f["k"] >= w_need]
            if not cands:
                continue
            ing_f = min(cands, key=lambda x: (x["N"], x["k"] != w_need))

        dst_ing = ensure_file(ing_f["gref"])
        bn_src = os.path.basename(ing_f["gref"])

        p_prime, m_deg, mod_poly = FIELD_INFO[q]
        field_obj = {"q": q, "p": p_prime, "m": m_deg}
        if mod_poly is not None:
            field_obj["modulus"] = mod_poly

        pts = list(range(min(M, q))) + (["inf"] if M == q + 1 else [])
        forb_list = list(range(forb_f))

        ingredients = {}
        fam_rows = []

        if mode == "strip":
            rows_raw = load_ca_clean(dst_ing, v)
            full_q, strip_q, d_clq = relabel_and_strip(rows_raw, v, q)
            N_out = ing_f["N"] + (M - 1) * (ing_f["N"] - d_clq)
            if ing_f["k"] == q:
                ingredients["full"] = {"table": ing_f["sha"], "covers": {"all": True}}
            else:
                fn_full = f"ing_full_t{t}_v{v}_q{q}.txt"
                sh_full, sz_full = write_matrix_file(os.path.join(SUB_DIR, fn_full), full_q)
                assert sz_full < 1024 * 1024
                ingredients["full"] = {"file": fn_full, "sha256": sh_full, "covers": {"all": True}}

            if d_clq > 0:
                fn_st = f"ing_strip_t{t}_v{v}_q{q}.txt"
                sh_st, sz_st = write_matrix_file(os.path.join(SUB_DIR, fn_st), strip_q)
                assert sz_st < 1024 * 1024
                cov_st = {"weights": [1, t - 1]} if v == 2 else {
                    "species": [list(sp) for sp in cc.species_list(t, v) if cc.tau(sp) > 0]
                }
                ingredients["strip"] = {"file": fn_st, "sha256": sh_st, "covers": cov_st}
                fam_rows.append({"point": pts[0], "forbidden": [], "ingredient": "full"})
                for pt in pts[1:]:
                    fam_rows.append({"point": pt, "forbidden": [], "ingredient": "strip"})
                mode_desc = f"RS(GF({q}), e={e}, M={M}) with {d_clq} constant rows stripped on {M-1} blocks"
            else:
                for pt in pts:
                    fam_rows.append({"point": pt, "forbidden": [], "ingredient": "full"})
                mode_desc = f"RS(GF({q}), e={e}, M={M}) with truncated {q}-col ingredient"
        else:
            N_out = M * ing_f["N"]
            ingredients["full"] = {"table": ing_f["sha"], "covers": {"all": True}}
            for pt in pts:
                fam_rows.append({"point": pt, "forbidden": forb_list, "ingredient": "full"})
            if forb_f > 0:
                mode_desc = f"RS(GF({q}), e={e}, M={M}, forbidden={forb_list}) pure table ingredient"
            else:
                mode_desc = f"RS(GF({q}), e={e}, M={M}) pure table ingredient"

        # Probe exact k_out via cc.build_family before finalizing
        tmp_cert = {
            "format": "construction-cert-1",
            "construction": "powercz-1",
            "t": t, "v": v, "e": e,
            "field": field_obj,
            "family": {"type": "reed-solomon", "rows": fam_rows},
            "ingredients": ingredients,
            "expected": {"N": N_out, "k": 1, "array_sha256": "0" * 64},
            "notes": "",
        }
        tmp_path = os.path.join(SUB_DIR, "_tmp.cert.json")
        with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(tmp_cert, f)
        c_obj = cc.load_certificate(tmp_path, LOCAL_TABLE)
        cc.build_family(c_obj)
        k_out = len(c_obj["H"][0])
        os.remove(tmp_path)

        live = best_N_live(t, v, k_out)
        conf = conflicts_open(t, v, N_out, k_out)
        if live is None or N_out >= live or conf is not None:
            print(f"  SKIP CA({N_out}; {t}, {k_out}, {v}): live={live}, conflict={conf}", flush=True)
            # Clean any newly written temp ing files if unused
            for ing in ingredients.values():
                if "file" in ing:
                    fp = os.path.join(SUB_DIR, ing["file"])
                    if os.path.exists(fp):
                        os.remove(fp)
            continue

        beat = live - N_out
        cert_name = f"CA_{N_out}_{t}_{k_out}_{v}.cert.json"
        cert_path = os.path.join(SUB_DIR, cert_name)
        tmp_cert["expected"]["k"] = k_out
        tmp_cert["notes"] = f"Wave 25 powercz-1 ({mode_desc}) from table/arrays/{bn_src}; saves -{beat} rows vs live N={live}."
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(tmp_cert, f, indent=2)
            f.write("\n")

        c_obj = cc.load_certificate(cert_path, LOCAL_TABLE)
        cc.build_family(c_obj)
        cc.assemble(c_obj, write=None)
        assert c_obj["N"] == N_out and c_obj["k"] == k_out
        tmp_cert["expected"]["array_sha256"] = c_obj["sha256"]
        with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(tmp_cert, f, indent=2)
            f.write("\n")

        res = cc.run(cert_path, None, None, LOCAL_TABLE)
        if not res["ok"]:
            print(f"  FAIL OFFICIAL CHECK {cert_name}: {res['failures']}", flush=True)
            os.remove(cert_path)
            continue

        built_ok += 1
        total_entries += N_out * k_out
        creators.setdefault(ing_f["credit"], set()).add(bn_src)
        bo = normalize_builds_on(ing_f["builds"])
        csv_rows.append({
            "t": t, "v": v, "k": k_out, "N": N_out, "file": cert_name,
            "source_detail": f"programs/wave25_build_powercz.py in this submission folder (powercz-1 {mode_desc} from table/arrays/{bn_src})",
            "construction": f"Power construction of Colbourn and Zhou 2012 (Theorem 2.2, Lemma 2.3; powercz-1 {mode_desc}) from table/arrays/{bn_src}",
            "builds_on": bo,
            "credit": "Muhamat Mohamed and Antigravity",
            "notes": f"Verified by tools/construction_cert.py ({res['seconds']:.2f}s); saves -{beat} rows vs live N={live}",
        })
        how_rows.append(
            f"| `{cert_name}` | {t} | {v} | {k_out} | {N_out} | GF({q}), e={e}, M={M}{f', f={forb_f}' if forb_f else ''} | -{beat} | `{c_obj['sha256']}` |"
        )
        print(
            f"  [{built_ok:2d}] PASS {cert_name:30s} (t={t}, v={v}, -{beat:4d} rows, {res['seconds']:5.2f}s, ent={N_out*k_out/1e6:5.1f}M)",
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
    for cred in sorted(creators, key=lambda c: (-len(creators[c]), c)):
        fns = ", ".join(f"`{fn}`" for fn in sorted(creators[cred]))
        creator_lines.append(f"- {cred}: {fns}")

    strengths_used = sorted(set(r["t"] for r in csv_rows))
    alphas_used = sorted(set(r["v"] for r in csv_rows))
    how_md = (
        f"Construction: Power construction of Colbourn and Zhou 2012 (`powercz-1`, Theorem 2.2 with Lemma 2.3) "
        f"using Reed-Solomon hash families over `GF(q)` (`e = 2, 3, 4`), including forbidden-symbol width matching "
        f"(`forbidden`) for non-prime-power verified table arrays and constant-row-stripped quilting arrays "
        f"(permuting `d <= v` disjoint rows to constant rows and omitting them from `M - 1` blocks), across "
        f"{built_ok} higher-strength certificates (`t = {', '.join(map(str, strengths_used))}`; "
        f"`v = {', '.join(map(str, alphas_used))}`).\n\n"
        f"Built from: Counted VERIFIED covering arrays stored in `table/arrays/` (referenced by exact canonical "
        f"`array_sha256` or included as constant-row-stripped ASCII quilting files checked exhaustively by "
        f"`tools/construction_cert.py`; zero Torres-Jimenez ingredients).\n\n"
        f"Who made each starting array:\n"
        + "\n".join(creator_lines) + "\n\n"
        f"Program: `programs/wave25_build_powercz.py` (included in this submission folder), verified with "
        f"`tools/construction_cert.py` and `tools/check_constructions.py --light`.\n\n"
        f"Contributors: Muhamat Mohamed and Antigravity\n\n"
        f"AI tools used: yes\n\n"
        f"## Reproduction & Verification\n\n"
        f"```bash\n"
        f"python3 tools/check_constructions.py submissions/{SUB_SLUG} --light\n"
        f"```\n\n"
        f"## Verified Certificates ({built_ok})\n\n"
        f"| Certificate | t | v | k | N | Family | Rows Saved | Canonical Array SHA-256 |\n"
        f"|---|---:|---:|---:|---:|---|---:|---|\n"
        + "\n".join(how_rows) + "\n"
    )
    with open(os.path.join(SUB_DIR, "HOW.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(how_md)

    print(
        f"\nDONE! Built & officially verified {built_ok} Wave 25 powercz-1 certificates "
        f"(total entries = {total_entries/1e9:.2f}B) in {SUB_DIR}/!",
        flush=True,
    )


if __name__ == "__main__":
    main()
