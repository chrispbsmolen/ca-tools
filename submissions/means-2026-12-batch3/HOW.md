# 16 covering arrays: label columns on additive-map cores, tabu search, and row orbits

Submitter: Josh Means (independent researcher). Third submission, December 28, 2026. The table (table/ca_table.csv and table/derived.csv) was read again on December 28, 2026, at 10:08 PM (US Mountain time).

Construction: label columns added to additive-map cores (11 arrays), tabu search with row removal and column extension (4 arrays), and a union of row orbits under a group (CA(382; 4, 7, 4)). Details under Methods and credit.

Built from: the cores of CA(388; 3, 518, 4), CA(292; 3, 262, 4), CA(240; 3, 132, 4) and CA(180; 3, 66, 4) of Josh Means's first submission (pull request 420), and CA(257; 3, 136, 4) and CA(266; 3, 137, 4) of his second (pull request 443). All are in the table. CA(382; 4, 7, 4) starts from no array.

Program: none is included. The steps are under Methods and credit, and the array files are the record.

## The arrays

| file | array | best in this submission at k | table's best at the array's own k |
|---|---|---|---|
| CA_396_3_552_4.txt | CA(396; 3, 552, 4) | 545 to 552 | k = 552: 439 (colbourn-2024-11-ug, CITED, row k=560); 434 at k = 545 to 548 (pr-443) |
| CA_404_3_558_4.txt | CA(404; 3, 558, 4) | 553 to 558 | k = 558: 439 (colbourn-2024-11-ug, CITED, row k=560) |
| CA_420_3_570_4.txt | CA(420; 3, 570, 4) | 559 to 570 | k = 570: 442 (colbourn-2024-11-ug, CITED, row k=624) |
| CA_436_3_578_4.txt | CA(436; 3, 578, 4) | 571 to 578 | k = 578: 442 (colbourn-2024-11-ug, CITED, row k=624) |
| CA_388_3_544_4.txt | CA(388; 3, 544, 4) | 537 to 544 | k = 544: 397 (pr-441, VERIFIED, row k=544) |
| CA_256_3_136_4.txt | CA(256; 3, 136, 4) | 136 | k = 136: 257 (pr-443, VERIFIED, row k=136) |
| CA_265_3_137_4.txt | CA(265; 3, 137, 4) | 137 | k = 137: 266 (pr-443, VERIFIED, row k=137) |
| CA_271_3_138_4.txt | CA(271; 3, 138, 4) | 138 | k = 138: 272 (pr-443, VERIFIED, row k=138) |
| CA_278_3_139_4.txt | CA(278; 3, 139, 4) | 139 | k = 139: 281 (pr-443, VERIFIED, row k=139) |
| CA_280_3_145_4.txt | CA(280; 3, 145, 4) | 140 to 145 | k = 145: 292 (colbourn-2024-11-ug, CITED, row k=152) |
| CA_220_3_72_4.txt | CA(220; 3, 72, 4) | 71 and 72 | k = 72: 232 (doi:10.1002/jcd.21963, CITED, row k=84) |
| CA_212_3_70_4.txt | CA(212; 3, 70, 4) | 70 | k = 70: 221 (pr-420, VERIFIED, row k=70) |
| CA_340_3_288_4.txt | CA(340; 3, 288, 4) | 280 to 288 | k = 288: 364 (doi:10.1002/jcd.21963, CITED, row k=336); 344 at k = 280 to 286 (pr-403) and 359 at k = 287 (pr-423) |
| CA_356_3_292_4.txt | CA(356; 3, 292, 4) | 289 to 292 | k = 292: 364 (doi:10.1002/jcd.21963, CITED, row k=336) |
| CA_200_3_68_4.txt | CA(200; 3, 68, 4) | 68 | k = 68: 202 (pr-420, VERIFIED, row k=68) |
| CA_382_4_7_4.txt | CA(382; 4, 7, 4) | 7 | k = 7: 384 (colbourn-2024-11-ug, CITED, row k=7) |

Each array is smaller than the table at every k in its "best" range; where two arrays here cover the same k, the smaller one is named. derived.csv gives no smaller size for any of these k.

## Methods and credit

1. **Label columns on additive-map cores (11 arrays: the 396, 404, 420, 436, 388, 280, 220, 212, 340, 356 and 200).** Each starts from the core of an array of our first submission (pull request 420): the rows developed from F_2-linear maps under the additive group of GF(4), Giovanni Arangio's additive-map construction (submission arangio-additive-maps-2026-12), with the maps a union of orbits of a small group, the idea of Piyush Kumar's submission kumar-2026-12-t3. The cores are those of CA(388; 3, 518, 4) (97 maps on 512 points), CA(292; 3, 262, 4) (73 maps on 256 points), CA(240; 3, 132, 4) (60 maps on 128 points) and CA(180; 3, 66, 4) (45 maps on 64 points), without their extra columns. Some arrays add more F_2-linear maps to the core (4 rows each). Then label columns are added at the same number of rows: in each label column, the rows of each map are either all equal (tied) or free, and a tabu search picks the ties and the values so that every three columns are covered. Columns that are constant on most maps' rows, added to an additive-map array at the same number of rows, are the idea of Piyush Kumar's submission kumar-2026-12-extensions (pull request 403); a column constant on each map's rows at strength 2 is Yang Yu's (yu-2026-12-t2-onecol). Our own part is the tied-or-free search, the added maps and the arrays. Our label columns grew from Yang Yu's column through our first submission (its HOW.md, method 3), so the credit cell names Giovanni Arangio, Piyush Kumar and Yang Yu with Josh Means. The 396 also has 8 extra rows, free in every label column. The 420, 436, 280, 340 and 356 come from a chain that adds label columns to an earlier find of ours (the 436's chain started from our CA(420; 3, 568, 4), an earlier step of the 420 here, with 4 more maps; the 356's started from the 340 here, with 4 more maps; the 340's chain started from our CA(340; 3, 278, 4), which is not smaller than the table).
2. **Tabu search from our second submission (4 arrays: the 256, 265, 271 and 278).** Row removal or column extension with repair by focused tabu search (Nurmela 2004; Nayeri, Colbourn and Konjevod 2013), starting from CA(257; 3, 136, 4) and CA(266; 3, 137, 4) of our second submission (merged into the table, pull request 443), and then from each other. They take the credits of those rows.
3. **Row orbits from scratch (1 array: CA(382; 4, 7, 4)).** A union of row orbits under a group of order 42 acting on the 7 columns, the orbits chosen by a weighted set cover, made by our own program osc, as CA(246; 3, 6, 6) of our second submission. No starting array.

Published methods (group development and cover starters, tabu search, row removal) are credited in builds_on, as in our earlier submissions.

Other work on the same core: pull requests 426, 437 and 441 (Abylay Dospayev) also add columns to the core of our CA(388; 3, 518, 4). The arrays here use neither those arrays nor their method (label rows from CA_128_3_32_4.txt, individual affine rows, SAT repair).

## Our second submission

Five arrays of our second submission (merged into the table, pull request 443) are beaten here: CA(257; 3, 136, 4) by the 256, CA(266; 3, 137, 4) by the 265, CA(272; 3, 138, 4) by the 271, CA(281; 3, 139, 4) by the 278, and CA(434; 3, 548, 4) by the 396 (which covers k = 545 to 548 with 396 rows). The 257, 266 and 272 are starting arrays in that submission's HOW.md, and its program also reads the 266, so it may be simplest to keep them in the table; they are no longer the best at their k.

## Checks

Every array was checked on every set of t columns by checking programs written by Claude, separate from the search. For the 15 arrays of strength 3: two compiled exact counters (check2 and cacheck) and a separate numpy counter, each over all sets of three columns. For CA(382; 4, 7, 4): check2, check.py and two plain counts over all 35 sets of four columns. Eight of the arrays (the 256, 265, 271, 278, 382, 200, 220 and 212) were also counted by a plain-Python program and by check.py. For every array, broken copies (the last row removed, or one symbol pair erased) were rejected.

## AI tools used: yes

The search programs, the checking programs and this text were written by Claude (Anthropic), working for Josh Means. Before sending, all 16 files were also checked by a program written by GPT (OpenAI) and one written by Gemini (Google). Josh Means takes responsibility for the submission.

## SHA-256 of the array files

- a55b218ee644886aa6a3f394585676e172bdf168e3429b02de076dbd8bf01dc6  CA_396_3_552_4.txt (437184 bytes)
- ca3dcc5d75aa3c8a52b31f1fbdae13a1b4b537a10afbec6d1ec0985ed926fcc9  CA_404_3_558_4.txt (450864 bytes)
- 6f0326ffb410690a81d58dbbf09b1c3f8e9c4bbf7b0ee989920f43964ac7f08f  CA_420_3_570_4.txt (478800 bytes)
- 30ac954923465d8a2edf71c55be9716264ec4d18fc0b41fde54a6d8f2fdadb11  CA_436_3_578_4.txt (504016 bytes)
- e85732f55a2229b173f40ddea6a3f973a49fb65a6729f476654928b557ff1b51  CA_388_3_544_4.txt (422144 bytes)
- 2103d0ad001a07ceb8d46e9b2fee6ca6eec4a7d22df165da86304c4e63188558  CA_256_3_136_4.txt (69632 bytes)
- 44028de35212ca511f40a8569b82d0d89431f132c06b9b6d0d0770917f0f8597  CA_265_3_137_4.txt (72610 bytes)
- 2a0bbf49c7c1348d9caec9192d9468a067b9d7f66f9b17be499cdffa25e5128f  CA_271_3_138_4.txt (74796 bytes)
- 298f76b6bd921ccc1767dab94861e9c83e7123322ea32722bd3d1804b1206b04  CA_278_3_139_4.txt (77284 bytes)
- 9e425d8c17d39f8bc9f2201b60685d0e634638deaead42a1a65cf9051165779f  CA_280_3_145_4.txt (81200 bytes)
- 634fd40e384815e67f4be386a196ea89517eabd53a469aa606cd537fd57d68a7  CA_220_3_72_4.txt (31680 bytes)
- cb00750b9857e341f962f1c988f8dc657cdd1b51dd94e6c0b2c8849afe6b129d  CA_212_3_70_4.txt (29680 bytes)
- 12d8b67c5fca0cc5a43867b50f777eab1c4e15f366cd99ca20fa7566e3b0b073  CA_340_3_288_4.txt (195840 bytes)
- 50de252b5c798a053229777818d5812c11c7695475b222e05f4fe32797971655  CA_356_3_292_4.txt (207904 bytes)
- 6a2174356f207d41b52593894068841222a12ecef7704f4f6865f331f612cab6  CA_200_3_68_4.txt (27200 bytes)
- 38bb9ec6fbb6433dbebacb57b7007963150199e870657a35ec0458c5bdcd7c07  CA_382_4_7_4.txt (5348 bytes)
