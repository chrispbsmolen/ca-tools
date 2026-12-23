# CA(93; 2, 18, 8)

- **Credit:** David Christie and Kristina Stefanitsis
- **Witness file:** `CA_93_2_18_8.txt`
- **Claimed improvement:** `N = 93` (reduces previous table best `N = 104` by 11 rows)
AI tools used: yes

## Array Parameters & Structural Properties
- **Rows (`N`):** 93
- **Strength (`t`):** 2
- **Factors / Columns (`k`):** 18
- **Levels (`v`):** 8
- **Symbol alphabet:** `{0, 1, 2, 3, 4, 5, 6, 7}` (0-indexed integer symbols, whitespace-separated rows)
- **Tuple coverage:** All 9,792 required 2-tuples across all C(18, 2) = 153 factor combinations occur at least once (0 missing tuples; minimum tuple multiplicity 1, average multiplicity 1.45).
- **Orthogonality & symbol balance:** Non-orthogonal covering array (`N = 93 > v^t = 64`, not an orthogonal array `OA(93; 2, 18, 8)`); per-column symbol frequencies range from 9 to 15 across all 18 factors.

## Constructive Existence Note
This submission is a constructive existence result establishing `CAN(2, 18, 8) <= 93`. The array in `CA_93_2_18_8.txt` was produced by explicit construction using iterative refinement, constraint propagation and search partitioning, and the resulting matrix was verified exhaustively over all 9,792 required 2-tuples. Verification depends only on the explicit matrix in `CA_93_2_18_8.txt`.

Construction: one column and 5 rows added to the starting array, then single cells and pairs of cells changed by a deterministic tabu search until every pair was covered (corrected 2026-12-22 at the submitters' request, issue #351; first given as built from scratch)
Built from: table/arrays/CA_88_2_17_8.txt (Yang Yu, one column added to CA(88; 2, 16, 8) of Giovanni Arangio); 53 of its 88 rows remain, on the first 17 columns
Program: the array is given explicitly in CA_93_2_18_8.txt; check it with `python3 ca_verify.py submissions/christie-stefanitsis-t2v8-k18/CA_93_2_18_8.txt 2 8`
