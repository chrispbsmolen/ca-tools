# CA(112; 3, 17, 4)

- **Credit:** David Christie and Kristina Stefanitsis
- **Witness file:** `CA_112_3_17_4.txt`
- **Claimed improvement:** `N = 112` (reduces previous table best `N = 124` by 12 rows)
AI tools used: yes

## Array Parameters & Structural Properties
- **Rows (`N`):** 112
- **Strength (`t`):** 3
- **Factors / Columns (`k`):** 17
- **Levels (`v`):** 4
- **Symbol alphabet:** `{0, 1, 2, 3}` (0-indexed integer symbols, whitespace-separated rows)
- **Tuple coverage:** All 43,520 required 3-tuples across all C(17, 3) = 680 factor combinations occur at least once (0 missing tuples; minimum tuple multiplicity 1, average multiplicity 1.75).
- **Orthogonality & symbol balance:** Non-orthogonal covering array (`N = 112 > v^t = 64`, not an orthogonal array `OA(112; 3, 17, 4)`); per-column symbol frequencies range from 28 to 28 across all 17 factors.

## Constructive Existence Note
This submission is a constructive existence result establishing `CAN(3, 17, 4) <= 112`. The array in `CA_112_3_17_4.txt` was produced by explicit construction using iterative refinement, constraint propagation and search partitioning, and the resulting matrix was verified exhaustively over all 43,520 required 3-tuples. Verification depends only on the explicit matrix in `CA_112_3_17_4.txt`.

Construction: explicit construction via iterative refinement and constraint propagation, given as an explicit array
Built from: N/A
Program: the array is given explicitly in CA_112_3_17_4.txt; check it with `python3 ca_verify.py submissions/christie-stefanitsis-t3v4-k17/CA_112_3_17_4.txt 3 4`
