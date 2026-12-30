# 18 covering arrays, part B of two submissions: columns added to our own large arrays (strength 2, v = 24 and 25)

Submitter: Josh Means (independent researcher). Fifth batch, part B of two (submission id means-2026-12-batch5b; the other part is means-2026-12-batch5a), December 30, 2026. The batch comes in two parts to stay under the 200 MiB limit for one submission. The table (table/ca_table.csv and table/derived.csv) was read again on December 30, 2026, at 12:08 PM (US Mountain time).

Construction: columns added one at a time by tabu search to large arrays (18 arrays of strength 2). Details under Methods and credit.

Built from: CA(1323; 2, 3126, 24) and CA(1325; 2, 3126, 25) of Josh Means's first submission (pull request 420, means-2026-12-additive-maps). Both are in the table.

Program: none is included. The steps are under Methods and credit, and the array files are the record.

## The arrays

| file | array | best in this submission at k | table's best at the array's own k |
|---|---|---|---|
| CA_1323_2_3128_24.txt | CA(1323; 2, 3128, 24) | k = 3127 and 3128 | k = 3128: 1514 (pr-468, VERIFIED, row k=3250); 1514 at k = 3127 (pr-468) |
| CA_1329_2_3129_24.txt | CA(1329; 2, 3129, 24) | k = 3129 | k = 3129: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1333_2_3130_24.txt | CA(1333; 2, 3130, 24) | k = 3130 | k = 3130: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1343_2_3131_24.txt | CA(1343; 2, 3131, 24) | k = 3131 | k = 3131: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1370_2_3132_24.txt | CA(1370; 2, 3132, 24) | k = 3132 | k = 3132: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1383_2_3133_24.txt | CA(1383; 2, 3133, 24) | k = 3133 | k = 3133: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1391_2_3134_24.txt | CA(1391; 2, 3134, 24) | k = 3134 | k = 3134: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1395_2_3135_24.txt | CA(1395; 2, 3135, 24) | k = 3135 | k = 3135: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1420_2_3136_24.txt | CA(1420; 2, 3136, 24) | k = 3136 | k = 3136: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1446_2_3137_24.txt | CA(1446; 2, 3137, 24) | k = 3137 | k = 3137: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1451_2_3138_24.txt | CA(1451; 2, 3138, 24) | k = 3138 | k = 3138: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1476_2_3139_24.txt | CA(1476; 2, 3139, 24) | k = 3139 | k = 3139: 1514 (pr-468, VERIFIED, row k=3250) |
| CA_1333_2_3127_25.txt | CA(1333; 2, 3127, 25) | k = 3127 | k = 3127: 1525 (means-2026-12-batch2, VERIFIED, row k=13200) |
| CA_1342_2_3128_25.txt | CA(1342; 2, 3128, 25) | k = 3128 | k = 3128: 1525 (means-2026-12-batch2, VERIFIED, row k=13200) |
| CA_1352_2_3129_25.txt | CA(1352; 2, 3129, 25) | k = 3129 | k = 3129: 1525 (means-2026-12-batch2, VERIFIED, row k=13200) |
| CA_1375_2_3130_25.txt | CA(1375; 2, 3130, 25) | k = 3130 | k = 3130: 1525 (means-2026-12-batch2, VERIFIED, row k=13200) |
| CA_1385_2_3131_25.txt | CA(1385; 2, 3131, 25) | k = 3131 | k = 3131: 1525 (means-2026-12-batch2, VERIFIED, row k=13200) |
| CA_1412_2_3132_25.txt | CA(1412; 2, 3132, 25) | k = 3132 | k = 3132: 1525 (means-2026-12-batch2, VERIFIED, row k=13200) |

Each array is smaller than the table at every k in its "best" range. Where two arrays here cover the same k, the smaller one is named. derived.csv gives no smaller size for any of these k.

## Methods and credit

1. **Columns added to our own large arrays (18 arrays of strength 2, v = 24 and 25).** Our own program addcol2 takes an array of our first submission (pull request 420, in the table; rows listed below) and adds columns to it one at a time at the same number of rows, by focused tabu search on the new column: a pair of symbols that the new column leaves uncovered is picked, and a row of the new column is changed to cover it. When a column ends a few pairs short, one more row is added that covers just those pairs, and the search goes on; added rows are not changed again once a later column depends on them. The 'columns' and 'rows' below are those added to the starting array. Column extension with focused tabu search is credited in builds_on through tabu-n2004 (Nurmela 2004) and caex-tjaa2021 (Torres-Jimenez, Acevedo-Juarez and Avila-George 2021), next to the ids of the starting array's row. No array of another submitter was used; the starting arrays are our own.

   | file | starting array (our first submission) | columns added | rows added |
   |---|---|---|---|
   | CA_1323_2_3128_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 2 | 0 |
   | CA_1329_2_3129_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 3 | 6 |
   | CA_1333_2_3130_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 4 | 10 |
   | CA_1343_2_3131_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 5 | 20 |
   | CA_1370_2_3132_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 6 | 47 |
   | CA_1383_2_3133_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 7 | 60 |
   | CA_1391_2_3134_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 8 | 68 |
   | CA_1395_2_3135_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 9 | 72 |
   | CA_1420_2_3136_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 10 | 97 |
   | CA_1446_2_3137_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 11 | 123 |
   | CA_1451_2_3138_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 12 | 128 |
   | CA_1476_2_3139_24.txt | CA(1323; 2, 3126, 24) (table row k=3126, submission means-2026-12-additive-maps) | 13 | 153 |
   | CA_1333_2_3127_25.txt | CA(1325; 2, 3126, 25) (table row k=3126, submission means-2026-12-additive-maps) | 1 | 8 |
   | CA_1342_2_3128_25.txt | CA(1325; 2, 3126, 25) (table row k=3126, submission means-2026-12-additive-maps) | 2 | 17 |
   | CA_1352_2_3129_25.txt | CA(1325; 2, 3126, 25) (table row k=3126, submission means-2026-12-additive-maps) | 3 | 27 |
   | CA_1375_2_3130_25.txt | CA(1325; 2, 3126, 25) (table row k=3126, submission means-2026-12-additive-maps) | 4 | 50 |
   | CA_1385_2_3131_25.txt | CA(1325; 2, 3126, 25) (table row k=3126, submission means-2026-12-additive-maps) | 5 | 60 |
   | CA_1412_2_3132_25.txt | CA(1325; 2, 3126, 25) (table row k=3126, submission means-2026-12-additive-maps) | 6 | 87 |

   The starting arrays: CA(1325; 2, 3126, 25) (additive maps over GF(25)); and CA(1323; 2, 3126, 24), made from CA(1325; 2, 3126, 25) by symbol fusion (Lemma 3.1 of Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010) and one more column. Their construction texts are in the table (and are quoted in the construction cell of each row here).

The credit cell names Giovanni Arangio, Piyush Kumar and Yang Yu for their parts (the additive-map construction of the starting array, the maps as orbits of a group, the one-column extension) with Josh Means on the 18 rows of strength 2, as the table's credit cell does for the starting arrays.

Published methods (group development and cover starters, tabu search, column extension, symbol fusion) are credited in builds_on, as in our earlier submissions.

Other work on the same arrays: pull requests 426, 437 and 441 (Abylay Dospayev) add columns to the core of our CA(388; 3, 518, 4), and pull request 426 builds on the starter list of our CA(240; 3, 129, 4); pull request 436 (Muhamat Mohamed) adds columns and rows to our CA(240; 3, 132, 4); pull request 435 (Muhamat Mohamed) adds columns one at a time at a fixed number of rows to our CA(207; 2, 730, 9) and other arrays of ours. We saw the column-adding step in his pr-435 rows (table text only); none of his arrays or programs were used for the arrays here. The method is credited as tabu-n2004 and caex-tjaa2021, which are in builds_on.

## Our earlier submissions

- **Second submission (pull request 443 and table snapshot means-2026-12-batch2)**: beaten here are CA(1525; 2, 13200, 25) by the 1333 (k = 3127) and the 1342 (k = 3128) and the 1352 (k = 3129) and the 1375 (k = 3130) and the 1385 (k = 3131) and the 1412 (k = 3132).

The starting arrays are the two arrays of our first submission named above. Nothing else of ours is a starting array.

## Checks

Every array was checked on every set of t columns by checking programs written by Claude, separate from the search. For the 18 arrays of strength 2: chk5, check2 and cacheck, each over all pairs of columns (the slower Python counter was left out on these very wide arrays). For every array, a broken copy (one symbol changed in one row of the last column) was rejected by every checker used on it.

## AI tools used: yes

The search programs, the checking programs and this text were written by Claude (Anthropic), working for Josh Means. GPT (OpenAI) and Gemini (Google) also helped: they reviewed the work and checked files with programs of their own. Josh Means takes responsibility for the submission.

## SHA-256 of the array files

- fd937407c7aadf7b66eec181634fd5378193b9c96d71261ac2d8eb63b3fc28b9  CA_1323_2_3128_24.txt (10599039 bytes)
- 1817b6654f90d4c82e5d7f1765ea266c83dd0f16f5c94833d870ce829a6ede69  CA_1329_2_3129_24.txt (10650637 bytes)
- 6965c70a159d0bd1131fc1685ee0eab8579671b8a610315d3424a0275132e00e  CA_1333_2_3130_24.txt (10686171 bytes)
- effa9d84636b48856c84596ebebc731589c20c4d24b52e12c7bd9d84399dd3f7  CA_1343_2_3131_24.txt (10769830 bytes)
- 28403f6fa926c1452cb8f29c4f5ba6c8549b8b4e54ee8015795f2b35ebb701fa  CA_1370_2_3132_24.txt (10989903 bytes)
- a9f65184b02191f2f56d8a35c58ddbc91c4d246891480ce0442df88f877709ac  CA_1383_2_3133_24.txt (11097750 bytes)
- fff7cd595ec0a61a1fd29602f2a61f95d77b5e18702f20af8c08616aa5f83dc2  CA_1391_2_3134_24.txt (11165504 bytes)
- 296acfdc762df7070096bdcda2c168e457d7776058f94e18632909a9bb2c3871  CA_1395_2_3135_24.txt (11201244 bytes)
- af5fd9ceb619e03cffd2c2c44f0fa0642854bf5745360a12e4216de1db121a66  CA_1420_2_3136_24.txt (11405678 bytes)
- 5891ff2f859e45ecee7af9f467795d5c83244961e00ac484fc79112db9a4ca0f  CA_1446_2_3137_24.txt (11618296 bytes)
- 9e0607a2447d2a80bc6fc366ba2f7a96f17d468d2461f29df2f34e39fd1a4fb5  CA_1451_2_3138_24.txt (11662289 bytes)
- 85512356b5c23ce14b558ce927aad66c6940275281b11f1bc807e07159d69a32  CA_1476_2_3139_24.txt (11867208 bytes)
- 363d96a690a7b59bf9eb6bbfd97044591d0874ddccb77fb80dffa051af548ff4  CA_1333_2_3127_25.txt (10838742 bytes)
- 490756375b4e2cc0ff341d74626071724eee5372804a861a8c1734b3e1c151bb  CA_1342_2_3128_25.txt (10915379 bytes)
- b064cd02487d49c296cbf79a5f99fefcae3d54a3bdd68dfe44eb523580f4e2f0  CA_1352_2_3129_25.txt (11000165 bytes)
- c80e172c931afbd36982b2805be810d095c99f5d7ed8480486696689ca3399df  CA_1375_2_3130_25.txt (11190848 bytes)
- 792b66da770081ca4fee9374aeab433e8cda00a5524a2dcec480f1bd601e416b  CA_1385_2_3131_25.txt (11275892 bytes)
- 74dd7e44fad0fd3c872cd37e9f20a8309189475eb1ec5cc34550e010402da70a  CA_1412_2_3132_25.txt (11499268 bytes)
