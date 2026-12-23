# CA(183; 4, 13, 3)

- **Credit:** David Christie and Kristina Stefanitsis
- **Witness file:** `CA_183_4_13_3.txt`
- **Claimed improvement:** `N = 183` (reduces previous table best `N = 195` by 12 rows)
AI tools used: yes

## Array Parameters & Structural Properties
- **Rows (`N`):** 183
- **Strength (`t`):** 4
- **Factors / Columns (`k`):** 13
- **Levels (`v`):** 3
- **Symbol alphabet:** `{0, 1, 2}` (0-indexed integer symbols, whitespace-separated rows)
- **Tuple coverage:** All 57,915 required 4-tuples across all C(13, 4) = 715 factor combinations occur at least once (0 missing tuples; minimum tuple multiplicity 1, average multiplicity 2.26).
- **Orthogonality & symbol balance:** Non-orthogonal covering array (`N = 183 > v^t = 81`, not an orthogonal array `OA(183; 4, 13, 3)`); per-column symbol frequencies range from 51 to 66 across all 13 factors.

## Constructive Existence Note
This submission is a constructive existence result establishing `CAN(4, 13, 3) <= 183`. The array in `CA_183_4_13_3.txt` was produced by explicit construction using iterative refinement, constraint propagation and search partitioning, and the resulting matrix was verified exhaustively over all 57,915 required 4-tuples. Verification depends only on the explicit matrix in `CA_183_4_13_3.txt`.

Construction: one column added at 190 rows with a deterministic tabu search on single cells and pairs of cells, then rows removed one at a time with repair, down to 183 (corrected 2026-12-22 at the submitters' request, issue #351; first given as built from scratch)
Built from: table/arrays/CA_168_4_12_3.txt (Craig Vander Galien); 156 of its 168 rows remain, on the first 12 columns
Program: the array is given explicitly in CA_183_4_13_3.txt; check it with `python3 ca_verify.py submissions/christie-stefanitsis-t4v3-k13/CA_183_4_13_3.txt 4 3`
