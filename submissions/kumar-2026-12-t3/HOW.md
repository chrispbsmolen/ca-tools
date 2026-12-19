# Three strength-3 arrays from a cover starter and from additive maps

Author: Piyush Kumar

## CA(101; 3, 50, 3)

Construction: a cover starter of length 50 (the framework of Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012, used at strength 3). Columns are indexed by Z_50, the symbol group Z_2 swaps 0 and 1, and 2 is fixed.

Starter x = 21010002020101221022120121021111202000011001021022

Rows 0 to 49 are the 50 cyclic shifts of x (column c of row i is x[(c + i) mod 50]), rows 50 to 99 are the same with 0 and 1 swapped, and row 100 is all 2s. The starter was found by tabu search over its 50 entries.

## CA(184; 3, 64, 4) and CA(304; 3, 256, 4)

Construction: Giovanni Arangio's additive-map construction (submission arangio-additive-maps-2026-12), with the maps restricted to orbits of a multiplicative subgroup of the field, the same structure as Chateauneuf, Colbourn and Kreher 1999, Example 2.3.

Columns are the points x of F_2^m, column j being the point whose bits are the binary digits of j, least significant first. A map is a pair of masks (a, b) and gives four rows, ((a.x + c0) mod 2) + 2((b.x + c1) mod 2) for c0, c1 in {0, 1}, with c0 slowest. The maps are the zero map followed by five orbits L, L o beta, ..., L o beta^(d-1). GF(2^m) is built with x^6+x+1 for m = 6 and x^8+x^4+x^3+x^2+1 for m = 8, with beta = alpha^7 (order 9) for m = 6 and beta = alpha^17 (order 15) for m = 8. The orbit representatives (a, b) were found by tabu search:

- m = 6, 46 maps: (2, 40), (20, 5), (9, 22), (19, 4), (52, 36)
- m = 8, 76 maps: (70, 143), (11, 15), (100, 170), (18, 66), (95, 47)

Built from: no array file. The construction follows Arangio's additive maps, credited in builds_on and notes.

Program: the recipe above rebuilds all three arrays row for row. Every column triple was checked by two independent checkers.

AI tools used: yes
