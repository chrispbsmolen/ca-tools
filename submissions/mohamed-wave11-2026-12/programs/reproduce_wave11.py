#!/usr/bin/env python3
"""
Deterministic byte-for-byte reproduction of all 50 covering arrays in mohamed-wave11-2026-12.

Usage (from the ca-tools repository root):
  python3 submissions/mohamed-wave11-2026-12/programs/reproduce_wave11.py \
      --table-dir table/arrays --out-dir /tmp/wave11_repro
"""

import argparse
import hashlib
import os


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


def load_ca(path, v):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            rows.append([int(tok) if (tok.isdigit() and int(tok) < v) else -1 for tok in s.split()])
    return rows


def normalize_subarray(rows, v, keep_cols, const_row_indices, target_symbols):
    N = len(rows)
    ks = len(keep_cols)
    c_len = len(const_row_indices)
    const_set = set(const_row_indices)
    out = [[0] * ks for _ in range(N)]
    for ci, orig_c in enumerate(keep_cols):
        used_vals = set()
        col_const_vals = []
        for r in const_row_indices:
            val = rows[r][orig_c]
            if val >= 0:
                assert val not in used_vals
                used_vals.add(val)
            col_const_vals.append(val)
        free_vals = [x for x in range(v) if x not in used_vals]
        fi = 0
        for m in range(c_len):
            if col_const_vals[m] < 0:
                col_const_vals[m] = free_vals[fi]
                fi += 1
        perm = {col_const_vals[m]: target_symbols[m] for m in range(c_len)}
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


def build_cor43(rows1, rows2, v, c1, ridx1, drop1, c2, ridx2, drop2):
    d1, d2 = set(drop1), set(drop2)
    cols1 = [c for c in range(len(rows1[0])) if c not in d1]
    cols2 = [c for c in range(len(rows2[0])) if c not in d2]
    _, A_prime = normalize_subarray(rows1, v, cols1, ridx1, list(range(0, c1)))
    _, B_prime = normalize_subarray(rows2, v, cols2, ridx2, list(range(c1, c1 + c2)))
    ks1, ks2 = len(cols1), len(cols2)
    prod = [r * ks2 for r in A_prime]
    for r in B_prime:
        row = []
        for val in r:
            row.extend([val] * ks1)
        prod.append(row)
    return prod


def build_pca_bose(rows1, q, ridx1, other_cols):
    N1, k1 = len(rows1), len(rows1[0])
    other_set = set(other_cols)
    const_cols = [c for c in range(k1) if c not in other_set]
    kc, ko = len(const_cols), len(other_cols)
    ridx_set = set(ridx1)
    row_order = list(ridx1) + [r for r in range(N1) if r not in ridx_set]
    A1_full, _ = normalize_subarray(rows1, q, const_cols, ridx1, list(range(q)))
    A1_ord = [A1_full[r] for r in row_order]
    if ko > 0:
        A2_full, _ = normalize_subarray(rows1, q, other_cols, [ridx1[0]], [0])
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


RECIPES = [
  {
    "file": "CA_45_2_238_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 238,
    "N": 45,
    "ing1": "CA_24_2_17_4.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_24_2_17_4.txt",
    "c2": 2,
    "ridx2": [
      0,
      4
    ],
    "drop2": [
      2,
      6,
      15
    ],
    "sha256": "da0a292ddebff9daa99613928787b63224c964d7727771a15d54b9b5fcdf2c84"
  },
  {
    "file": "CA_56_2_1309_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 1309,
    "N": 56,
    "ing1": "CA_24_2_17_4.txt",
    "c1": 0,
    "ridx1": [],
    "drop1": [],
    "ing2": "CA_36_2_89_4.txt",
    "c2": 4,
    "ridx2": [
      12,
      13,
      14,
      15
    ],
    "drop2": [
      3,
      4,
      16,
      29,
      34,
      46,
      50,
      51,
      76,
      77,
      81,
      84
    ],
    "sha256": "c60011dc829e67749846976b2d4bd841fde95e18d4046476e0ab7a075695f4e3"
  },
  {
    "file": "CA_57_2_1360_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 1360,
    "N": 57,
    "ing1": "CA_24_2_17_4.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_37_2_95_4.txt",
    "c2": 3,
    "ridx2": [
      4,
      5,
      7
    ],
    "drop2": [
      3,
      4,
      29,
      35,
      46,
      48,
      50,
      52,
      60,
      68,
      77,
      81,
      88,
      93,
      94
    ],
    "sha256": "9405608c53debf4e043706cdb2e59b916b9e173865809cc0d6fc0414e7b8c2b5"
  },
  {
    "file": "CA_58_2_1513_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 1513,
    "N": 58,
    "ing1": "CA_24_2_17_4.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_36_2_89_4.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "41973ee9392d0601e503050535cfb0f84596ec57f0271eb017b9ac122a861db7"
  },
  {
    "file": "CA_60_2_2567_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 2567,
    "N": 60,
    "ing1": "CA_24_2_17_4.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_40_2_171_4.txt",
    "c2": 3,
    "ridx2": [
      2,
      26,
      13
    ],
    "drop2": [
      130,
      131,
      133,
      141,
      144,
      147,
      148,
      155,
      157,
      158,
      159,
      160,
      162,
      163,
      164,
      165,
      166,
      167,
      168,
      170
    ],
    "sha256": "ca1db500d256a52860ed76045b24a98340a6979f1eec6ae6f1700ab049f765f7"
  },
  {
    "file": "CA_61_2_2686_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 2686,
    "N": 61,
    "ing1": "CA_24_2_17_4.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_40_2_171_4.txt",
    "c2": 2,
    "ridx2": [
      5,
      20
    ],
    "drop2": [
      137,
      138,
      140,
      141,
      144,
      151,
      152,
      158,
      160,
      162,
      166,
      169,
      170
    ],
    "sha256": "9b11baeccef846aef1b80192706738d68bfad19fa2f5b0d1f9cf15b599253cc6"
  },
  {
    "file": "CA_64_2_4007_4.txt",
    "kind": "PCAxBose",
    "v": 4,
    "k": 4007,
    "N": 64,
    "ing1": "CA_52_2_826_4.txt",
    "ridx1": [
      8,
      22,
      21,
      35
    ],
    "other_cols": [
      129,
      130,
      135,
      136,
      137,
      138,
      139,
      271,
      272,
      277,
      278,
      279,
      280,
      281,
      413,
      414,
      419,
      420,
      421,
      422,
      423,
      555,
      556,
      561,
      562,
      563,
      564,
      565,
      570,
      573,
      574,
      575,
      576,
      577,
      579,
      580,
      581,
      582,
      584,
      586,
      587,
      588,
      589,
      590,
      591,
      592,
      593,
      594,
      595,
      596,
      599,
      602,
      603,
      604,
      605,
      606,
      608,
      609,
      610,
      611,
      613,
      615,
      616,
      617,
      618,
      619,
      620,
      621,
      622,
      623,
      624,
      625,
      628,
      631,
      632,
      633,
      634,
      635,
      637,
      638,
      639,
      640,
      642,
      644,
      645,
      646,
      647,
      648,
      649,
      650,
      651,
      652,
      653,
      654,
      657,
      660,
      661,
      662,
      663,
      664,
      666,
      667,
      668,
      669,
      671,
      673,
      674,
      675,
      676,
      677,
      678,
      679,
      680,
      681,
      682,
      683,
      813,
      814,
      819,
      820,
      821,
      822,
      823
    ],
    "sha256": "fe007497ba08b306334c03463a538837d8f29a4fe9e12603601e36555235c425"
  },
  {
    "file": "CA_65_2_4379_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 4379,
    "N": 65,
    "ing1": "CA_29_2_29_4.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_40_2_171_4.txt",
    "c2": 3,
    "ridx2": [
      2,
      26,
      13
    ],
    "drop2": [
      130,
      131,
      133,
      141,
      144,
      147,
      148,
      155,
      157,
      158,
      159,
      160,
      162,
      163,
      164,
      165,
      166,
      167,
      168,
      170
    ],
    "sha256": "56d28d7f9a8433fe8f6e615b4d9f3e3ba435decbbe1ce7af571c79dae95d91c3"
  },
  {
    "file": "CA_66_2_4681_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 4681,
    "N": 66,
    "ing1": "CA_30_2_31_4.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_40_2_171_4.txt",
    "c2": 3,
    "ridx2": [
      2,
      26,
      13
    ],
    "drop2": [
      130,
      131,
      133,
      141,
      144,
      147,
      148,
      155,
      157,
      158,
      159,
      160,
      162,
      163,
      164,
      165,
      166,
      167,
      168,
      170
    ],
    "sha256": "ce1a69041b9426a5e37526908f33d325b2dc6970cacc1d7123145e352be8de78"
  },
  {
    "file": "CA_67_2_5436_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 5436,
    "N": 67,
    "ing1": "CA_31_2_36_4.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_40_2_171_4.txt",
    "c2": 3,
    "ridx2": [
      2,
      26,
      13
    ],
    "drop2": [
      130,
      131,
      133,
      141,
      144,
      147,
      148,
      155,
      157,
      158,
      159,
      160,
      162,
      163,
      164,
      165,
      166,
      167,
      168,
      170
    ],
    "sha256": "2e7e1926fd2019fc12df1d79ead209cf61c1651f66225572c7997aeb2c5e0db6"
  },
  {
    "file": "CA_68_2_6853_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 6853,
    "N": 68,
    "ing1": "CA_36_2_89_4.txt",
    "c1": 0,
    "ridx1": [],
    "drop1": [],
    "ing2": "CA_36_2_89_4.txt",
    "c2": 4,
    "ridx2": [
      12,
      13,
      14,
      15
    ],
    "drop2": [
      3,
      4,
      16,
      29,
      34,
      46,
      50,
      51,
      76,
      77,
      81,
      84
    ],
    "sha256": "8add920ce18d40e4305f068022770e4b55c46f211a4703b7c73917e1eda5a81a"
  },
  {
    "file": "CA_69_2_7315_4.txt",
    "kind": "Cor4.3",
    "v": 4,
    "k": 7315,
    "N": 69,
    "ing1": "CA_36_2_89_4.txt",
    "c1": 3,
    "ridx1": [
      12,
      13,
      14
    ],
    "drop1": [
      3,
      4,
      16,
      29,
      34,
      46,
      50,
      51,
      76,
      77,
      81,
      84
    ],
    "ing2": "CA_37_2_95_4.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "02f6e1afd52eab56d9c7df58aca94347301c591dcefc647b1b0a8f8af191892f"
  },
  {
    "file": "CA_57_2_71_5.txt",
    "kind": "PCAxBose",
    "v": 5,
    "k": 71,
    "N": 57,
    "ing1": "CA_37_2_12_5.txt",
    "ridx1": [
      36,
      6,
      7,
      30,
      31
    ],
    "other_cols": [
      2
    ],
    "sha256": "7d8536070ccc7896351f2f4a967e3324b264adabfd144e2363ade77634867986"
  },
  {
    "file": "CA_78_2_486_5.txt",
    "kind": "PCAxBose",
    "v": 5,
    "k": 486,
    "N": 78,
    "ing1": "CA_58_2_84_5.txt",
    "ridx1": [
      27,
      34,
      41,
      55,
      48
    ],
    "other_cols": [
      60,
      62,
      63,
      64,
      65,
      66,
      67,
      68,
      69,
      70,
      71,
      72,
      74,
      75,
      76,
      80,
      81,
      82
    ],
    "sha256": "a20a2e718c4c1c1b24a44cc330a6ebbf47fa69656e929d964edf00273c3cd94d"
  },
  {
    "file": "CA_79_2_507_5.txt",
    "kind": "PCAxBose",
    "v": 5,
    "k": 507,
    "N": 79,
    "ing1": "CA_59_2_88_5.txt",
    "ridx1": [
      27,
      55,
      48,
      34,
      41
    ],
    "other_cols": [
      60,
      61,
      62,
      63,
      64,
      66,
      67,
      68,
      69,
      70,
      72,
      75,
      76,
      78,
      79,
      80,
      81,
      83,
      84,
      85,
      87
    ],
    "sha256": "abba156e47e9c0b22da05d8449e9bda95a77a11b5fefb7587680ce764c7a845c"
  },
  {
    "file": "CA_86_2_1302_5.txt",
    "kind": "PCAxBose",
    "v": 5,
    "k": 1302,
    "N": 86,
    "ing1": "CA_66_2_224_5.txt",
    "ridx1": [
      26,
      27,
      28,
      29,
      65
    ],
    "other_cols": [
      180,
      181,
      182,
      183,
      184,
      185,
      186,
      187,
      188,
      189,
      190,
      191,
      192,
      193,
      194,
      195,
      196,
      197,
      198,
      199,
      200,
      201,
      202,
      203,
      204,
      205,
      206,
      207,
      208,
      209,
      210,
      211,
      212,
      213,
      215,
      216,
      217,
      218,
      220,
      221,
      222,
      223
    ],
    "sha256": "d42dfb83b97000888d01ad1e60d0482bf4b422c8d4a14874d1835ca6e70ac2e6"
  },
  {
    "file": "CA_94_2_1989_5.txt",
    "kind": "Cor4.3",
    "v": 5,
    "k": 1989,
    "N": 94,
    "ing1": "CA_34_2_9_5.txt",
    "c1": 4,
    "ridx1": [
      12,
      13,
      14,
      30
    ],
    "drop1": [],
    "ing2": "CA_65_2_221_5.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "f29ecf711ad462e06d90882aa1838aa943d1653d203f58d65351988c9ac3d7d0"
  },
  {
    "file": "CA_97_2_71_7.txt",
    "kind": "PCAxBose",
    "v": 7,
    "k": 71,
    "N": 97,
    "ing1": "CA_55_2_9_7.txt",
    "ridx1": [
      0,
      1,
      2,
      3,
      4,
      5,
      54
    ],
    "other_cols": [
      5
    ],
    "sha256": "bf73a221af36ce249c42e5252668e26fab57ff75a669c34aa16a05a4ba3dc912"
  },
  {
    "file": "CA_112_2_111_7.txt",
    "kind": "PCAxBose",
    "v": 7,
    "k": 111,
    "N": 112,
    "ing1": "CA_70_2_14_7.txt",
    "ridx1": [
      47,
      9,
      13,
      27,
      54,
      57,
      64
    ],
    "other_cols": [
      12
    ],
    "sha256": "035817130c9301739542439ba260e3eb8c3bf27bf433118f2c5d3867267faf04"
  },
  {
    "file": "CA_115_2_112_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 112,
    "N": 115,
    "ing1": "CA_49_2_8_7.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_70_2_14_7.txt",
    "c2": 3,
    "ridx2": [
      1,
      37,
      41
    ],
    "drop2": [],
    "sha256": "ecb450c53f40ac0d674c3e8b7f625feb785f10e1dd412a5329474739ad279f01"
  },
  {
    "file": "CA_118_2_119_7.txt",
    "kind": "PCAxBose",
    "v": 7,
    "k": 119,
    "N": 118,
    "ing1": "CA_76_2_15_7.txt",
    "ridx1": [
      75,
      0,
      1,
      2,
      66,
      67,
      68
    ],
    "other_cols": [
      2
    ],
    "sha256": "0f177a5f7ab04c8063fa660885055a94fabb50f178d4d73c7fd4ff8653981185"
  },
  {
    "file": "CA_120_2_136_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 136,
    "N": 120,
    "ing1": "CA_49_2_8_7.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_77_2_17_7.txt",
    "c2": 5,
    "ridx2": [
      56,
      57,
      58,
      61,
      62
    ],
    "drop2": [],
    "sha256": "c9c1b91d47d917f48f637fb1d0bd5e9bb6f6ed38b93efdbcebef03ed4d5f39c5"
  },
  {
    "file": "CA_123_2_140_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 140,
    "N": 123,
    "ing1": "CA_49_2_8_7.txt",
    "c1": 6,
    "ridx1": [
      0,
      1,
      2,
      3,
      4,
      5
    ],
    "drop1": [
      7
    ],
    "ing2": "CA_81_2_20_7.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "61221645d2a45d74733ef2c2e18a74fbb8569001ba023189a10dea23bd9eb75e"
  },
  {
    "file": "CA_155_2_819_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 819,
    "N": 155,
    "ing1": "CA_70_2_14_7.txt",
    "c1": 5,
    "ridx1": [
      2,
      14,
      15,
      26,
      44
    ],
    "drop1": [
      12
    ],
    "ing2": "CA_91_2_63_7.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "900c8c06a3fe064d59ba38292587eead403e8e79f424dc01fc02176ace2d0f0e"
  },
  {
    "file": "CA_159_2_910_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 910,
    "N": 159,
    "ing1": "CA_70_2_14_7.txt",
    "c1": 3,
    "ridx1": [
      1,
      37,
      41
    ],
    "drop1": [],
    "ing2": "CA_94_2_65_7.txt",
    "c2": 2,
    "ridx2": [
      28,
      92
    ],
    "drop2": [],
    "sha256": "e8964d1f191012c7a88ab93bd05c03525bade7f94ee9f0315fcd45e3d3ea6282"
  },
  {
    "file": "CA_160_2_924_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 924,
    "N": 160,
    "ing1": "CA_70_2_14_7.txt",
    "c1": 3,
    "ridx1": [
      1,
      37,
      41
    ],
    "drop1": [],
    "ing2": "CA_95_2_66_7.txt",
    "c2": 2,
    "ridx2": [
      10,
      46
    ],
    "drop2": [],
    "sha256": "62a483ab7971968e36580d118cb5e1f8a204a62a2a84cfdcd18e49d3fcb137d5"
  },
  {
    "file": "CA_162_2_1008_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 1008,
    "N": 162,
    "ing1": "CA_77_2_17_7.txt",
    "c1": 6,
    "ridx1": [
      0,
      1,
      3,
      5,
      2,
      4
    ],
    "drop1": [
      16
    ],
    "ing2": "CA_91_2_63_7.txt",
    "c2": 0,
    "ridx2": [],
    "drop2": [],
    "sha256": "0248b7aa11db10061d7e9bdca7b12a3df6e79b0d1f4b9dbd0d96e1a71260c230"
  },
  {
    "file": "CA_166_2_1122_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 1122,
    "N": 166,
    "ing1": "CA_77_2_17_7.txt",
    "c1": 4,
    "ridx1": [
      56,
      57,
      58,
      61
    ],
    "drop1": [],
    "ing2": "CA_95_2_66_7.txt",
    "c2": 2,
    "ridx2": [
      10,
      46
    ],
    "drop2": [],
    "sha256": "9f69cd91b33149bb404abd7cb68ae8a0561af50675e7b0631886d56be1b9d732"
  },
  {
    "file": "CA_167_2_1139_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 1139,
    "N": 167,
    "ing1": "CA_77_2_17_7.txt",
    "c1": 5,
    "ridx1": [
      56,
      57,
      58,
      61,
      62
    ],
    "drop1": [],
    "ing2": "CA_97_2_67_7.txt",
    "c2": 2,
    "ridx2": [
      3,
      7
    ],
    "drop2": [],
    "sha256": "6d2a09d77f13da38c8ea4c8fefac9e0057fda097b57edddf652b9876ffd5be7d"
  },
  {
    "file": "CA_168_2_1176_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 1176,
    "N": 168,
    "ing1": "CA_84_2_21_7.txt",
    "c1": 0,
    "ridx1": [],
    "drop1": [],
    "ing2": "CA_91_2_63_7.txt",
    "c2": 7,
    "ridx2": [
      0,
      1,
      2,
      3,
      4,
      5,
      6
    ],
    "drop2": [
      56,
      57,
      58,
      59,
      60,
      61,
      62
    ],
    "sha256": "51ca70e8aa7973f126558146e511c73a139e5ad82c54cff489829b7a1fe60746"
  },
  {
    "file": "CA_169_2_1197_7.txt",
    "kind": "Cor4.3",
    "v": 7,
    "k": 1197,
    "N": 169,
    "ing1": "CA_81_2_20_7.txt",
    "c1": 2,
    "ridx1": [
      0,
      51
    ],
    "drop1": [
      11
    ],
    "ing2": "CA_91_2_63_7.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "03a535545db1bbbcd370554bbc5c05bb0b679fff091ac2674e8621f8d9e9d079"
  },
  {
    "file": "CA_167_2_315_8.txt",
    "kind": "Cor4.3",
    "v": 8,
    "k": 315,
    "N": 167,
    "ing1": "CA_106_2_35_8.txt",
    "c1": 2,
    "ridx1": [
      12,
      38
    ],
    "drop1": [],
    "ing2": "CA_64_2_9_8.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "e76a4fffee496f49312462a69a365964e98b9b1d8a25d7ba67a22e808b03c8a4"
  },
  {
    "file": "CA_174_2_352_8.txt",
    "kind": "Cor4.3",
    "v": 8,
    "k": 352,
    "N": 174,
    "ing1": "CA_104_2_34_8.txt",
    "c1": 7,
    "ridx1": [
      0,
      8,
      38,
      88,
      90,
      18,
      63
    ],
    "drop1": [
      32,
      33
    ],
    "ing2": "CA_78_2_11_8.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "574e0ddee60f744b3a1420d1639e85f90bdb077f7686db6728fc5569558a86a5"
  },
  {
    "file": "CA_175_2_363_8.txt",
    "kind": "Cor4.3",
    "v": 8,
    "k": 363,
    "N": 175,
    "ing1": "CA_104_2_34_8.txt",
    "c1": 6,
    "ridx1": [
      15,
      23,
      24,
      36,
      70,
      29
    ],
    "drop1": [
      32
    ],
    "ing2": "CA_78_2_11_8.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "5bed90f88243a289889655b7a6b223a5e89893d6225064d640a164756f89693c"
  },
  {
    "file": "CA_191_2_889_8.txt",
    "kind": "PCAxBose",
    "v": 8,
    "k": 889,
    "N": 191,
    "ing1": "CA_135_2_100_8.txt",
    "ridx1": [
      0,
      64,
      84,
      94,
      104,
      74,
      114,
      124
    ],
    "other_cols": [
      0,
      1,
      2,
      3,
      4,
      5,
      6,
      7,
      80,
      98,
      99
    ],
    "sha256": "0b0a77ded22347825e9a7fc24c96e87740e1e8970dddccf89deee216a68b430f"
  },
  {
    "file": "CA_202_2_1416_8.txt",
    "kind": "PCAxBose",
    "v": 8,
    "k": 1416,
    "N": 202,
    "ing1": "CA_146_2_159_8.txt",
    "ridx1": [
      0,
      1,
      4,
      2,
      7,
      3,
      5,
      6
    ],
    "other_cols": [
      144,
      145,
      146,
      147,
      148,
      149,
      150,
      151,
      152,
      153,
      154,
      155,
      156,
      157,
      158
    ],
    "sha256": "6087b70d7217680779cc16eba6c73c895ef95c1138d6e997b5ab67161dce981d"
  },
  {
    "file": "CA_210_2_1458_8.txt",
    "kind": "Cor4.3",
    "v": 8,
    "k": 1458,
    "N": 210,
    "ing1": "CA_121_2_81_8.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_92_2_18_8.txt",
    "c2": 2,
    "ridx2": [
      5,
      42
    ],
    "drop2": [],
    "sha256": "674e670c941a69eb1a73de61a50b43250d9fb9426e12f7f8100f215e485632ea"
  },
  {
    "file": "CA_213_2_1476_8.txt",
    "kind": "Cor4.3",
    "v": 8,
    "k": 1476,
    "N": 213,
    "ing1": "CA_125_2_82_8.txt",
    "c1": 2,
    "ridx1": [
      28,
      120
    ],
    "drop1": [],
    "ing2": "CA_92_2_18_8.txt",
    "c2": 2,
    "ridx2": [
      5,
      42
    ],
    "drop2": [],
    "sha256": "b74ba89fb12b308be3441e88adc2483cf98f77802d01a0c72beec48646067305"
  },
  {
    "file": "CA_214_2_1672_8.txt",
    "kind": "Cor4.3",
    "v": 8,
    "k": 1672,
    "N": 214,
    "ing1": "CA_144_2_160_8.txt",
    "c1": 7,
    "ridx1": [
      72,
      73,
      75,
      77,
      74,
      78,
      79
    ],
    "drop1": [
      149,
      153,
      154,
      155,
      156,
      157,
      158,
      159
    ],
    "ing2": "CA_78_2_11_8.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "601affd7bf77c32da6146909af563fcb78dd1cfa605d01f2e1f4b214ddf62693"
  },
  {
    "file": "CA_215_2_1683_8.txt",
    "kind": "Cor4.3",
    "v": 8,
    "k": 1683,
    "N": 215,
    "ing1": "CA_144_2_160_8.txt",
    "c1": 6,
    "ridx1": [
      72,
      73,
      75,
      77,
      74,
      78
    ],
    "drop1": [
      153,
      154,
      155,
      156,
      157,
      158,
      159
    ],
    "ing2": "CA_78_2_11_8.txt",
    "c2": 1,
    "ridx2": [
      0
    ],
    "drop2": [],
    "sha256": "57e6f258b54e95aa569ffb6ee9583df71cfc35fb57344a4eaeae337dbda3b447"
  },
  {
    "file": "CA_216_2_2376_8.txt",
    "kind": "Cor4.3",
    "v": 8,
    "k": 2376,
    "N": 216,
    "ing1": "CA_104_2_34_8.txt",
    "c1": 6,
    "ridx1": [
      15,
      23,
      24,
      36,
      70,
      29
    ],
    "drop1": [
      32
    ],
    "ing2": "CA_120_2_80_8.txt",
    "c2": 2,
    "ridx2": [
      0,
      1
    ],
    "drop2": [
      72,
      73,
      74,
      75,
      76,
      77,
      78,
      79
    ],
    "sha256": "bd5f48087194cb977e45eaa3bbb2152e1aebee09e9519541686666d7175816b4"
  },
  {
    "file": "CA_424_2_735_12.txt",
    "kind": "Cor4.3",
    "v": 12,
    "k": 735,
    "N": 424,
    "ing1": "CA_144_2_7_12.txt",
    "c1": 3,
    "ridx1": [
      0,
      14,
      44
    ],
    "drop1": [],
    "ing2": "CA_292_2_105_12.txt",
    "c2": 9,
    "ridx2": [
      0,
      13,
      42,
      55,
      78,
      97,
      105,
      114,
      131
    ],
    "drop2": [],
    "sha256": "e8bcd03de7cfb3eba4c83c84540184aca777972f455f162233413f5f20862202"
  },
  {
    "file": "CA_425_2_742_12.txt",
    "kind": "Cor4.3",
    "v": 12,
    "k": 742,
    "N": 425,
    "ing1": "CA_144_2_7_12.txt",
    "c1": 5,
    "ridx1": [
      0,
      14,
      44,
      59,
      82
    ],
    "drop1": [],
    "ing2": "CA_293_2_106_12.txt",
    "c2": 7,
    "ridx2": [
      0,
      13,
      42,
      55,
      97,
      106,
      132
    ],
    "drop2": [],
    "sha256": "ecc73189ce6528b2704f27b4ff792d5d2d253597996837037871b0a449bbf296"
  },
  {
    "file": "CA_427_2_749_12.txt",
    "kind": "Cor4.3",
    "v": 12,
    "k": 749,
    "N": 427,
    "ing1": "CA_144_2_7_12.txt",
    "c1": 6,
    "ridx1": [
      0,
      14,
      44,
      59,
      82,
      102
    ],
    "drop1": [],
    "ing2": "CA_295_2_107_12.txt",
    "c2": 6,
    "ridx2": [
      0,
      15,
      22,
      48,
      76,
      116
    ],
    "drop2": [],
    "sha256": "2ce8961a770452e7da695bd39f78c4f4e6ef5c9132e4718d16f158cc4efa3997"
  },
  {
    "file": "CA_398_2_60_14.txt",
    "kind": "Cor4.3",
    "v": 14,
    "k": 60,
    "N": 398,
    "ing1": "CA_196_2_6_14.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_216_2_10_14.txt",
    "c2": 13,
    "ridx2": [
      0,
      1,
      2,
      3,
      4,
      5,
      6,
      7,
      8,
      9,
      10,
      204,
      212
    ],
    "drop2": [],
    "sha256": "5f04fd96334adfc686c565df0ca5abdfad8774a9121d59bc11d54f4af2129fa0"
  },
  {
    "file": "CA_640_2_576_16.txt",
    "kind": "PCAxBose",
    "v": 16,
    "k": 576,
    "N": 640,
    "ing1": "CA_400_2_34_16.txt",
    "ridx1": [
      0,
      22,
      23,
      58,
      226,
      136,
      2,
      56,
      80,
      169,
      192,
      193,
      227,
      250,
      284,
      362
    ],
    "other_cols": [
      32,
      33
    ],
    "sha256": "bf0858b1d74797e9bc0bec670052fd595b5a026265233e8ec98e3da7fd3d709b"
  },
  {
    "file": "CA_645_2_578_16.txt",
    "kind": "Cor4.3",
    "v": 16,
    "k": 578,
    "N": 645,
    "ing1": "CA_256_2_17_16.txt",
    "c1": 1,
    "ridx1": [
      0
    ],
    "drop1": [],
    "ing2": "CA_400_2_34_16.txt",
    "c2": 10,
    "ridx2": [
      7,
      51,
      119,
      120,
      163,
      176,
      220,
      233,
      290,
      347
    ],
    "drop2": [],
    "sha256": "bdb188ce3fb04e2c5ae633310a1ee26ad19da5db3430bf6c655c42e4ae1caf60"
  },
  {
    "file": "CA_669_2_594_16.txt",
    "kind": "Cor4.3",
    "v": 16,
    "k": 594,
    "N": 669,
    "ing1": "CA_285_2_18_16.txt",
    "c1": 4,
    "ridx1": [
      8,
      37,
      129,
      144
    ],
    "drop1": [],
    "ing2": "CA_400_2_34_16.txt",
    "c2": 12,
    "ridx2": [
      55,
      61,
      173,
      175,
      111,
      117,
      167,
      224,
      232,
      289,
      346,
      395
    ],
    "drop2": [
      32
    ],
    "sha256": "73316de39ca36f8fcc41fd34f3b33566eaf273deeadabac5dd2a2dc571a5e1bd"
  },
  {
    "file": "CA_670_2_612_16.txt",
    "kind": "Cor4.3",
    "v": 16,
    "k": 612,
    "N": 670,
    "ing1": "CA_285_2_18_16.txt",
    "c1": 5,
    "ridx1": [
      8,
      37,
      129,
      144,
      264
    ],
    "drop1": [],
    "ing2": "CA_400_2_34_16.txt",
    "c2": 10,
    "ridx2": [
      7,
      51,
      119,
      120,
      163,
      176,
      220,
      233,
      290,
      347
    ],
    "drop2": [],
    "sha256": "66ee3997f3c7e3c116c577d473d2fab0906e2df4608b884b069e819e0484eb56"
  },
  {
    "file": "CA_624_2_362_17.txt",
    "kind": "PCAxBose",
    "v": 17,
    "k": 362,
    "N": 624,
    "ing1": "CA_352_2_21_17.txt",
    "ridx1": [
      34,
      91,
      205,
      243,
      72,
      110,
      186,
      262,
      281,
      333,
      15,
      129,
      300,
      148,
      53,
      167,
      224
    ],
    "other_cols": [
      0,
      1,
      2,
      3,
      4,
      5,
      6,
      7,
      8,
      11,
      12,
      13,
      15,
      16,
      17,
      20
    ],
    "sha256": "ad3dc55803ec880d900396b8787ee5920557c7357cf4889569c6ebb3ee6d5fb3"
  }
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table-dir", default="table/arrays")
    ap.add_argument("--out-dir", default="wave11_repro_out")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    cache = {}
    ok = 0
    for rec in RECIPES:
        v = rec["v"]

        def get_arr(fn):
            if (fn, v) not in cache:
                cache[(fn, v)] = load_ca(os.path.join(args.table_dir, fn), v)
            return cache[(fn, v)]

        if rec["kind"] == "Cor4.3":
            mat = build_cor43(
                get_arr(rec["ing1"]), get_arr(rec["ing2"]), v,
                rec["c1"], rec["ridx1"], rec["drop1"],
                rec["c2"], rec["ridx2"], rec["drop2"],
            )
        else:
            mat = build_pca_bose(get_arr(rec["ing1"]), v, rec["ridx1"], rec["other_cols"])
        assert len(mat) == rec["N"] and len(mat[0]) == rec["k"]
        data = "".join(" ".join(map(str, r)) + "\n" for r in mat).encode("ascii")
        sha = hashlib.sha256(data).hexdigest()
        assert sha == rec["sha256"], f"SHA mismatch on {rec['file']}: {sha} != {rec['sha256']}"
        with open(os.path.join(args.out_dir, rec["file"]), "wb") as f:
            f.write(data)
        ok += 1
    print(f"Reproduced {ok}/{len(RECIPES)} arrays with 100% matching SHA-256 checksums.")


if __name__ == "__main__":
    main()
