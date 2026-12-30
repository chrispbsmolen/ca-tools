# Weight-Stratified Binary Power-CZ Construction Certificates (Strengths 6, 7, and 8)

Contributors: Muhamat Mohamed and Antigravity
AI tools used: yes

## Overview

This submission contains 10 exact `powercz-1` construction certificates (`t = 6, 7, 8`, `v = 2`) improving the live covering array table by a combined **-2,958 rows** (including `-711` rows on `CA(8, 361, 2)`, `-512` rows on `CA(8, 256, 2)`, `-387` rows on `CA(8, 289, 2)`, `-381` rows on `CA(6, 12167, 2)`, and `-301` rows on `CA(6, 15625, 2)`).

## Construction

Each certificate applies the Colbourn-Zhou power construction (`powercz-1`, Colbourn and Zhou 2012, Theorem 2.2 with Lemma 2.3) over `GF(q)^e` using a Reed-Solomon hash family of `M <= q + 1` rows. For binary strength-`t` tuples of Hamming weight `w`, Lemma 2.3 requires species `(t - w, w)` to be covered in strictly more than `(e - 1) * w * (t - w)` family rows (`1` row for `w in {0, t}`, rising smoothly to `(e - 1) * floor(t/2) * ceil(t/2) + 1` rows at the middle weights).

Rather than repeating a full covering array across all `M` family rows, we decouple the weight spectrum into specialized **symmetric and asymmetric weight-range quilting arrays** `WQA(N; t, q, [w_lo, w_hi])`:

1. **Short-orbit permutation-group weighted set cover (`programs/Wave29GroupQuilt.cs`):** For each prime power `q in {16, 17, 19, 23, 25, 27}` and target weight interval `[w_lo, w_hi]`, we form classical permutation groups `G` (without forced complementation, doubling orbit granularity): `2^4:F_20`, `2^4:A_5`, `PSL(2, 7)` on `14+8+1` points, `PSL(2, 11)` on `12+11` points, `PSL(2, 17)` on `18+1` points, `C_5^2:D_8` on the 5x5 grid, and `C_3^3:A_4` on `F_3^3`. We partition all `(t-subset, needed tuple)` pairs into exact `G`-orbits via `Stab_G(rep)`-orbits, enumerate short row orbits fixed by cyclic and 2- and 3-generator subgroups of `G`, and solve the minimum-row-count weighted set cover via multi-start ratio greedy plus PAWS-style element-weighted local search (Meagher and Stevens 2005). Every asymmetric block `L` covering `[w_lo, w_hi]` immediately yields its bit-complement `~L` covering `[t - w_hi, t - w_lo]`.
2. **Cell-level PAWS tabu polish (`programs/Wave29WeightQuilt.cs`):** On `t = 6, q = 19`, the `[2, 4]` and `[2, 3]` group-orbit blocks were further reduced by cell-level Hamming-1 PAWS tabu search (Nurmela 2004).
3. **Constant-tuple decoupling (`const2`):** On `CA(12652; 8, 289, 2)` (`q = 17, e = 2`), weights `0` and `8` are covered by an inline 2-row constant block (`0^17`, `1^17`) alongside 8 copies of `[1, 6]`, 8 copies of `[2, 7]`, and 1 copy of `[4, 4]` (`M = 18 = q + 1`), using zero table arrays.
4. **Optimal schedule selection (`programs/wave29_build_powercz.py`):** An exact branch-and-bound schedule optimizer selects the minimum-row combination of table arrays, `const2`, and symmetric/asymmetric weight-range blocks satisfying Lemma 2.3 for every weight `0..t`.

## Built from

Nine certificates combine verified non-Torres-Jimenez starting arrays from `table/arrays/` (all listed below) with our from-scratch weight-range quilting arrays; `CA_12652_8_289_2.cert.json` is built completely from scratch with no starting arrays from the table.

Who made each starting array:
- Ossama Moustafa: CA_1159_8_19_2.txt, CA_260_6_19_2.txt, CA_310_6_23_2.txt, CA_325_6_25_2.txt, CA_335_6_27_2.txt, CA_358_7_17_2.txt, CA_518_7_19_2.txt, CA_665_7_23_2.txt, CA_736_8_16_2.txt

## Program

All source code is included in `programs/`:
- `programs/Wave29GroupQuilt.cs`: C# 5 (.NET 4.x / Mono) short-orbit permutation-group weighted-set-cover solver with independent exhaustive verification.
- `programs/Wave29WeightQuilt.cs`: C# 5 (.NET 4.x / Mono) cell-level PAWS Hamming-1 tabu reducer with independent exhaustive verification.
- `programs/wave29_build_powercz.py`: Python 3 builder that assembles the 10 `powercz-1` certificates, computes exact canonical SHA-256 hashes, and writes `constructions.csv` and `HOW.md`.

Each certificate and every included quilting-array ingredient is independently verified from scratch by `tools/check_constructions.py`.

## Summary of New Records

| Certificate | t | v | k | New N | Previous Live N | Delta | Family M/(q+1) | Schedule |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CA_4760_6_6859_2.cert.json` | 6 | 2 | 6,859 | 4,760 | 4,832 | -72 | 19/20 | 11x table CA_260_6_19_2.txt (N=260); 4x wt[2,4] (N=251); 2x wt[2,3] + 2x ~wt[3,4] (N=224 each) |
| `CA_5490_6_12167_2.cert.json` | 6 | 2 | 12,167 | 5,490 | 5,871 | -381 | 19/24 | 3x table CA_310_6_23_2.txt (N=310); 6x wt[1,4] + 6x ~wt[2,5] (N=290 each); 2x wt[1,3] + 2x ~wt[3,5] (N=270 each) |
| `CA_5855_6_15625_2.cert.json` | 6 | 2 | 15,625 | 5,855 | 6,156 | -301 | 19/26 | 11x table CA_325_6_25_2.txt (N=325); 4x wt[2,4] (N=305); 2x wt[2,3] + 2x ~wt[3,4] (N=265 each) |
| `CA_6285_6_19683_2.cert.json` | 6 | 2 | 19,683 | 6,285 | 6,346 | -61 | 19/28 | 15x table CA_335_6_27_2.txt (N=335); 2x wt[1,3] + 2x ~wt[3,5] (N=315 each) |
| `CA_4446_7_289_2.cert.json` | 7 | 2 | 289 | 4,446 | 4,630 | -184 | 13/18 | 11x table CA_358_7_17_2.txt (N=358); 2x wt[3,4] (N=254) |
| `CA_6466_7_361_2.cert.json` | 7 | 2 | 361 | 6,466 | 6,710 | -244 | 13/20 | 7x table CA_518_7_19_2.txt (N=518); 4x wt[2,5] (N=492); 2x wt[3,4] (N=436) |
| `CA_8527_7_529_2.cert.json` | 7 | 2 | 529 | 8,527 | 8,632 | -105 | 13/24 | 11x table CA_665_7_23_2.txt (N=665); 2x wt[3,4] (N=606) |
| `CA_11968_8_256_2.cert.json` | 8 | 2 | 256 | 11,968 | 12,480 | -512 | 17/17 | 8x table CA_736_8_16_2.txt (N=736); 7x wt[2,6] (N=704); 1x wt[3,4] + 1x ~wt[4,5] (N=576 each) |
| `CA_12652_8_289_2.cert.json` | 8 | 2 | 289 | 12,652 | 13,039 | -387 | 18/18 | 1x const2 (N=2, wt {0,8}); 8x wt[1,6] + 8x ~wt[2,7] (N=750 each); 1x wt[4,4] (N=650) |
| `CA_18975_8_361_2.cert.json` | 8 | 2 | 361 | 18,975 | 19,686 | -711 | 17/20 | 13x table CA_1159_8_19_2.txt (N=1159); 2x wt[3,5] (N=1020); 1x wt[3,4] + 1x ~wt[4,5] (N=934 each) |
