# 39 covering arrays, part A of two submissions: label columns on additive-map cores (strength 3, v = 4) and columns added to our own large arrays (strength 2, v = 9, 21, 22 and 23)

Submitter: Josh Means (independent researcher). Fifth batch, part A of two (submission id means-2026-12-batch5a; the other part is means-2026-12-batch5b), December 30, 2026. The batch comes in two parts to stay under the 200 MiB limit for one submission. The table (table/ca_table.csv and table/derived.csv) was read again on December 30, 2026, at 12:08 PM (US Mountain time).

Construction: label columns added to additive-map cores (21 arrays of strength 3), and columns added one at a time by tabu search to large arrays (18 arrays of strength 2). Details under Methods and credit.

Built from: the cores of CA(180; 3, 66, 4), CA(240; 3, 132, 4), CA(292; 3, 262, 4) and CA(388; 3, 518, 4), and CA(243; 2, 2188, 9), CA(1317; 2, 3126, 21), CA(1319; 2, 3126, 22) and CA(1321; 2, 3126, 23), all from Josh Means's first submission (pull request 420, means-2026-12-additive-maps). All are in the table.

Program: none is included. The steps are under Methods and credit, and the array files are the record.

## The arrays

| file | array | best in this submission at k | table's best at the array's own k |
|---|---|---|---|
| CA_188_3_67_4.txt | CA(188; 3, 67, 4) | k = 67 | k = 67: 190 (pr-420, VERIFIED, row k=67) |
| CA_196_3_68_4.txt | CA(196; 3, 68, 4) | k = 68 | k = 68: 200 (pr-450, VERIFIED, row k=68) |
| CA_208_3_69_4.txt | CA(208; 3, 69, 4) | k = 69 | k = 69: 212 (pr-420, VERIFIED, row k=69) |
| CA_216_3_71_4.txt | CA(216; 3, 71, 4) | k = 71 | k = 71: 220 (pr-450, VERIFIED, row k=72) |
| CA_224_3_73_4.txt | CA(224; 3, 73, 4) | k = 73 | k = 73: 232 (doi:10.1002/jcd.21963, CITED, row k=84) |
| CA_228_3_74_4.txt | CA(228; 3, 74, 4) | k = 74 | k = 74: 232 (doi:10.1002/jcd.21963, CITED, row k=84) |
| CA_244_3_136_4.txt | CA(244; 3, 136, 4) | k = 134 to 136 | k = 136: 256 (pr-450, VERIFIED, row k=136); 250 at k = 135 (pr-443); 245 at k = 134 (pr-443) |
| CA_248_3_137_4.txt | CA(248; 3, 137, 4) | k = 137 | k = 137: 265 (pr-450, VERIFIED, row k=137) |
| CA_252_3_139_4.txt | CA(252; 3, 139, 4) | k = 138 and 139 | k = 139: 278 (pr-450, VERIFIED, row k=139); 271 at k = 138 (pr-450) |
| CA_260_3_140_4.txt | CA(260; 3, 140, 4) | k = 140 | k = 140: 280 (pr-450, VERIFIED, row k=145) |
| CA_264_3_142_4.txt | CA(264; 3, 142, 4) | k = 141 and 142 | k = 142: 280 (pr-450, VERIFIED, row k=145); 280 at k = 141 (pr-450) |
| CA_268_3_143_4.txt | CA(268; 3, 143, 4) | k = 143 | k = 143: 280 (pr-450, VERIFIED, row k=145) |
| CA_272_3_144_4.txt | CA(272; 3, 144, 4) | k = 144 | k = 144: 280 (pr-450, VERIFIED, row k=145) |
| CA_284_3_146_4.txt | CA(284; 3, 146, 4) | k = 146 | k = 146: 288 (pr-491, VERIFIED, row k=147) |
| CA_340_3_290_4.txt | CA(340; 3, 290, 4) | k = 289 and 290 | k = 290: 356 (pr-450, VERIFIED, row k=292); 356 at k = 289 (pr-450) |
| CA_344_3_291_4.txt | CA(344; 3, 291, 4) | k = 291 | k = 291: 356 (pr-450, VERIFIED, row k=292) |
| CA_348_3_292_4.txt | CA(348; 3, 292, 4) | k = 292 | k = 292: 356 (pr-450, VERIFIED, row k=292) |
| CA_352_3_294_4.txt | CA(352; 3, 294, 4) | k = 293 and 294 | k = 294: 356 (pr-491, VERIFIED, row k=294); 356 at k = 293 (pr-491) |
| CA_392_3_559_4.txt | CA(392; 3, 559, 4) | k = 555 to 559 | k = 559: 404 (pr-491, VERIFIED, row k=564); 396 at k = 555 to 558 (pr-491) |
| CA_400_3_562_4.txt | CA(400; 3, 562, 4) | k = 560 to 562 | k = 562: 404 (pr-491, VERIFIED, row k=564); 404 at k = 560 and 561 (pr-491) |
| CA_432_3_581_4.txt | CA(432; 3, 581, 4) | k = 579 to 581 | k = 581: 436 (pr-491, VERIFIED, row k=582); 436 at k = 579 and 580 (pr-491) |
| CA_243_2_2250_9.txt | CA(243; 2, 2250, 9) | k = 2189 to 2250 | k = 2250: 252 (smolen-2026-12-t2-products-2, VERIFIED, row k=2448); 252 at k = 2189 to 2249 (smolen-2026-12-t2-products-2) |
| CA_1317_2_3149_21.txt | CA(1317; 2, 3149, 21) | k = 3127 to 3149 | k = 3149: 1363 (colbourn-2024-11-ug, CITED, row k=3456); 1363 at k = 3127 to 3148 (colbourn-2024-11-ug) |
| CA_1323_2_3151_21.txt | CA(1323; 2, 3151, 21) | k = 3150 and 3151 | k = 3151: 1363 (colbourn-2024-11-ug, CITED, row k=3456); 1363 at k = 3150 (colbourn-2024-11-ug) |
| CA_1329_2_3152_21.txt | CA(1329; 2, 3152, 21) | k = 3152 | k = 3152: 1363 (colbourn-2024-11-ug, CITED, row k=3456) |
| CA_1337_2_3153_21.txt | CA(1337; 2, 3153, 21) | k = 3153 | k = 3153: 1363 (colbourn-2024-11-ug, CITED, row k=3456) |
| CA_1346_2_3154_21.txt | CA(1346; 2, 3154, 21) | k = 3154 | k = 3154: 1363 (colbourn-2024-11-ug, CITED, row k=3456) |
| CA_1319_2_3141_22.txt | CA(1319; 2, 3141, 22) | k = 3127 to 3141 | k = 3141: 1394 (pr-453, VERIFIED, row k=3150); 1394 at k = 3127 to 3140 (pr-453) |
| CA_1327_2_3142_22.txt | CA(1327; 2, 3142, 22) | k = 3142 | k = 3142: 1394 (pr-453, VERIFIED, row k=3150) |
| CA_1343_2_3143_22.txt | CA(1343; 2, 3143, 22) | k = 3143 | k = 3143: 1394 (pr-453, VERIFIED, row k=3150) |
| CA_1362_2_3144_22.txt | CA(1362; 2, 3144, 22) | k = 3144 | k = 3144: 1394 (pr-453, VERIFIED, row k=3150) |
| CA_1372_2_3145_22.txt | CA(1372; 2, 3145, 22) | k = 3145 | k = 3145: 1394 (pr-453, VERIFIED, row k=3150) |
| CA_1321_2_3133_23.txt | CA(1321; 2, 3133, 23) | k = 3127 to 3133 | k = 3133: 1512 (derived.csv, DERIVED, row k=3250); 1512 at k = 3127 to 3132 (derived.csv) |
| CA_1324_2_3134_23.txt | CA(1324; 2, 3134, 23) | k = 3134 | k = 3134: 1512 (derived.csv, DERIVED, row k=3250) |
| CA_1352_2_3135_23.txt | CA(1352; 2, 3135, 23) | k = 3135 | k = 3135: 1512 (derived.csv, DERIVED, row k=3250) |
| CA_1366_2_3136_23.txt | CA(1366; 2, 3136, 23) | k = 3136 | k = 3136: 1512 (derived.csv, DERIVED, row k=3250) |
| CA_1372_2_3137_23.txt | CA(1372; 2, 3137, 23) | k = 3137 | k = 3137: 1512 (derived.csv, DERIVED, row k=3250) |
| CA_1389_2_3138_23.txt | CA(1389; 2, 3138, 23) | k = 3138 | k = 3138: 1512 (derived.csv, DERIVED, row k=3250) |
| CA_1402_2_3139_23.txt | CA(1402; 2, 3139, 23) | k = 3139 | k = 3139: 1512 (derived.csv, DERIVED, row k=3250) |

Each array is smaller than the table at every k in its "best" range. Where two arrays here cover the same k, the smaller one is named. derived.csv gives no smaller size for any of these k.

## Methods and credit

1. **Label columns on additive-map cores (21 arrays of strength 3, v = 4).** This is method 1 of our third and fourth submissions, run on cores and chains not used before. Each array starts from the core of an array of our first submission (pull request 420): the rows developed from F_2-linear maps under the additive group of GF(4), Giovanni Arangio's additive-map construction (submission arangio-additive-maps-2026-12), with the maps a union of orbits of a small group, the idea of Piyush Kumar's submission kumar-2026-12-t3. The cores are those of CA(180; 3, 66, 4) (45 maps on 64 points), CA(240; 3, 132, 4) (60 maps on 128 points), CA(292; 3, 262, 4) (73 maps on 256 points) and CA(388; 3, 518, 4) (97 maps on 512 points), without their extra columns. Every array adds more F_2-linear maps to the core (4 rows each): they are the first maps of a fixed list for each core, made by our own program one map at a time (3,000 random draws per map, skipping draws with two equal masks, keeping the highest score, a score that favours small difference classes; added individually, without imposing orbit symmetry; seed 7). Then label columns are added at the same number of rows: in each label column, the rows of each map are either all equal (tied) or free, and a tabu search (our program lab7) picks the ties and the values so that every three columns are covered. Columns that are constant on most maps' rows, added to an additive-map array at the same number of rows, are the idea of Piyush Kumar's submission kumar-2026-12-extensions; a column that is constant on each map's rows is the idea of Yang Yu's submission yu-2026-12-t2-onecol. No array of another submitter, and no map list of another submitter, was used.
   - Each search started from scratch or from a find of the same chain, as the table below says. The chain finds that are not in this submission are earlier steps of our own runs (one label column fewer, or fewer maps); they are not sent.

   | file | core | maps (core + added) | label columns | search start |
   |---|---|---|---|---|
   | CA_188_3_67_4.txt | CA(180; 3, 66, 4) (pr-420) | 45 + 2 = 47 on 64 points | 3 | scratch |
   | CA_196_3_68_4.txt | CA(180; 3, 66, 4) (pr-420) | 45 + 4 = 49 on 64 points | 4 | CA_196_3_67_4.txt (not sent) |
   | CA_208_3_69_4.txt | CA(180; 3, 66, 4) (pr-420) | 45 + 7 = 52 on 64 points | 5 | scratch |
   | CA_216_3_71_4.txt | CA(180; 3, 66, 4) (pr-420) | 45 + 9 = 54 on 64 points | 7 | CA_216_3_70_4.txt (not sent) |
   | CA_224_3_73_4.txt | CA(180; 3, 66, 4) (pr-420) | 45 + 11 = 56 on 64 points | 9 | CA_224_3_72_4.txt (not sent) |
   | CA_228_3_74_4.txt | CA(180; 3, 66, 4) (pr-420) | 45 + 12 = 57 on 64 points | 10 | CA_228_3_73_4.txt (not sent) |
   | CA_244_3_136_4.txt | CA(240; 3, 132, 4) (pr-420) | 60 + 1 = 61 on 128 points | 8 | CA_244_3_135_4.txt (not sent) |
   | CA_248_3_137_4.txt | CA(240; 3, 132, 4) (pr-420) | 60 + 2 = 62 on 128 points | 9 | CA_248_3_136_4.txt (not sent) |
   | CA_252_3_139_4.txt | CA(240; 3, 132, 4) (pr-420) | 60 + 3 = 63 on 128 points | 11 | CA_252_3_138_4.txt (not sent) |
   | CA_260_3_140_4.txt | CA(240; 3, 132, 4) (pr-420) | 60 + 5 = 65 on 128 points | 12 | CA_260_3_139_4.txt (not sent) |
   | CA_264_3_142_4.txt | CA(240; 3, 132, 4) (pr-420) | 60 + 6 = 66 on 128 points | 14 | CA_264_3_141_4.txt (not sent) |
   | CA_268_3_143_4.txt | CA(240; 3, 132, 4) (pr-420) | 60 + 7 = 67 on 128 points | 15 | CA_268_3_142_4.txt (not sent) |
   | CA_272_3_144_4.txt | CA(240; 3, 132, 4) (pr-420) | 60 + 8 = 68 on 128 points | 16 | CA_272_3_143_4.txt (not sent) |
   | CA_284_3_146_4.txt | CA(240; 3, 132, 4) (pr-420) | 60 + 11 = 71 on 128 points | 18 | CA_284_3_145_4.txt (not sent) |
   | CA_340_3_290_4.txt | CA(292; 3, 262, 4) (pr-420) | 73 + 12 = 85 on 256 points | 34 | CA_340_3_289_4.txt (not sent) |
   | CA_344_3_291_4.txt | CA(292; 3, 262, 4) (pr-420) | 73 + 13 = 86 on 256 points | 35 | CA_344_3_290_4.txt (not sent) |
   | CA_348_3_292_4.txt | CA(292; 3, 262, 4) (pr-420) | 73 + 14 = 87 on 256 points | 36 | CA_348_3_291_4.txt (not sent) |
   | CA_352_3_294_4.txt | CA(292; 3, 262, 4) (pr-420) | 73 + 15 = 88 on 256 points | 38 | CA_352_3_293_4.txt (not sent) |
   | CA_392_3_559_4.txt | CA(388; 3, 518, 4) (pr-420) | 97 + 1 = 98 on 512 points | 47 | CA_392_3_558_4.txt (not sent) |
   | CA_400_3_562_4.txt | CA(388; 3, 518, 4) (pr-420) | 97 + 3 = 100 on 512 points | 50 | CA_400_3_561_4.txt (not sent) |
   | CA_432_3_581_4.txt | CA(388; 3, 518, 4) (pr-420) | 97 + 11 = 108 on 512 points | 69 | CA_432_3_580_4.txt (not sent) |

2. **Columns added to our own large arrays (18 arrays of strength 2, v = 9, 21, 22 and 23).** Our own program addcol2 takes an array of our first submission (pull request 420, in the table; rows listed below) and adds columns to it one at a time at the same number of rows, by focused tabu search on the new column: a pair of symbols that the new column leaves uncovered is picked, and a row of the new column is changed to cover it. When a column ends a few pairs short, one more row is added that covers just those pairs, and the search goes on; added rows are not changed again once a later column depends on them. The 'columns' and 'rows' below are those added to the starting array. Column extension with focused tabu search is credited in builds_on through tabu-n2004 (Nurmela 2004) and caex-tjaa2021 (Torres-Jimenez, Acevedo-Juarez and Avila-George 2021), next to the ids of the starting array's row. No array of another submitter was used; the starting arrays are our own.

   | file | starting array (our first submission) | columns added | rows added |
   |---|---|---|---|
   | CA_243_2_2250_9.txt | CA(243; 2, 2188, 9) (table row k=2188, submission means-2026-12-additive-maps) | 62 | 0 |
   | CA_1317_2_3149_21.txt | CA(1317; 2, 3126, 21) (table row k=3126, submission means-2026-12-additive-maps) | 23 | 0 |
   | CA_1323_2_3151_21.txt | CA(1317; 2, 3126, 21) (table row k=3126, submission means-2026-12-additive-maps) | 25 | 6 |
   | CA_1329_2_3152_21.txt | CA(1317; 2, 3126, 21) (table row k=3126, submission means-2026-12-additive-maps) | 26 | 12 |
   | CA_1337_2_3153_21.txt | CA(1317; 2, 3126, 21) (table row k=3126, submission means-2026-12-additive-maps) | 27 | 20 |
   | CA_1346_2_3154_21.txt | CA(1317; 2, 3126, 21) (table row k=3126, submission means-2026-12-additive-maps) | 28 | 29 |
   | CA_1319_2_3141_22.txt | CA(1319; 2, 3126, 22) (table row k=3126, submission means-2026-12-additive-maps) | 15 | 0 |
   | CA_1327_2_3142_22.txt | CA(1319; 2, 3126, 22) (table row k=3126, submission means-2026-12-additive-maps) | 16 | 8 |
   | CA_1343_2_3143_22.txt | CA(1319; 2, 3126, 22) (table row k=3126, submission means-2026-12-additive-maps) | 17 | 24 |
   | CA_1362_2_3144_22.txt | CA(1319; 2, 3126, 22) (table row k=3126, submission means-2026-12-additive-maps) | 18 | 43 |
   | CA_1372_2_3145_22.txt | CA(1319; 2, 3126, 22) (table row k=3126, submission means-2026-12-additive-maps) | 19 | 53 |
   | CA_1321_2_3133_23.txt | CA(1321; 2, 3126, 23) (table row k=3126, submission means-2026-12-additive-maps) | 7 | 0 |
   | CA_1324_2_3134_23.txt | CA(1321; 2, 3126, 23) (table row k=3126, submission means-2026-12-additive-maps) | 8 | 3 |
   | CA_1352_2_3135_23.txt | CA(1321; 2, 3126, 23) (table row k=3126, submission means-2026-12-additive-maps) | 9 | 31 |
   | CA_1366_2_3136_23.txt | CA(1321; 2, 3126, 23) (table row k=3126, submission means-2026-12-additive-maps) | 10 | 45 |
   | CA_1372_2_3137_23.txt | CA(1321; 2, 3126, 23) (table row k=3126, submission means-2026-12-additive-maps) | 11 | 51 |
   | CA_1389_2_3138_23.txt | CA(1321; 2, 3126, 23) (table row k=3126, submission means-2026-12-additive-maps) | 12 | 68 |
   | CA_1402_2_3139_23.txt | CA(1321; 2, 3126, 23) (table row k=3126, submission means-2026-12-additive-maps) | 13 | 81 |

   The starting arrays: CA(243; 2, 2188, 9) (development of additive maps over GF(9)); CA(1321; 2, 3126, 23), CA(1319; 2, 3126, 22) and CA(1317; 2, 3126, 21), made from CA(1325; 2, 3126, 25) (additive maps over GF(25)) by symbol fusion (Lemma 3.1 of Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010) and one more column. Their construction texts are in the table (and are quoted in the construction cell of each row here).

The credit cell names Giovanni Arangio, Piyush Kumar and Yang Yu with Josh Means on the 21 rows of strength 3, and the same three people for their parts (the additive-map construction of the starting array, the maps as orbits of a group, the one-column extension) with Josh Means on the 18 rows of strength 2, as the table's credit cell does for the starting arrays.

Published methods (group development and cover starters, tabu search, column extension, symbol fusion) are credited in builds_on, as in our earlier submissions.

Other work on the same arrays: pull requests 426, 437 and 441 (Abylay Dospayev) add columns to the core of our CA(388; 3, 518, 4), and pull request 426 builds on the starter list of our CA(240; 3, 129, 4); pull request 436 (Muhamat Mohamed) adds columns and rows to our CA(240; 3, 132, 4); pull request 435 (Muhamat Mohamed) adds columns one at a time at a fixed number of rows to our CA(207; 2, 730, 9) and other arrays of ours. We saw the column-adding step in his pr-435 rows (table text only); none of his arrays or programs were used for the arrays here. The method is credited as tabu-n2004 and caex-tjaa2021, which are in builds_on.

## Our earlier submissions

- **First submission (pull request 420)**: beaten here are CA(190; 3, 67, 4) by the 188 (k = 67); CA(212; 3, 69, 4) by the 208 (k = 69).
- **Second submission (pull request 443 and table snapshot means-2026-12-batch2)**: beaten here are CA(245; 3, 134, 4) by the 244 (k = 134); CA(250; 3, 135, 4) by the 244 (k = 135).
- **Third submission (pull request 450)**: beaten here are CA(200; 3, 68, 4) by the 196 (k = 68); CA(220; 3, 72, 4) by the 216 (k = 71); CA(256; 3, 136, 4) by the 244 (k = 136); CA(265; 3, 137, 4) by the 248 (k = 137); CA(271; 3, 138, 4) by the 252 (k = 138); CA(278; 3, 139, 4) by the 252 (k = 139); CA(280; 3, 145, 4) by the 260 (k = 140) and the 264 (k = 141 and 142) and the 268 (k = 143) and the 272 (k = 144); CA(356; 3, 292, 4) by the 340 (k = 289 and 290) and the 344 (k = 291) and the 348 (k = 292).
- **Fourth submission (pull request 491)**: beaten here are CA(288; 3, 147, 4) by the 284 (k = 146); CA(356; 3, 294, 4) by the 352 (k = 293 and 294); CA(396; 3, 558, 4) by the 392 (k = 555 to 558); CA(404; 3, 564, 4) by the 392 (k = 559) and the 400 (k = 560 to 562); CA(436; 3, 582, 4) by the 432 (k = 579 to 581).

The starting arrays of strength 3 are the four cores of pull request 420 named above; those of strength 2 are the six arrays of our first submission named above. Nothing else of ours is a starting array.

## Checks

Every array was checked on every set of t columns by checking programs written by Claude, separate from the search. For the 21 arrays of strength 3: three compiled exact counters (chk5, check2 and cacheck) and a plain Python counter (check_fast.py), each over all sets of three columns. For the 18 arrays of strength 2: chk5, check2 and cacheck, each over all pairs of columns (the slower Python counter was left out on these very wide arrays). For every array, a broken copy (one symbol changed in one row of the last column) was rejected by every checker used on it.

## AI tools used: yes

The search programs, the checking programs and this text were written by Claude (Anthropic), working for Josh Means. GPT (OpenAI) and Gemini (Google) also helped: they reviewed the work and checked files with programs of their own. Josh Means takes responsibility for the submission.

## SHA-256 of the array files

- 526c75be5d74e90211dd01d6ba186691e691b79b670770747626bdfd5b3b9303  CA_188_3_67_4.txt (25380 bytes)
- 37e011a8851d6b8c2d0ca6cd33074d974fcc4c275cf99b8974b805850f84173d  CA_196_3_68_4.txt (26852 bytes)
- ba48e1a4c885930c598089f2ae208aa9b55ae11666092cf085406134583e86bb  CA_208_3_69_4.txt (28912 bytes)
- 85764bf9f6fadf799137372dcd0be9e23fc82c1c9e514ccab56a23df189e5cac  CA_216_3_71_4.txt (30888 bytes)
- e30746372fa5dffc38139d1d0200b509d6897717634baa9bd41d71a53271ef50  CA_224_3_73_4.txt (32928 bytes)
- a178a7481d81535b139ee19cf5e7e90d11fac586e1597699c5c235407e14c552  CA_228_3_74_4.txt (33972 bytes)
- 48cab0b3a6682b747912c065893d6741aca8b6230744e359a1fc18a9526a9b89  CA_244_3_136_4.txt (66612 bytes)
- b8db5dd7d2c5d388646a59c9bc744adba90b22897cbefced15f213f3389de439  CA_248_3_137_4.txt (68200 bytes)
- ca7d9edd2e3bcc7846546bf8d31e5d5e16151b02dbd2862c1a26328021b4cb63  CA_252_3_139_4.txt (70308 bytes)
- 17646271c7429c712f7ddd8d9ffc8500a047d92401fb0181d99480228568f92d  CA_260_3_140_4.txt (73060 bytes)
- 8a1ccdc652d6db472ad8f18c85d2c5bd149c9bd0f7aa175872f28aa514be7d06  CA_264_3_142_4.txt (75240 bytes)
- 8542f2d4076a97895b92e07d97a9160d28eff681e0c89e1ba40ff8f0f82c2c60  CA_268_3_143_4.txt (76916 bytes)
- 1293527410f2c8d95ec3e4b2299a3d24456da08dee6317a253ca16058f906784  CA_272_3_144_4.txt (78608 bytes)
- ef9f3471b344440c10af643f5a14370bd032f465e4fe5dea59194edd3df04afd  CA_284_3_146_4.txt (83212 bytes)
- 49d5ca0d80143bcf341bcfec2c41a0830a3f0ad87875660e84656fc8f11c1dcb  CA_340_3_290_4.txt (197540 bytes)
- c5ddd9dcd4488401c3eef6de13bdad5a42f4b90444b90846702b9894210ac6ea  CA_344_3_291_4.txt (200552 bytes)
- 926ef9c019f852c9958fd9effac4ad50bc0c6ccfc13ac7ac1bd236b9ea9b602a  CA_348_3_292_4.txt (203580 bytes)
- 7c33ceef2be0763ad944d2d1e01f2c1eb1f529e09c279e351e6049d03bc9ef59  CA_352_3_294_4.txt (207328 bytes)
- 79b5501a53305b130fffa8081103b456e29cebf085a1f4f7ba705d99814df2b6  CA_392_3_559_4.txt (438648 bytes)
- ef70ca156b23c1d23fb10298f36e3f06c4a2f8f7dd61ec3661e35d221a54a72c  CA_400_3_562_4.txt (450000 bytes)
- e253d5c0e3bb817c412345bbb6edc45891252f051abe569c2d050ffe5c478f12  CA_432_3_581_4.txt (502416 bytes)
- 4a53f6b9b3be4580fde566b2987d8d8dc6c30090108b10dc339e091b736cb748  CA_243_2_2250_9.txt (1093743 bytes)
- 4de4d069fed531164d924add17c1915f149d545bfcf92eb13aa08fe7c685343d  CA_1317_2_3149_21.txt (10134089 bytes)
- 67d93fdf564f675dabfe94246ec48cc82ae3df7959c7cf996b961478fc841c48  CA_1323_2_3151_21.txt (10186903 bytes)
- b33429c4ba907eb25b6d8794780db647720b0c742f6f7f0a434071d995e78657  CA_1329_2_3152_21.txt (10236516 bytes)
- cde2aa6a68833304258fbb1786b90d70442646b48827d480739c9413af713383  CA_1337_2_3153_21.txt (10301511 bytes)
- bc1d5f7e99505818f1626dea6cbbd57661910b097a4cbdb58abe9db076fc168e  CA_1346_2_3154_21.txt (10374391 bytes)
- 6700d5c94bda80342c2b5d451ba244b54954c71cad544d43dfacbe2be314c100  CA_1319_2_3141_22.txt (10286102 bytes)
- 4ba40ffd2a37863f61dfdae04cba8f7c381b2733998903fb69f56eb15e4c103e  CA_1327_2_3142_22.txt (10351917 bytes)
- 01a51122a044e145fda6a3f3d52e20400212b9577c034b8afb89b2428e8dd875  CA_1343_2_3143_22.txt (10480141 bytes)
- bef369ae526acb65c825203796c838a165a3d6f7d11b3b6d8cc716d462f2f5db  CA_1362_2_3144_22.txt (10631981 bytes)
- a90ae3807be3666cb4fec281df9a64461f9afff29274beeda0c58cdfb49a8f4a  CA_1372_2_3145_22.txt (10713449 bytes)
- d3a5817225efcb148bb69346e12b45b97753e753a7b782327307bbeaa7da9f9a  CA_1321_2_3133_23.txt (10437781 bytes)
- ab127d50ebadb2788716f48b4a7450b919b0e496a7c2296891854dc3cde90898  CA_1324_2_3134_23.txt (10464978 bytes)
- 5692985ed329b4a0b04cd1a14709f7211cc5707ea3b4acb337e84a22071e2bb9  CA_1352_2_3135_23.txt (10689594 bytes)
- 940f8306046b0ee7c868ce5d21603f4080e180f2c04fe344a3a411bbbc66c008  CA_1366_2_3136_23.txt (10803829 bytes)
- aa02dda0322ac9214bca62c5a902394ea516046c9dca5acd8812203726fc2fd4  CA_1372_2_3137_23.txt (10854738 bytes)
- 67e3099e056607274c99426f46e16bb872de30b0bab1b8493a3931d860fac789  CA_1389_2_3138_23.txt (10992655 bytes)
- 050c89d346690568e1823b5bc3915aefa90aa9d26837ae1e1c00d7c58cff4f5b  CA_1402_2_3139_23.txt (11099007 bytes)
