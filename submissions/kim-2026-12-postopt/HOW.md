# How these arrays were built

Construction: each array starts from one array of this table (named in its row of claims.csv). Columns are deleted from it (36 arrays), or symbols are fused (4 arrays), or both as a derived array (2 arrays). Then rows are removed by post-optimization in the sense of Nayeri, Colbourn and Konjevod: entries whose interactions are covered elsewhere are marked as don't-care, a row that is entirely don't-care is deleted, and the remaining don't-care positions are refilled to free further rows. Where a deletion left a few interactions uncovered, a short tabu search on single entries repaired them (Nurmela-style).

Built from: the files in table/arrays/ named in the source_detail and construction fields of each claim, at commit fbb2a5d of chrispbsmolen/ca-tools (2026-12-22). No withdrawn array is used.

Program: programs/opt.js (post-optimization and repair) and programs/run.js (job runner), Node.js 22, no dependencies. Command: `node programs/run.js <jobs.json> <seconds> <workers> <total> <tag>`, where a job names the starting array, the columns kept or symbols fused, and the target. The searches used random seeds that were not logged, so a rerun gives arrays of similar size but not the same arrays; the stored arrays are the reproducible object and each one passes ca_verify.

AI tools used: yes

The search programs were written and run by Claude, an AI agent, on 2026-12-23, and the arrays were checked with this repository's ca_verify.py and with a second, separately written checker before submission.
