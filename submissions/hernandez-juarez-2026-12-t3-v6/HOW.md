# Strength-3 Covering Array Upper Bounds (v = 6)

Submitter: Juan Antonio Hernández Juárez <juanantonioh120@gmail.com>
AI tools used: yes

## Summary of Verified Arrays

- `CA_290_3_7_6.txt`: **CA(290; 3, 7, 6)** — ties previous live bound `290` (CITED, Torres Jimenez, no array file) and supplies the first verified explicit array; SHA-256: `fd719a1f5329ae5f6026d473aee0dda91602db500f692bceb78d665e45641cec`.
- `CA_298_3_8_6.txt`: **CA(298; 3, 8, 6)** — improves previous live bound `301` (CITED, Torres Jimenez, no array file) by `-3` rows and supplies the first verified explicit array; SHA-256: `c2167f10186720cb9dd58291167184f51c08acb5c00418bdb1098353da8136cf`.
- `CA_496_3_14_6.txt`: **CA(496; 3, 14, 6)** — improves previous live bound `498` (CITED, Chateauneuf-Kreher doubling postop NCK, no array file) by `-2` rows and supplies the first verified explicit array; SHA-256: `c10ecdd39aa14c51f873b24daa081bec68f04e32bc025ab21de9828e90d832b1`.
- `CA_503_3_15_6.txt`: **CA(503; 3, 15, 6)** — improves previous live bound `506` (CITED, Chateauneuf-Kreher doubling postop NCK, no array file) by `-3` rows and supplies the first verified explicit array; SHA-256: `d93ad309396230ed62f72d3deb31d1e060c91abb9aebf8af09be10686850d575`.
- `CA_505_3_16_6.txt`: **CA(505; 3, 16, 6)** — improves previous live bound `510` (CITED, Chateauneuf-Kreher doubling postop NCK, no array file) by `-5` rows and supplies the first verified explicit array; SHA-256: `f32c8c584afec0efcd4cbebf3abd1fe043ef4d2fc1557df6d24a38681f7c8539`.

## Construction

1. **Row-deletion post-optimization (`k = 8, 7`):** Starting from the first 8 columns of `table/arrays/CA_340_3_9_6.txt`, iterative minimum-unique-loss row deletion with single-cell missing-tuple guided Simulated Annealing (`ca_tabu.cpp --sa`) and hybrid Large Neighborhood Search (`CaDiCaL 1.9.5` + `Glucose4` RC2) reduced `k = 8` from `340 -> 300 -> 299 -> 298`. Slicing `CA_298_3_8_6.txt` to its first 7 columns and applying SA row-deletion post-optimization produced `CA_290_3_7_6.txt`.
2. **Chateauneuf-Kreher strength-3 doubling + SA post-optimization (`k = 14, 15, 16`):** Using the exact Chateauneuf-Kreher (2002) doubling construction `[A | A]` stacked with `[B | (B + d) mod 6]` for `d = 1..5`:
   - `A = CA_290_3_7_6.txt` and `B = table/arrays/CA_42_2_8_6.txt[:, :7]` produced `CA(500; 3, 14, 6)`, peeled via pure SA (`ca_tabu.cpp --sa`, 12 threads) to `CA_496_3_14_6.txt`.
   - `A = CA_298_3_8_6.txt` and `B = table/arrays/CA_42_2_8_6.txt` produced `CA(508; 3, 16, 6)`, peeled via pure SA to `CA_505_3_16_6.txt`.
   - Projecting `CA_505_3_16_6.txt` to its first 15 columns and peeling 2 rows via pure SA produced `CA_503_3_15_6.txt`.

## Built From

- `table/arrays/CA_340_3_9_6.txt` from `chrispbsmolen/ca-tools` (credited to Bai XunDi, Alexander LaVerdi, and Christopher Smolen; SHA-256 `58e0ee1524aff40921ed95103607e06ac406ba4a064c020500704a9d3f7ec100`), sliced to 8 columns for `CA_298_3_8_6.txt` (and subsequently to 7 columns for `CA_290_3_7_6.txt`).
- `table/arrays/CA_42_2_8_6.txt` from `chrispbsmolen/ca-tools` (credited to Oleksii Kukuiev; SHA-256 `67915fc87237d580cb6ed2e56245a3befb4128ab5f57ada5d9f1384608b39abf`), used as the strength-2 ingredient in Chateauneuf-Kreher doubling for `k = 16`, `k = 15`, and (first 7 columns) `k = 14`.
- Table reference: C. Smolen, *ca-tools: a maintained table of covering arrays*, doi:10.5281/zenodo.24168008.
- No withdrawn arrays were used.

Program: Custom C++17 single-cell missing-tuple guided Simulated Annealing solver (`ca_tabu.cpp --sa`, compiled with `g++ -O3 -march=native -std=c++17 -pthread` on Linux x86_64, 12 threads, base seeds `20261222` / `20261225`, initial temperatures `T0 in (0.42, 0.5, 0.52, 0.58)`, `max-steps = 900000000`) plus Python Chateauneuf-Kreher doubling (`np.vstack([np.hstack([A, A])] + [np.hstack([B, (B + d) % 6]) for d in range(1, 6)])`) and `python-sat` hybrid LNS (`CaDiCaL 1.9.5` + `Glucose4` RC2). Because the search is stochastic, each array file in this submission is its own self-contained certificate.

## Verification

Every array in this submission folder passed:
1. Official `chrispbsmolen/ca-tools` C verifier (`ca_verify`) and independent crosschecker (`ca_crosscheck`): exact `(N, k)` dimensions, alphabet `{0..5}`, `0` missing 3-tuples.
2. Official `chrispbsmolen/ca-tools` submission checker (`tools/check_submission.py`): exit status `0` (`Result: PASS`).
