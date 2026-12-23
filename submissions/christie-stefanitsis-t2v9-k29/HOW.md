# CA(122; 2, 29, 9)

- **Credit:** David Christie and Kristina Stefanitsis
- **Witness file:** `CA_122_2_29_9.txt`
- **Claimed improvement:** `N = 122` (reduces previous table best `N = 144` by 22 rows)
AI tools used: yes

## Array Parameters & Structural Properties
- **Rows (`N`):** 122
- **Strength (`t`):** 2
- **Factors / Columns (`k`):** 29
- **Levels (`v`):** 9
- **Symbol alphabet:** `{0, 1, 2, 3, 4, 5, 6, 7, 8}` (0-indexed integer symbols, whitespace-separated rows)
- **Tuple coverage:** All 32,886 required 2-tuples across all C(29, 2) = 406 factor combinations occur at least once (0 missing tuples; minimum tuple multiplicity 1, average multiplicity 1.51).
- **Orthogonality & symbol balance:** Non-orthogonal covering array (`N = 122 > v^t = 81`, not an orthogonal array `OA(122; 2, 29, 9)`); per-column symbol frequencies range from 10 to 17 across all 29 factors.

## Constructive Existence Note
This submission is a constructive existence result establishing `CAN(2, 29, 9) <= 122`. The array in `CA_122_2_29_9.txt` was produced by explicit construction using iterative refinement, constraint propagation and search partitioning, and the resulting matrix was verified exhaustively over all 32,886 required 2-tuples. Verification depends only on the explicit matrix in `CA_122_2_29_9.txt`.

Construction: one column and 5 rows added to the starting array, then single cells and pairs of cells changed by a deterministic tabu search until every pair was covered (corrected 2026-12-22 at the submitters' request, issue #351; first given as built from scratch)
Built from: table/arrays/CA_117_2_28_9.txt (Yang Yu, one column added to CA(117; 2, 27, 9) of Giovanni Arangio); 59 of its 117 rows remain, on the first 28 columns
Program: the array is given explicitly in CA_122_2_29_9.txt; check it with `python3 ca_verify.py submissions/christie-stefanitsis-t2v9-k29/CA_122_2_29_9.txt 2 9`
