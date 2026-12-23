# Not added to the table

Checked again on main at a57cc949; it did not pass. Delete this file to try again.

## Covering array submission check: `christie-stefanitsis-t2v8-k18`

**Result: FAIL.** 0 of 1 claims passed; nothing is applied to the table until every claim passes.

Checked 2026-12-22 with `ca_verify` (ca_verify a57cc949 2026-12-22 github-actions), 2 threads, budget 15.0 min per array, full check when its predicted time is at most 40 percent of that, otherwise a screen of 20 windows x 30 columns. An array that passes the full check is checked again by `ca_crosscheck`, a second exact check written apart from `ca_verify`. Total time 0.1 s.

| # | file | t | v | k | N | result | status | vs table | previous best | time |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | CA_93_2_18_8.txt | 2 | 8 | 18 | 93 | FAIL | failed | above_table | 92 | 0.0 s |

### Credit check

Flags for the maintainer's review of credit. They do not affect the result above; the maintainer reads the credit of every submission before merging.

No flags.

### Details

**1. CA_93_2_18_8.txt** (FAIL)

- sha256 (canonical form): `879a46aa34b34c1f95c7f700a79712682944877f6970a4d27895c31874fca273`
- construction: One column and 5 rows added to the starting array, then single cells and pairs of cells changed by a deterministic tabu search until every pair was covered, from table/arrays/CA_88_2_17_8.txt (Yang Yu, one column added to CA(88; 2, 16, 8) of Giovanni Arangio)
- builds on: group-ms2005;starter-lcdst2012;tabu-n2004
- **not an improvement: N = 93 is above the best known size 92 (previous best 92 (row k=18, VERIFIED S7 pr-352: HOW.md of this submission: from table/arrays/CA_88_2_17_8.txt, steps and settings listed there)). The table takes an array only when it ties or beats the best known size, and that includes the sizes the table's rules give in table/derived.csv (submissions/README.md)**
- table: above_table; previous best 92 (row k=18, VERIFIED S7 pr-352: HOW.md of this submission: from table/arrays/CA_88_2_17_8.txt, steps and settings listed there)
- similarity: no match (no known array with the same N, k and v)
- prior work to cite: the previous best is a VERIFIED row of this table (HOW.md of this submission: from table/arrays/CA_88_2_17_8.txt, steps and settings listed there, entered 2026-12-22); K. Meagher and B. Stevens, Group construction of covering arrays, J. Combin. Des. 13 (2005) 70-77, doi:10.1002/jcd.20035; J. R. Lobb, C. J. Colbourn, P. Danziger, B. Stevens and J. Torres-Jimenez, Cover starters for covering arrays of strength two, Discrete Math. 312 (2012) 943-956, doi:10.1016/j.disc.2011.10.026; K. J. Nurmela, Upper bounds for covering arrays by tabu search, Discrete Appl. Math. 138 (2004) 143-152, doi:10.1016/S0166-218X(03)00291-9; P. Nayeri, C. J. Colbourn and G. Konjevod, Randomized post-optimization of covering arrays, European J. Combin. 34 (2013) 91-103, doi:10.1016/j.ejc.2012.07.017; this table: C. Smolen, ca-tools, https://github.com/chrispbsmolen/ca-tools, with the commit used


Not applied: the submission did not pass.
