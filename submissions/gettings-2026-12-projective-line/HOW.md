# CA(3970; 3, 146, 11)

Submitted by email on 2026-12-29 (UTC) by John Dashiel Gettings (independent researcher).

Construction: projective blocks of Raaphorst, Moura and Stevens 2014 with Mickael Bergeron's shifted copies of columns. The copied columns are a projective line and one point off it. Rows for planes and grids cover what the copied columns miss.

He proves CAN(3, q^2+2q+3, q) <= 3q^3-2q-1 for every odd prime power q >= 9. This array is the case q = 11. It follows his CA(2168; 3, 102, 9), where a search chose the symbol permutations. From q = 11 on, a fixed rule replaces that search.

| part | rows |
|---|---|
| two projective blocks | 1330 + 1331 |
| nine planes | 1089 |
| two grids | 220 |

Proof: https://github.com/dashgetlow/V3R1T4S/blob/b33a1f055fb0771a3dd0dfb57028c0ff5286d461/known-knowns/covering-array-living-table-upper-bounds/2026-12-29-dashgetlow-af6bab60/THEOREM.md

Built from: nothing. The array was built from scratch.

Program: how-we-built-it/build.py in his package writes the array. The package also holds checkers. https://github.com/dashgetlow/V3R1T4S/tree/b33a1f055fb0771a3dd0dfb57028c0ff5286d461/known-knowns/covering-array-living-table-upper-bounds/2026-12-29-dashgetlow-af6bab60

AI tools used: yes
