Construction: affine covering perfect hash families with 4 rows (Sherwood, Martirosyan and Colbourn 2006), found in two stages.

1. Partly cyclic start. Columns are split into r orbits of length m (plus at most one fixed column). In every row the cyclic shift of all orbits acts as an affine map of order m over GF(v). Only one representative of each orbit of t-sets has to be checked. Simulated annealing over the orbit starting vectors, and over the choice of affine map in each row, removes the uncovered t-sets.
2. Extension. One column at a time is added without symmetry. For each row in turn, the new point is chosen to lie on the fewest hyperplanes spanned by the (t-1)-sets that every other row fails, until no set is uncovered.

| family | start | extended to |
|---|---|---|
| CPHF(4; 54, 11, 5) | k = 51, m = 10, r = 5, one fixed column | k = 54 |
| CPHF(4; 83, 17, 5) | k = 81, m = 16, r = 5, one fixed column | k = 83 |
| CPHF(4; 36, 11, 6) | k = 30, m = 10, r = 3 | k = 36 |
| CPHF(4; 40, 13, 6) | k = 36, m = 12, r = 3 | k = 40 |

Built from: nothing. No table array or other starting array was used.

AI tools used: yes
