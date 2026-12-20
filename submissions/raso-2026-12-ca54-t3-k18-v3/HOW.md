# CA(54; 3, 18, 3)

Construction: 18 starter rows of length 18 over Z_3, developed under the additive group of Z_3 acting on the symbols: each starter row r gives the three rows r, r+1, r+2 (every entry plus 0, 1, 2 mod 3), 54 rows in all. With this symmetry, three columns are covered exactly when the 18 starter rows show all 9 difference patterns (x2 - x1, x3 - x1) on them, so the search works on 9 conditions per triple of columns instead of 27. The starter rows were found by tabu search in the style of Nurmela (pick an uncovered condition, change the entry that covers it at least cost) combined with a weighted local search (conditions that stay uncovered get heavier weights). It is the same search program as for the CA(54; 3, 17, 3) first sent in this submission, run with 18 columns; it found this array in about 2 minutes. Runs at 57 rows for 19 and 20 columns, and at 60 and 63 rows for 21 and 22 columns, found nothing in about 30 minutes each; nothing else is claimed.

Known methods used: developing starter rows by a group acting on the symbols, as in Chateauneuf, Colbourn and Kreher (Covering arrays of strength three, J. Combin. Des., 1999) and the cover starters of Colbourn, Torres-Jimenez and coauthors; tabu search for covering arrays as in Nurmela (Discrete Appl. Math., 2004). The search program is not a new method.

The 17-column array first sent in this submission: the CA(54; 3, 17, 3) (SHA-256 4fdad34bedec2cc7452a7cbadd1ac45dba8bdbb23191c85832fb939a0e2940e9) is, up to the order of the columns and a cyclic shift of the symbols in some columns, this array with one column removed. We checked this by an explicit mapping of rows, columns and symbols, for each of the columns 0 to 13 removed. The two arrays were found by separate runs of the search. Since this array covers 17 columns as well, the 17-column array is withdrawn from this submission.

Same family, found afterwards: the submission arangio-2026-12-t3-v3-v4, entered 2026-12-19, starts from the same family (19 starter rows developed under Z_3, a CA(57; 3, 17, 3)) on its way to its CA(55; 3, 18, 3). We learned of it only after our 17-column array was found. Neither of our arrays was built from it. For the 17-column array we checked that no row of it is a row of that CA(55; 3, 18, 3) with one column removed, that none of its 990 subarrays of 54 rows and 17 columns has the same distribution of Hamming distances between rows as ours, and that no 18 of its 19 starter rows give a covering array. For the 18-column array we checked that it has no row in common with that CA(55; 3, 18, 3), and that removing any one row of that CA(55; 3, 18, 3) never leaves a covering array, so our array is not obtained from it by deleting a row.

Built from: N/A. Built from scratch; no table array and no other array was used as a start.

Program: the program below writes CA_54_3_18_3.txt exactly, from the 18 starter rows. The search (PSMTR engine version 1.18, two processes, tabu search with seed 1 and weighted local search with seed 2, time limit about 2100 s) had time limits and random choices, so running it again gives a different array; the starter rows are therefore given here.

```python
# Writes CA_54_3_18_3.txt exactly: each of the 18 starter rows r is
# followed by r+1 and r+2 (every entry plus 1, then plus 2, mod 3).
H = """
201010220122121000
220110011021102120
010022221020100202
102111222111100112
012202012112102000
100001020100002220
222022222201012100
000101210221212002
110110212202001201
002112022020011021
122121100022000000
222112010100220202
011120210110010120
020211202200120020
020011001112011102
021102120202101122
120122221112222021
021212200121002211
""".split()
rows = [[(int(x) + b) % 3 for x in h] for h in H for b in range(3)]
open("CA_54_3_18_3.txt", "w").write("".join(" ".join(map(str, r)) + "\n" for r in rows))
```

AI tools used: yes

Found with an AI-written search program (Claude, Anthropic) run inside the PSMTR engine (version 1.18), whose owner is the submitter. The engine's own checker accepted the array. For 18 columns the coverage condition was given to that checker in an equivalent form, smaller for it to expand: for every 3 columns, the codes 9a + 3b + e of the 54 rows take each of the 27 values 0 to 26 at least once. The search program was only taught to recognize this form; its search is unchanged. The array was also checked by two independent verifiers written separately (one in Python, one in C): all 816 triples of columns show all 27 triples of symbols. Removing any one row breaks the coverage. The array has no constant row and no repeated row; at most 3 rows can be made constant by permuting symbols within columns (the three rows of any one orbit, since rows of different orbits agree in exactly 6 of the 18 columns). The submitter takes responsibility for the submission.

## SHA-256

```text
37dea98ecf44c00a738f0394acddb59e64d209f6cee50d072edb4b2c259fb2ff  CA_54_3_18_3.txt
```
