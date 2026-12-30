#!/usr/bin/env python3
"""
Wave 27 Construction Certificate Generator (`powercz-1`, Colbourn & Zhou 2012,
Theorem 2.2 + Lemma 2.3) for binary strengths t = 7, 8, 9, 10 (v = 2).

Extends the ca-tools table beyond its current k <= 35 frontier for all four
high binary strengths:
  - t = 7: up to k = 32,768 (10 Pareto-optimal records; constant-row stripped for q <= 19,
            pure table + forbidden-symbol width matching for q >= 23)
  - t = 8: up to k = 15,376 (13 Pareto-optimal records; constant-row stripped for q <= 17,
            pure table + forbidden-symbol width matching over GF(32) for e = 3)
  - t = 9: up to k = 1,024  (6 Pareto-optimal pure-table records)
  - t = 10: up to k = 841   (3 Pareto-optimal pure-table records)

Every certificate has N * k <= 10^9, zero Torres-Jimenez ingredients (Rule 6),
exact starting-array creator attribution, and passes tools/construction_cert.py
and tools/check_constructions.py --light locally.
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
SUB_SLUG = "mohamed-wave27-2026-12"
SUB_DIR = os.path.abspath(SUB_SLUG)

sys.path.insert(0, os.path.join(LOCAL_REPO, "tools"))
import check_constructions as chk
import construction_cert as cc
import provenance

FIELD_INFO = {
    16: (2, 4, [1, 1, 0, 0, 1]),
    17: (17, 1, None),
    19: (19, 1, None),
    23: (23, 1, None),
    25: (5, 2, [2, 0, 1]),
    27: (3, 3, [1, 2, 0, 1]),
    29: (29, 1, None),
    31: (31, 1, None),
    32: (2, 5, [1, 0, 1, 0, 0, 1]),
}

CREATORS = {
    "CA_256_7_16_2.txt": "Yang Yu",
    "CA_358_7_17_2.txt": "Ossama Moustafa",
    "CA_518_7_19_2.txt": "Ossama Moustafa",
    "CA_601_7_22_2.txt": "Ossama Moustafa",
    "CA_665_7_23_2.txt": "Ossama Moustafa",
    "CA_688_7_25_2.txt": "Ossama Moustafa",
    "CA_704_7_32_2.txt": "Ossama Moustafa",
    "CA_736_8_16_2.txt": "Ossama Moustafa",
    "CA_768_8_17_2.txt": "Ossama Moustafa",
    "CA_1159_8_19_2.txt": "Ossama Moustafa",
    "CA_1485_8_23_2.txt": "Ossama Moustafa",
    "CA_1660_8_25_2.txt": "Ossama Moustafa",
    "CA_1692_8_27_2.txt": "Ossama Moustafa",
    "CA_1740_8_28_2.txt": "Ossama Moustafa",
    "CA_1742_8_30_2.txt": "Ossama Moustafa",
    "CA_1744_8_31_2.txt": "Ossama Moustafa",
    "CA_2046_8_32_2.txt": "Ossama Moustafa",
    "CA_3256_9_22_2.txt": "Ossama Moustafa",
    "CA_3522_9_23_2.txt": "Ossama Moustafa",
    "CA_3636_9_25_2.txt": "Ossama Moustafa",
    "CA_3915_9_27_2.txt": "Ossama Moustafa",
    "CA_4346_9_29_2.txt": "Ossama Moustafa",
    "CA_4464_9_32_2.txt": "Ossama Moustafa",
    "CA_7920_10_25_2.txt": "Ossama Moustafa",
    "CA_8931_10_27_2.txt": "Ossama Moustafa",
    "CA_9717_10_29_2.txt": "Ossama Moustafa",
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
    return [
        [int(x) for x in line.split()]
        for line in op(path, "rt", encoding="utf-8")
        if line.strip() and not line.startswith("#")
    ]


def find_complement_pair(rows, q):
    """For v=2, find 2 complementary rows (d=2) if present, else 1 row (d=1)."""
    mask_full = (1 << q) - 1
    seen = {}
    for r_idx, row in enumerate(rows):
        m = 0
        for c in range(q):
            if row[c]:
                m |= (1 << c)
        comp = m ^ mask_full
        if comp in seen:
            return [seen[comp], r_idx]
        seen[m] = r_idx
    return [0]


def relabel_and_strip_binary(rows, q):
    clq = find_complement_pair(rows, q)
    d = len(clq)
    r0 = rows[clq[0]]
    clq_set = set(clq)
    stripped = []
    for r_idx, row in enumerate(rows):
        if r_idx in clq_set:
            continue
        # Flip column c if r0[c] == 1 so r0 becomes 0..0 (and its complement becomes 1..1)
        stripped.append([row[c] ^ r0[c] for c in range(q)])
    return stripped, d


def write_matrix_file(path, rows):
    text = "".join(" ".join(map(str, r)) + "\n" for r in rows)
    raw = text.encode("ascii")
    with open(path, "wb") as f:
        f.write(raw)
    return hashlib.sha256(raw).hexdigest(), len(raw)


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


def main():
    tab = list(csv.DictReader(open(os.path.join(LOCAL_TABLE, "ca_table.csv"), newline="", encoding="utf-8")))
    frm = list(csv.DictReader(open(os.path.join(LOCAL_TABLE, "ca_frame.csv"), newline="", encoding="utf-8")))
    der = list(csv.DictReader(open(os.path.join(LOCAL_TABLE, "derived.csv"), newline="", encoding="utf-8")))

    tab_all, ver_by_key = {}, {}
    for r in tab:
        t, v, k, N = int(r["t"]), int(r["v"]), int(r["k"]), int(r["N"])
        tab_all.setdefault((t, v), []).append((k, N))
        sh = (r.get("array_sha256") or "").strip().lower()
        if r.get("tier") == "VERIFIED" and sh:
            ver_by_key[(t, v, k, N)] = (sh, r.get("notes") or "", r.get("builds_on") or "")
    for r in der:
        tab_all.setdefault((int(r["t"]), int(r["v"])), []).append((int(r["k"]), int(r["N"])))

    live_front = {}
    for tv, pts in tab_all.items():
        best_at_N = {}
        for kk, nn in pts:
            if kk > best_at_N.get(nn, 0):
                best_at_N[nn] = kk
        fr, mk = [], 0
        for nn in sorted(best_at_N):
            if best_at_N[nn] > mk:
                mk = best_at_N[nn]
                fr.append((nn, mk))
        live_front[tv] = fr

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

    # 32 strictly Pareto-optimal Wave 27 specs: (t, e, q, f, base_bn, do_strip)
    specs = [
        # t = 7 (10 certs, k = 256 .. 32,768)
        (7, 2, 16, 0, "CA_256_7_16_2.txt",   True),
        (7, 2, 17, 0, "CA_358_7_17_2.txt",   True),
        (7, 2, 19, 0, "CA_518_7_19_2.txt",   True),
        (7, 2, 23, 0, "CA_665_7_23_2.txt",   False),
        (7, 2, 25, 0, "CA_688_7_25_2.txt",   False),
        (7, 2, 32, 0, "CA_704_7_32_2.txt",   False),
        (7, 3, 25, 3, "CA_601_7_22_2.txt",   False),
        (7, 3, 25, 2, "CA_665_7_23_2.txt",   False),
        (7, 3, 25, 0, "CA_688_7_25_2.txt",   False),
        (7, 3, 32, 0, "CA_704_7_32_2.txt",   False),
        # t = 8 (13 certs, k = 256 .. 15,376)
        (8, 2, 16, 0, "CA_736_8_16_2.txt",   True),
        (8, 2, 17, 0, "CA_768_8_17_2.txt",   True),
        (8, 2, 19, 0, "CA_1159_8_19_2.txt",  False),
        (8, 2, 23, 0, "CA_1485_8_23_2.txt",  False),
        (8, 2, 25, 0, "CA_1660_8_25_2.txt",  False),
        (8, 2, 27, 0, "CA_1692_8_27_2.txt",  False),
        (8, 2, 31, 0, "CA_1744_8_31_2.txt",  False),
        (8, 2, 32, 0, "CA_2046_8_32_2.txt",  False),
        (8, 3, 32, 7, "CA_1660_8_25_2.txt",  False),
        (8, 3, 32, 5, "CA_1692_8_27_2.txt",  False),
        (8, 3, 32, 4, "CA_1740_8_28_2.txt",  False),
        (8, 3, 32, 2, "CA_1742_8_30_2.txt",  False),
        (8, 3, 32, 1, "CA_1744_8_31_2.txt",  False),
        # t = 9 (6 certs, k = 66 .. 1,024)
        (9, 2, 23, 1, "CA_3256_9_22_2.txt",  False),
        (9, 2, 23, 0, "CA_3522_9_23_2.txt",  False),
        (9, 2, 25, 0, "CA_3636_9_25_2.txt",  False),
        (9, 2, 27, 0, "CA_3915_9_27_2.txt",  False),
        (9, 2, 29, 0, "CA_4346_9_29_2.txt",  False),
        (9, 2, 32, 0, "CA_4464_9_32_2.txt",  False),
        # t = 10 (3 certs, k = 625 .. 841)
        (10, 2, 25, 0, "CA_7920_10_25_2.txt", False),
        (10, 2, 27, 0, "CA_8931_10_27_2.txt", False),
        (10, 2, 29, 0, "CA_9717_10_29_2.txt", False),
    ]

    if os.path.exists(SUB_DIR):
        shutil.rmtree(SUB_DIR)
    os.makedirs(os.path.join(SUB_DIR, "programs"), exist_ok=True)
    shutil.copyfile(os.path.abspath(__file__), os.path.join(SUB_DIR, "programs", "wave27_build_t7_t10.py"))

    csv_rows, how_rows = [], []
    creators_used = {}
    built_ok = 0
    total_entries = 0

    for (t, e, q, f, base_bn, do_strip) in specs:
        v = 2
        assert base_bn in ver_by_bn, f"Missing/TJ: {base_bn}"
        ing_f = ver_by_bn[base_bn]
        assert not provenance.TJ_DATA.search(chk.manifest_source(base_bn)), f"Rule 6 fail: {base_bn}"
        ensure_file(ing_f["gref"])

        tm = (t // 2) * (t - t // 2)
        M = (e - 1) * tm + 1
        assert M <= q + 1
        pts = list(range(min(M, q))) + (["inf"] if M == q + 1 else [])
        forb_list = list(range(f))

        ingredients = {"full": {"table": ing_f["sha"], "covers": {"all": True}}}
        fam_rows = []
        if do_strip and f == 0:
            rows_raw = load_ca(os.path.join(LOCAL_REPO, ing_f["gref"].replace("/", os.sep)))
            strip_rows, d = relabel_and_strip_binary(rows_raw, q)
            fn_st = f"ing_strip_t{t}_v2_q{q}.txt"
            sh_st, sz_st = write_matrix_file(os.path.join(SUB_DIR, fn_st), strip_rows)
            assert sz_st < 1024 * 1024
            ingredients["strip"] = {"file": fn_st, "sha256": sh_st, "covers": {"weights": [1, t - 1]}}
            fam_rows.append({"point": pts[0], "forbidden": [], "ingredient": "full"})
            for pt in pts[1:]:
                fam_rows.append({"point": pt, "forbidden": [], "ingredient": "strip"})
            N_out = ing_f["N"] + (M - 1) * len(strip_rows)
            mode_desc = f"RS(GF({q}), e={e}, M={M}) with {d} constant rows stripped on {M-1} blocks"
        else:
            for pt in pts:
                fam_rows.append({"point": pt, "forbidden": forb_list, "ingredient": "full"})
            N_out = M * ing_f["N"]
            if f > 0:
                mode_desc = f"RS(GF({q}), e={e}, M={M}, forbidden={forb_list}) pure table"
            else:
                mode_desc = f"RS(GF({q}), e={e}, M={M}) pure table"

        p_prime, m_deg, mod_poly = FIELD_INFO[q]
        field_obj = {"q": q, "p": p_prime, "m": m_deg}
        if mod_poly is not None:
            field_obj["modulus"] = mod_poly

        # Probe exact k_out via cc.build_family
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
        with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(tmp_cert, fh)
        c_obj = cc.load_certificate(tmp_path, LOCAL_TABLE)
        cc.build_family(c_obj)
        k_out = len(c_obj["H"][0])
        os.remove(tmp_path)

        live = best_N_live(t, v, k_out)
        assert live is None or N_out < live, f"Does not beat live: CA({N_out};{t},{k_out},2) vs {live}"
        assert N_out * k_out <= 10**9, f"Exceeds 10^9 entries: {N_out*k_out}"

        cred_src = CREATORS[base_bn]
        cert_name = f"CA_{N_out}_{t}_{k_out}_2.cert.json"
        cert_path = os.path.join(SUB_DIR, cert_name)
        tmp_cert["expected"]["k"] = k_out
        tmp_cert["notes"] = (
            f"Wave 27 powercz-1 ({mode_desc}) from {cred_src}'s table/arrays/{base_bn}; "
            f"first verified table entry for t={t}, v=2 at k={k_out}."
        )
        with open(cert_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(tmp_cert, fh, indent=2)
            fh.write("\n")

        c_obj = cc.load_certificate(cert_path, LOCAL_TABLE)
        cc.build_family(c_obj)
        cc.assemble(c_obj, write=None)
        assert c_obj["N"] == N_out and c_obj["k"] == k_out
        tmp_cert["expected"]["array_sha256"] = c_obj["sha256"]
        with open(cert_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(tmp_cert, fh, indent=2)
            fh.write("\n")

        res = cc.run(cert_path, None, None, LOCAL_TABLE)
        if not res["ok"]:
            raise RuntimeError(f"FAIL OFFICIAL CHECK {cert_name}: {res['failures']}")

        built_ok += 1
        total_entries += N_out * k_out
        creators_used.setdefault(cred_src, set()).add(base_bn)
        bo = normalize_builds_on(ing_f["builds"])
        csv_rows.append({
            "t": t, "v": v, "k": k_out, "N": N_out, "file": cert_name,
            "source_detail": f"programs/wave27_build_t7_t10.py in this submission folder ({mode_desc} from table/arrays/{base_bn})",
            "construction": f"Power construction of Colbourn and Zhou 2012 (Theorem 2.2, Lemma 2.3; powercz-1 {mode_desc}) from {cred_src}'s table/arrays/{base_bn}",
            "builds_on": bo,
            "credit": "Muhamat Mohamed and Antigravity",
            "notes": f"Verified by tools/construction_cert.py ({res['seconds']:.2f}s); extends t={t}, v=2 table frontier to k={k_out}",
        })
        how_rows.append(
            f"| `{cert_name}` | {t} | 2 | {k_out} | {N_out} | {mode_desc} | `{c_obj['sha256']}` |"
        )
        print(
            f"  [{built_ok:2d}] PASS {cert_name:30s} (t={t:2d}, k={k_out:5d}, N={N_out:6d}, {res['seconds']:5.1f}s, ent={N_out*k_out/1e6:5.1f}M)",
            flush=True,
        )

    csv_rows.sort(key=lambda r: (r["t"], r["v"], r["N"]))
    cols = ["t", "v", "k", "N", "file", "source_detail", "construction", "builds_on", "credit", "notes"]
    with open(os.path.join(SUB_DIR, "constructions.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in csv_rows:
            w.writerow(r)

    creator_lines = []
    for cred in sorted(creators_used, key=lambda c: (-len(creators_used[c]), c)):
        fns = ", ".join(f"`{fn}`" for fn in sorted(creators_used[cred]))
        creator_lines.append(f"- {cred}: {fns}")

    how_md = (
        f"Construction: Power construction of Colbourn and Zhou 2012 (`powercz-1`, Theorem 2.2 with Lemma 2.3) "
        f"using Reed-Solomon hash families over `GF(q)` (`e = 2, 3`), including forbidden-symbol width matching "
        f"(`forbidden`) for non-prime-power table arrays and constant-row stripping on `q <= 19` (`t = 7, 8`), "
        f"across {built_ok} binary high-strength certificates (`t = 7, 8, 9, 10`; `v = 2`). These extend the "
        f"covering-array table beyond its prior `k <= 35` frontier up to `k = 32,768` (`t = 7`), `k = 15,376` "
        f"(`t = 8`), `k = 1,024` (`t = 9`), and `k = 841` (`t = 10`).\n\n"
        f"Built from: Counted VERIFIED binary covering arrays stored in `table/arrays/` (referenced by exact "
        f"canonical `array_sha256`, plus 5 constant-row-stripped binary quilting files checked exhaustively by "
        f"`tools/construction_cert.py`; zero Torres-Jimenez ingredients).\n\n"
        f"Who made each starting array:\n"
        + "\n".join(creator_lines) + "\n\n"
        f"Program: `programs/wave27_build_t7_t10.py` (included in this submission folder), verified with "
        f"`tools/construction_cert.py` and `tools/check_constructions.py --light`.\n\n"
        f"Contributors: Muhamat Mohamed and Antigravity\n\n"
        f"AI tools used: yes\n\n"
        f"## Reproduction & Verification\n\n"
        f"```bash\n"
        f"python3 tools/check_constructions.py submissions/{SUB_SLUG} --light\n"
        f"```\n\n"
        f"## Verified Certificates ({built_ok})\n\n"
        f"| Certificate | t | v | k | N | Family | Canonical Array SHA-256 |\n"
        f"|---|---:|---:|---:|---:|---|---|\n"
        + "\n".join(how_rows) + "\n"
    )
    with open(os.path.join(SUB_DIR, "HOW.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(how_md)

    print(
        f"\nDONE! Built & officially verified {built_ok} Wave 27 t=7..10 powercz-1 certificates "
        f"(total entries = {total_entries/1e9:.2f}B) in {SUB_DIR}/!",
        flush=True,
    )


if __name__ == "__main__":
    main()
