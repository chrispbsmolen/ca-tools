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

Construction: explicit construction via iterative refinement and constraint propagation, given as an explicit array
Built from: N/A
Program: the array is given explicitly in CA_183_4_13_3.txt; check it with `python3 ca_verify.py submissions/christie-stefanitsis-t4v3-k13/CA_183_4_13_3.txt 4 3`
