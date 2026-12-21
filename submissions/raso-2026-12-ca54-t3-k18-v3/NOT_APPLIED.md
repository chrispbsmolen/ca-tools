# Not added to the table

Checked again on main at 8a449758; it did not pass. Delete this file to try again.

## Covering array submission check: `raso-2026-12-ca54-t3-k18-v3`

**Result: PASS.** 1 of 1 claims passed.

Checked 2026-12-21 with `ca_verify` (ca_verify 8a449758 2026-12-21 github-actions), 2 threads, budget 15.0 min per array, full check when its predicted time is at most 40 percent of that, otherwise a screen of 20 windows x 30 columns. Total time 0.0 s.

| # | file | t | v | k | N | result | status | vs table | previous best | time |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | CA_54_3_18_3.txt | 3 | 3 | 18 | 54 | PASS | verified | exceeds_table | 55 | 0.0 s |

### Credit check

Flags for the maintainer's review of credit. They do not affect the result above; the maintainer reads the credit of every submission before merging.

- **first-time**: first submission credited to 'Timothée Raso': read the credit and sources of every claim

### Details

**1. CA_54_3_18_3.txt** (PASS)

- sha256 (canonical form): `37dea98ecf44c00a738f0394acddb59e64d209f6cee50d072edb4b2c259fb2ff`
- construction: Development of 18 starter rows under the additive group of Z_3 acting on the symbols (each starter row r gives r, r+1, r+2; 54 rows, 18 columns); the starter rows were found by tabu search and weighted local search on the 9 difference patterns of every 3 columns
- builds on: group-ms2005;starter-lcdst2012
- verified exhaustively at strength 3 in 0.0 s
- constant rows: 3 of 3 can be made constant by permuting symbols within columns (computed in 0.0 s)
- table: exceeds_table; previous best 55 (row k=18, VERIFIED S7 pr-314: HOW.md of this submission: program with the 19 starter rows, the replaced rows and the added column)
- similarity: no match (no known array with the same N, k and v)
- prior work to cite: the previous best is a VERIFIED row of this table (HOW.md of this submission: program with the 19 starter rows, the replaced rows and the added column, entered 2026-12-19); K. Meagher and B. Stevens, Group construction of covering arrays, J. Combin. Des. 13 (2005) 70-77, doi:10.1002/jcd.20035; J. R. Lobb, C. J. Colbourn, P. Danziger, B. Stevens and J. Torres-Jimenez, Cover starters for covering arrays of strength two, Discrete Math. 312 (2012) 943-956, doi:10.1016/j.disc.2011.10.026; M. B. Cohen, P. B. Gibbons, W. B. Mugridge and C. J. Colbourn, Constructing test suites for interaction testing, Proc. 25th Int. Conf. Software Engineering (ICSE 2003) 38-48, doi:10.1109/ICSE.2003.1201186; P. Nayeri, C. J. Colbourn and G. Konjevod, Randomized post-optimization of covering arrays, European J. Combin. 34 (2013) 91-103, doi:10.1016/j.ejc.2012.07.017; J. Torres-Jimenez, B. Acevedo-Juarez and H. Avila-George, Covering array EXtender, Appl. Math. Comput. 402 (2021) 126122, doi:10.1016/j.amc.2021.126122; this table: C. Smolen, ca-tools, https://github.com/chrispbsmolen/ca-tools, with the commit used
- note: builds_on: 'group acting on the symbols as in Chateauneuf-Colbourn-Kreher 1999 (Covering arrays of strength three)' is neither an id from table/references.csv nor 'new' with a link; 'tabu search for covering arrays of Nurmela 2004' is neither an id from table/references.csv nor 'new' with a link; the maintainer fills in the ids before the merge
- note: checked in its own job after the merge (submission-check.yml, run 50717825407); not checked again here
- recorded as `table/arrays/CA_54_3_18_3.txt`


**builds_on waits for the maintainer** (claims.csv line 2): it is written in words, not as ids from `table/references.csv`. The maintainer puts the ids in claims.csv; until then the rows are not added to the table.

Not applied: builds_on is not yet ids (above). Put the ids in claims.csv on main.
