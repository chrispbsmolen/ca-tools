# Non-Binary Tau-Stratified Power-CZ Construction Certificates (Strengths 3, 4, 5, and 6; v = 3, 4)

Contributors: Muhamat Mohamed and Antigravity
AI tools used: yes

## Overview

This submission contains 8 exact `powercz-1` construction certificates across all four non-binary strengths `t = 3, 4, 5, 6` (`v = 3, 4`), improving the live covering array table by **-2,587 total rows** (including `-1,428` rows on `CA(6, 529, 3)`, `-742` rows on `CA(6, 361, 3)`, `-281` rows on `CA(5, 29791, 3)`, and `-84` rows on `CA(4, 19683, 3)`).

## Construction

Each certificate applies the Colbourn-Zhou power construction (`powercz-1`, Colbourn and Zhou 2012, Theorem 2.2 with Lemma 2.3) over `GF(q)^e` with a Reed-Solomon hash family of `M <= q + 1` rows. Under Lemma 2.3, each tuple species `S` of size `t` over `v` symbols must be covered in strictly more than `(e - 1) * tau(S)` family rows, where `tau(S)` is the number of unequal entry pairs in `S`. For non-binary alphabets, top-`tau` species form a small fraction of all `v^t` tuples and benefit strongly from balanced rows (e.g., species `(2,2,2)` at `t = 6, v = 3` has `tau = 12`, only `90/729 = 12.3%` of tuples, with `+32%` to `+41%` higher hit density in balanced rows; all-distinct triples `(1,1,1)` at `t = 3, v = 3` have `tau = 3`, `6/27 = 22.2%` of tuples).

We build specialized `tau >= tau_min` quilting arrays `QA(N; t, q, v, tau >= tau_min)` via three complementary mechanisms:
1. **Non-binary generalized short-orbit permutation-group WSC (`programs/Wave31NonBinGroupQuilt.cs`):** Extends permutation-group weighted set cover (Meagher and Stevens 2005) to non-binary alphabets over product actions `G = G_col x H_sym <= S_q x S_v`. A non-binary constraint union-find solver discovers short row orbits fixed by cyclic and 2-generator subgroups of `G`, and fast incremental-`wgain` PAWS-weighted local search solves the resulting weighted set cover over exact `(Stab(rep) x H_sym)` tuple orbits:
   - `t = 6, v = 3, q = 23, tau = 12`: `PSL(2,7) x S_3` (acting on `14 + 8 + 1` points) yields a 10-orbit `QA(2736; 6, 23, 3, tau >= 12)` (saving `-1,441` rows over `CA_4177_6_23_3.txt` and staying under `INGREDIENT_WORK` alongside 12 direct `table` blocks).
   - `t = 6, v = 3, q = 19`: `AGL_6(1,19) x S_3` yields `QA(2280; 6, 19, 3, tau >= 12)` (8 orbits) and `QA(3192; 6, 19, 3, tau >= 11)` (11 orbits), paired with 10 direct `table` blocks of `CA_3620_6_19_3.txt`.
   - `t = 5, v = 3, q = 31`: `AGL_5(1,31) x S_3` yields `QA(1116; 5, 31, 3, tau >= 8)` (6 orbits) and `QA(1302; 5, 31, 3, tau >= 7)` (7 orbits).
   - `t = 4, v = 3, q = 27`: `(3^3 : C_6) x Z_3` yields `QA(252; 4, 27, 3, tau >= 5)` (6 orbits).
2. **Disjoint-row column relabeling & constant-tuple decoupling (`programs/wave31_relabel_const.py`):** When a verified non-Torres-Jimenez starting array has `v` pairwise-disjoint rows that are not literally constant (`CA_54_3_18_3.txt`, `CA_128_3_32_4.txt`, `CA_1488_5_33_3.txt`), independent per-column symbol permutations turn those `v` disjoint rows into literal constant rows `0^q, ..., (v-1)^q` without changing coverage. Decoupling them into one inline `const_v` block lets every remaining block drop all `v` constant rows.
3. **Table-seeded PAWS tau-reduction (`programs/Wave26TauQuilt.cs`):** At `t = 3` (`v = 3, q = 13, 16, 17`; `v = 4, q = 32`), we prune zero-unique rows for `tau = 3` (e.g., `CA_128_3_32_4.txt` immediately drops 12 zero-unique rows to `N = 116`) and apply PAWS breakout-weighted Hamming-1 tabu row reduction (Nurmela 2004).

## Built from

All starting arrays come from verified non-Torres-Jimenez entries of `table/arrays/` (used directly as `table` ingredients or as starting seeds for constant-row relabeling and PAWS `tau >= tau_min` reduction, as detailed per certificate in `constructions.csv`).

Who made each starting array:
- Christopher Smolen: CA_45_3_14_3.txt, CA_51_3_16_3.txt
- Craig Vander Galien: CA_1488_5_33_3.txt, CA_297_4_27_3.txt
- Giovanni Arangio: CA_128_3_32_4.txt
- Jack Yuan: CA_3620_6_19_3.txt, CA_4177_6_23_3.txt
- Timothée Raso: CA_54_3_18_3.txt

## Program

All source code and group generator files are included in `programs/`:
- `programs/Wave31NonBinGroupQuilt.cs`: C# 5 (.NET 4.x / Mono) non-binary generalized short-orbit permutation-group WSC solver with exhaustive verification.
- `programs/Wave26TauQuilt.cs`: C# 5 (.NET 4.x / Mono) PAWS breakout-weighted Hamming-1 tabu `tau`-quilting reducer with exhaustive verification.
- `programs/wave31_relabel_const.py`: Python 3 utility that finds maximum cliques of pairwise-disjoint rows and applies per-column symbol relabeling to isolate constant rows.
- `programs/wave31_build_powercz.py`: Python 3 builder that assembles the 8 `powercz-1` certificates, computes exact canonical SHA-256 hashes, checks Pareto optimality and open-PR disjointness, and writes `constructions.csv` and `HOW.md`.
- `programs/q23_PSL2_7_14_8_1_nc.grp` and `programs/q27_3e3_C6_nc.grp`: column-permutation generator files for `PSL(2,7)` on `14 + 8 + 1` points and `3^3 : C_6` on 27 points.

Every certificate and every quilting-array ingredient is independently verified from scratch by `tools/check_constructions.py`.

## Summary of New Records

| Certificate | t | v | k | New N | Previous Live N | Delta | Family M/(q+1) | Schedule |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CA_417_3_28561_3.cert.json` | 3 | 3 | 28,561 | 417 | 423 | -6 | 11/14 | 1x const_3 (N=3, tau=0); 7x tau>=2 (const-pruned, N=42); 3x tau>=3 (PAWS-pruned, N=40) |
| `CA_465_3_65536_3.cert.json` | 3 | 3 | 65,536 | 465 | 483 | -18 | 11/17 | 1x const_3 (N=3, tau=0); 7x tau>=2 (const-pruned, N=48); 3x tau>=3 (PAWS-pruned, N=42) |
| `CA_501_3_83521_3.cert.json` | 3 | 3 | 83,521 | 501 | 513 | -12 | 11/18 | 1x const_3 (N=3, tau=0); 7x tau>=2 (relabeled const-pruned, N=51); 3x tau>=3 (PAWS-pruned, N=47) |
| `CA_856_3_32768_4.cert.json` | 3 | 4 | 32,768 | 856 | 872 | -16 | 8/33 | 1x const_4 (N=4, tau=0); 5x tau>=2 (relabeled const-pruned, N=124); 2x tau>=3 (zero-unique pruned, N=116) |
| `CA_3153_4_19683_3.cert.json` | 4 | 3 | 19,683 | 3,153 | 3,237 | -84 | 12/28 | 1x const_3 (N=3, tau=0); 9x tau>=3 (const-pruned, N=294); 2x tau>=5 (short-orbit 3^3:C_6 x Z_3 WSC, N=252) |
| `CA_24144_5_29791_3.cert.json` | 5 | 3 | 29,791 | 24,144 | 24,425 | -281 | 18/32 | 1x const_3 (N=3, tau=0); 13x tau>=4 (relabeled const-pruned, N=1485); 2x tau>=7 (short-orbit AGL_5(1,31) x S_3 WSC, N=1302); 2x tau>=8 (short-orbit AGL_5(1,31) x S_3 WSC, N=1116) |
| `CA_44864_6_361_3.cert.json` | 6 | 3 | 361 | 44,864 | 45,606 | -742 | 13/20 | 10x table CA_3620_6_19_3.txt (N=3620); 2x tau>=11 (short-orbit AGL_6(1,19) x S_3 WSC, N=3192); 1x tau>=12 (short-orbit AGL_6(1,19) x S_3 WSC, N=2280) |
| `CA_52860_6_529_3.cert.json` | 6 | 3 | 529 | 52,860 | 54,288 | -1428 | 13/24 | 12x table CA_4177_6_23_3.txt (N=4177); 1x tau>=12 (short-orbit PSL(2,7) x S_3 WSC, N=2736) |
