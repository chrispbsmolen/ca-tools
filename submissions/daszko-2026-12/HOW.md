# Strength-3 Covering Array Upper Bounds (v = 5, 6, 7, 9)

Submitter: Piotr Daszko (testItRight GmbH)
AI tools used: yes

Construction:
Iterative minimum-unique-loss row deletion followed by Nurmela-style missing-tuple guided local-search repair (Nayeri, Colbourn and Konjevod 2013; Nurmela 2004). Three arrays (v = 5, 6) are post-optimizations of existing verified table arrays; three arrays (v = 7, 9) are post-optimizations of algebraic starters constructed from scratch (Chateauneuf-Kreher doubling over GF(9) using Bush OA(729; 3, 10, 9) + 8 shifted Bose OA(81; 2, 10, 9), and a C_14 x H_21 dihedral-palindromic group-orbit starter for v = 7).

Built from:
- `CA_481_3_13_6.txt`: started from `table/arrays/CA_482_3_13_6.txt` by Brynn Bates (pr-248, SHA-256 `3a50d4f071982e30890bcfe3803818ee520deaba43ddb2a2a06363043cce6f15`), which itself extends `table/arrays/CA_456_3_12_6.txt` by Kevin Grey (pr-21, SHA-256 `6d6ef19e62d03738b258b5098a2c67177ea381f25d8c5405146d3fa5af84c371`, PSL(2,5) orbits on P^1(F_5)). Full 482 x 13 matrix unfrozen prior to row deletion.
- `CA_324_3_35_5.txt`: started from the first 35 columns of `table/arrays/CA_325_3_36_5.txt` by Mickael Bergeron (pr-1, SHA-256 `b52353d109b04fabcd05b934d5b827f837a4333722af2e411c0f1cadbd80800f`, Raaphorst-Moura-Stevens extension).
- `CA_323_3_34_5.txt`: started from the first 34 columns of `table/arrays/CA_325_3_36_5.txt` by Mickael Bergeron (pr-1, SHA-256 `b52353d109b04fabcd05b934d5b827f837a4333722af2e411c0f1cadbd80800f`, Raaphorst-Moura-Stevens extension).
- `CA_1376_3_13_9.txt`: built from scratch (no downloaded base array). Starter constructed over GF(9) via Chateauneuf-Kreher doubling of Bush OA(729; 3, 10, 9) and 8 shifted Bose OA(81; 2, 10, 9) blocks (1377 x 20), sliced to its first 13 columns.
- `CA_594_3_13_7.txt` and `CA_589_3_12_7.txt`: built from scratch (no downloaded base array). Starter constructed via a C_14 x H_21 dihedral-palindromic group-orbit construction (595 x 14), sliced to its first 13 and 12 columns respectively.
- Table data cited: C. Smolen, ca-tools: a maintained table of covering arrays, doi:10.5281/zenodo.24168008. No withdrawn arrays were used.

Program:
All six arrays were produced by custom C99 single-cell Hamming-1 missing-tuple guided local-search solvers compiled with `clang -O3 -march=native` on Apple Silicon (M1 Max, 8 cores). Each run deletes the row minimizing unique 3-way tuple count (with small deterministic perturbation across attempts) and repairs uncovered 3-tuples by evaluating single-cell changes restricted to rows matching 2 of the 3 symbols of a selected uncovered 3-tuple:
- `CA_481_3_13_6.txt` (seed 2, budget 400,000 steps; also reproduced on seeds 301 and 302) and `CA_324_3_35_5.txt` (multi-seed, budget 1,500,000 steps): exhaustive scan when `n_uncov <= 4` (otherwise 4 sampled uncovered triples), tabu tenure `5 + rand(0..3)`, stochastic uphill acceptance `p = 0.85`, adaptive single-row lockout (`exc_cap` 10..24, lock duration 3).
- `CA_323_3_34_5.txt`: iterative row deletion (`325 -> 324 -> 323`) with Nurmela-style missing-tuple guided tabu repair (budget 250,000 steps per row, 8 seeds).
- `CA_1376_3_13_9.txt`: exhaustive scan when `n_uncov <= 4`, tabu tenure `5 + rand(0..3)`, stochastic uphill acceptance `p = 0.85`, and stagnation tabu lockout refresh (budget 2,000,000 steps).
- `CA_594_3_13_7.txt`: PAWS-style clause weighting with periodic weight halving every 50 steps, adaptive tabu tenure (`4 + (n_uncov > 50 ? 6 : 0) + rand(0..2)`), and 3-cell random kick after 30 stagnant steps (4/4 seeds succeeded).
- `CA_589_3_12_7.txt`: iterative minimum-unique-loss row deletion (`595 -> 589`) with missing-tuple guided tabu/simulated-annealing repair.

Because these are stochastic local searches, each plain-text array file is its own certificate. Every submitted array was exhaustively verified with:
1. Official `ca_verify.c` (`cc -O3 -pthread ca_verify.c -o ca_verify && ./ca_verify CA_N_t_k_v.txt t v`): `VERIFIED` in `0.00 s` each.
2. Official `tools/check_submission.py submissions/daszko-2026-12` (including independent `tools/ca_crosscheck.c`).
3. Independent standalone pure-`Init` Lean 4 (v4.37.1) kernel proofs (`by rfl`, zero `sorry`, zero `native_decide`, zero Mathlib, standard axioms `[propext, Classical.choice, Quot.sound]`).

License: All six submitted arrays are released under CC BY 4.0.
