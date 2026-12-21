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

Construction: explicit construction via iterative refinement and constraint propagation, given as an explicit array
Built from: N/A
Program: the array is given explicitly in CA_93_2_18_8.txt; check it with `python3 ca_verify.py submissions/christie-stefanitsis-t2v8-k18/CA_93_2_18_8.txt 2 8`
