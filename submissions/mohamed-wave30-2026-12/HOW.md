# Non-Binary Tau-Stratified Power-CZ Construction Certificates (Strengths 4 and 5; v = 3, 4, 6)

Contributors: Muhamat Mohamed and Antigravity
AI tools used: yes

## Overview

This submission contains 9 exact `powercz-1` construction certificates across non-binary alphabets (`t = 4, 5`; `v = 3, 4, 6`), improving the live covering array table by **-2,359 total rows** (including `-972` rows on `CA(4, 12167, 6)`, `-366` rows on `CA(4, 24389, 4)`, `-359` rows on `CA(5, 24389, 3)`, `-280` rows on `CA(4, 32768, 4)`, and `-257` rows on `CA(5, 19683, 3)`).

## Construction

Each certificate applies the Colbourn-Zhou power construction (`powercz-1`, Colbourn and Zhou 2012, Theorem 2.2 with Lemma 2.3) over `GF(q)^3` (`e = 3`) with a Reed-Solomon hash family of `M <= q + 1` rows. Under Lemma 2.3, each tuple species `S` of size `t` over `v` symbols must be covered in strictly more than `2 * tau(S)` family rows, where `tau(S)` is the number of unequal entry pairs in `S`. For non-binary alphabets, top-`tau` species form a small fraction of all `v^t` tuples (e.g., all-distinct 4-tuples `tau = 6` are only `9.4%` of tuples at `t = 4, v = 4` and `27.8%` at `t = 4, v = 6`; `tau = 8` is `37.0%` at `t = 5, v = 3`).

We build specialized `tau >= tau_min` quilting arrays `QA(N; t, q, v, tau >= tau_min)` via three complementary mechanisms:
1. **Constant-tuple decoupling (`const_v`):** Whenever `M_top + 1 <= q + 1`, an inline `v`-row constant block (`0^q, ..., (v-1)^q`) covers all `tau = 0` species, allowing the remaining blocks to drop constant rows and target `tau >= 3` or higher.
2. **Group-orbit tau-quilting + PAWS polish (`programs/Wave26OrbitQuilt.cs` + `programs/Wave26TauQuilt.cs`):** On `t = 4, v = 4` (`q = 27, 29`, `tau = 6`), `t = 4, v = 6` (`q = 23`, `tau = 6`), and `t = 5, v = 3` (`q = 27`, `tau = 8`), the top-`tau` blocks are built completely from scratch using `Z_q x Z_v` group-orbit set cover with targeted greedy tail (Meagher and Stevens 2005) followed by PAWS breakout-weighted Hamming-1 tabu row reduction (Nurmela 2004).
3. **Table-seeded PAWS tau-reduction (`programs/Wave26TauQuilt.cs`):** For intermediate `tau` tiers (and `t = 4, v = 4, q = 32, 37` / `t = 5, v = 3, q = 29` top tiers), we start from verified non-Torres-Jimenez table covering arrays (truncating to `q` columns when `k > q`), prune zero-unique rows for `tau >= tau_min` (for example, `CA_1392_5_29_3.txt` immediately drops 87 zero-unique rows for `tau >= 7`), and apply PAWS breakout-weighted Hamming-1 tabu row reduction.

## Built from

All starting arrays come from verified non-Torres-Jimenez entries of `table/arrays/` (used directly as `table` ingredients or as starting seeds for PAWS `tau >= tau_min` reduction, as detailed per certificate in `constructions.csv`).

Who made each starting array:
- Craig Vander Galien: CA_1392_5_29_3.txt, CA_5034_4_23_6.txt, CA_978_5_25_3.txt
- Dimitrios Noulas: CA_312_4_29_3.txt
- Jack Yuan: CA_1012_4_35_4.txt, CA_1120_4_38_4.txt, CA_1350_5_27_3.txt, CA_976_4_28_4.txt, CA_988_4_30_4.txt

## Program

All source code is included in `programs/`:
- `programs/Wave26OrbitQuilt.cs`: C# 5 (.NET 4.x / Mono) group-orbit + targeted-tail `tau`-quilting solver with exhaustive verification.
- `programs/Wave26TauQuilt.cs`: C# 5 (.NET 4.x / Mono) PAWS breakout-weighted Hamming-1 tabu `tau`-quilting reducer with exhaustive verification.
- `programs/wave30_build_powercz.py`: Python 3 builder that assembles the 9 `powercz-1` certificates, computes exact canonical SHA-256 hashes, and writes `constructions.csv` and `HOW.md`.

Every certificate and every quilting-array ingredient is independently verified from scratch by `tools/check_constructions.py`.

## Summary of New Records

| Certificate | t | v | k | New N | Previous Live N | Delta | Family M/(q+1) | Schedule |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CA_3388_4_24389_3.cert.json` | 4 | 3 | 24,389 | 3,388 | 3,412 | -24 | 11/30 | 7x table CA_312_4_29_3.txt (N=312); 2x tau>=4 (PAWS-pruned, N=308); 2x tau>=5 (PAWS-pruned, N=294) |
| `CA_12188_4_19683_4.cert.json` | 4 | 4 | 19,683 | 12,188 | 12,207 | -19 | 14/28 | 1x const_4 (N=4, tau=0); 11x tau>=3 (PAWS-pruned, N=972); 2x tau>=6 (orbit+PAWS, N=746) |
| `CA_12430_4_24389_4.cert.json` | 4 | 4 | 24,389 | 12,430 | 12,796 | -366 | 14/30 | 1x const_4 (N=4, tau=0); 11x tau>=3 (PAWS-pruned, N=984); 2x tau>=6 (orbit+PAWS, N=801) |
| `CA_12828_4_32768_4.cert.json` | 4 | 4 | 32,768 | 12,828 | 13,108 | -280 | 14/33 | 1x const_4 (N=4, tau=0); 11x tau>=3 (PAWS-pruned, N=1008); 2x tau>=6 (PAWS-pruned, N=868) |
| `CA_14142_4_50653_4.cert.json` | 4 | 4 | 50,653 | 14,142 | 14,193 | -51 | 14/38 | 1x const_4 (N=4, tau=0); 9x tau>=3 (PAWS-pruned, N=1116); 2x tau>=5 (PAWS-pruned, N=1101); 2x tau>=6 (PAWS-pruned, N=946) |
| `CA_63443_4_12167_6.cert.json` | 4 | 6 | 12,167 | 63,443 | 64,415 | -972 | 14/24 | 1x const_6 (N=6, tau=0); 9x tau>=3 (PAWS-pruned, N=5019); 2x tau>=5 (PAWS-pruned, N=5005); 2x tau>=6 (orbit+PAWS, N=4128) |
| `CA_16578_5_15625_3.cert.json` | 5 | 3 | 15,625 | 16,578 | 16,609 | -31 | 17/26 | 1x table CA_978_5_25_3.txt (N=978); 16x tau>=4 (PAWS-pruned, N=975) |
| `CA_22676_5_19683_3.cert.json` | 5 | 3 | 19,683 | 22,676 | 22,933 | -257 | 17/28 | 9x table CA_1350_5_27_3.txt (N=1350); 4x tau>=6 (PAWS-pruned, N=1345); 2x tau>=7 (PAWS-pruned, N=1338); 2x tau>=8 (orbit+PAWS, N=1235) |
| `CA_23288_5_24389_3.cert.json` | 5 | 3 | 24,389 | 23,288 | 23,647 | -359 | 17/30 | 9x table CA_1392_5_29_3.txt (N=1392); 4x tau>=6 (PAWS-pruned, N=1385); 4x tau>=7 (PAWS-pruned, N=1305) |
