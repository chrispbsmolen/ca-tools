# 35 covering arrays: label columns on additive-map cores, and an additive-map array over GF(16) with symbol fusion and tabu search

Submitter: Josh Means (independent researcher). Fourth submission, December 29, 2026. The table (table/ca_table.csv and table/derived.csv) was read again on December 29, 2026, at 8:01 AM (US Mountain time).

Construction: label columns added to additive-map cores (24 arrays), and an additive-map array over GF(16) with symbol fusion and tabu search (11 arrays of strength 2). Details under Methods and credit.

Built from: the cores of CA(388; 3, 518, 4), CA(292; 3, 262, 4) and CA(240; 3, 132, 4) of Josh Means's first submission (pull request 420), and CA(280; 3, 145, 4), CA(356; 3, 292, 4), CA(388; 3, 544, 4), CA(396; 3, 552, 4), CA(404; 3, 558, 4) and CA(436; 3, 578, 4) of his third (pull request 450). All are in the table. The 11 arrays of strength 2 start from CA(400; 2, 64, 16), made for this submission.

Program: none is included. The steps are under Methods and credit, and the array files are the record.

## The arrays

| file | array | best in this submission at k | table's best at the array's own k |
|---|---|---|---|
| CA_288_3_147_4.txt | CA(288; 3, 147, 4) | 146 and 147 | k = 147: 292 (colbourn-2024-11-ug, CITED, row k=152) |
| CA_296_3_275_4.txt | CA(296; 3, 275, 4) | 263 to 275 | k = 275: 304 (pr-403, VERIFIED, row k=276) |
| CA_300_3_276_4.txt | CA(300; 3, 276, 4) | 276 | k = 276: 304 (pr-403, VERIFIED, row k=276) |
| CA_304_3_277_4.txt | CA(304; 3, 277, 4) | 277 | k = 277: 321 (pr-422, VERIFIED, row k=277) |
| CA_308_3_278_4.txt | CA(308; 3, 278, 4) | 278 | k = 278: 330 (pr-426, VERIFIED, row k=278) |
| CA_312_3_279_4.txt | CA(312; 3, 279, 4) | 279 | k = 279: 338 (pr-426, VERIFIED, row k=279) |
| CA_316_3_281_4.txt | CA(316; 3, 281, 4) | 280 and 281 | k = 281: 340 (pr-450, VERIFIED, row k=288) |
| CA_320_3_282_4.txt | CA(320; 3, 282, 4) | 282 | k = 282: 340 (pr-450, VERIFIED, row k=288) |
| CA_324_3_283_4.txt | CA(324; 3, 283, 4) | 283 | k = 283: 340 (pr-450, VERIFIED, row k=288) |
| CA_328_3_285_4.txt | CA(328; 3, 285, 4) | 284 and 285 | k = 285: 340 (pr-450, VERIFIED, row k=288) |
| CA_332_3_286_4.txt | CA(332; 3, 286, 4) | 286 | k = 286: 340 (pr-450, VERIFIED, row k=288) |
| CA_336_3_288_4.txt | CA(336; 3, 288, 4) | 287 and 288 | k = 288: 340 (pr-450, VERIFIED, row k=288) |
| CA_356_3_294_4.txt | CA(356; 3, 294, 4) | 293 and 294 | k = 294: 364 (doi:10.1002/jcd.21963, CITED, row k=336) |
| CA_360_3_296_4.txt | CA(360; 3, 296, 4) | 295 and 296 | k = 296: 364 (doi:10.1002/jcd.21963, CITED, row k=336) |
| CA_388_3_554_4.txt | CA(388; 3, 554, 4) | 545 to 554 | k = 554: 404 (pr-450, VERIFIED, row k=558); 396 at k = 545 to 552 (pr-450) |
| CA_396_3_558_4.txt | CA(396; 3, 558, 4) | 555 to 558 | k = 558: 404 (pr-450, VERIFIED, row k=558) |
| CA_404_3_564_4.txt | CA(404; 3, 564, 4) | 559 to 564 | k = 564: 420 (pr-450, VERIFIED, row k=570) |
| CA_408_3_566_4.txt | CA(408; 3, 566, 4) | 565 and 566 | k = 566: 420 (pr-450, VERIFIED, row k=570) |
| CA_412_3_568_4.txt | CA(412; 3, 568, 4) | 567 and 568 | k = 568: 420 (pr-450, VERIFIED, row k=570) |
| CA_416_3_570_4.txt | CA(416; 3, 570, 4) | 569 and 570 | k = 570: 420 (pr-450, VERIFIED, row k=570) |
| CA_420_3_572_4.txt | CA(420; 3, 572, 4) | 571 and 572 | k = 572: 436 (pr-450, VERIFIED, row k=578) |
| CA_424_3_574_4.txt | CA(424; 3, 574, 4) | 573 and 574 | k = 574: 436 (pr-450, VERIFIED, row k=578) |
| CA_428_3_578_4.txt | CA(428; 3, 578, 4) | 575 to 578 | k = 578: 436 (pr-450, VERIFIED, row k=578) |
| CA_436_3_582_4.txt | CA(436; 3, 582, 4) | 579 to 582 | k = 582: 442 (colbourn-2024-11-ug, CITED, row k=624) |
| CA_400_2_66_16.txt | CA(400; 2, 66, 16) | 35 to 66 | k = 66: 448 (pr-420, VERIFIED, row k=67); 423 at k = 35 (pr-435); 436 at k = 36 (pr-435) |
| CA_442_2_67_16.txt | CA(442; 2, 67, 16) | 67 | k = 67: 448 (pr-420, VERIFIED, row k=67) |
| CA_453_2_68_16.txt | CA(453; 2, 68, 16) | 68 | k = 68: 465 (pr-420, VERIFIED, row k=68) |
| CA_468_2_69_16.txt | CA(468; 2, 69, 16) | 69 | k = 69: 482 (pr-420, VERIFIED, row k=69) |
| CA_394_2_66_15.txt | CA(394; 2, 66, 15) | 35 to 66 | k = 66: 426 (pr-420, VERIFIED, row k=66); 406 at k = 35 and 36 (colbourn-2024-11-ug); 418 at k = 37 (colbourn-2024-11-ug) |
| CA_411_2_67_15.txt | CA(411; 2, 67, 15) | 67 | k = 67: 433 (pr-443, VERIFIED, row k=67) |
| CA_421_2_68_15.txt | CA(421; 2, 68, 15) | 68 | k = 68: 443 (pr-420, VERIFIED, row k=68) |
| CA_432_2_69_15.txt | CA(432; 2, 69, 15) | 69 | k = 69: 450 (colbourn-2024-11-ug, CITED, row k=102) |
| CA_381_2_66_14.txt | CA(381; 2, 66, 14) | 48 to 66 | k = 66: 399 (colbourn-2024-11-ug, CITED, row k=72); 384 at k = 48 (pr-214); 389 at k = 49 (pr-122); 392 at k = 50 (colbourn-2024-11-ug); 396 at k = 51 to 54 (colbourn-2024-11-ug); 398 at k = 55 to 60 (pr-448) |
| CA_384_2_67_14.txt | CA(384; 2, 67, 14) | 67 | k = 67: 399 (colbourn-2024-11-ug, CITED, row k=72) |
| CA_391_2_68_14.txt | CA(391; 2, 68, 14) | 68 | k = 68: 399 (colbourn-2024-11-ug, CITED, row k=72) |

Each array is smaller than the table at every k in its "best" range. Where two arrays here cover the same k, the smaller one is named. derived.csv gives no smaller size for any of these k.

## Methods and credit

1. **Label columns on additive-map cores (24 arrays: the 288, 296, 300, 304, 308, 312, 316, 320, 324, 328, 332, 336, 356, 360, 388, 396, 404, 408, 412, 416, 420, 424, 428 and 436).** This is method 1 of our third submission. Each array starts from the core of an array of our first submission (pull request 420): the rows developed from F_2-linear maps under the additive group of GF(4), Giovanni Arangio's additive-map construction (submission arangio-additive-maps-2026-12), with the maps a union of orbits of a small group, the idea of Piyush Kumar's submission kumar-2026-12-t3. The cores are those of CA(388; 3, 518, 4) (97 maps on 512 points), CA(292; 3, 262, 4) (73 maps on 256 points) and CA(240; 3, 132, 4) (60 maps on 128 points), without their extra columns. Twenty-two of the arrays add more F_2-linear maps to the core (4 rows each). Our program added them one at a time, using 3,000 random draws per map (skipping draws with two equal masks) and keeping the highest score, a score that favours small difference classes; they were added individually, without imposing orbit symmetry. Then label columns are added at the same number of rows: in each label column, the rows of each map are either all equal (tied) or free, and a tabu search picks the ties and the values so that every three columns are covered. Columns that are constant on most maps' rows, added to an additive-map array at the same number of rows, are the idea of Piyush Kumar's submission kumar-2026-12-extensions (pull request 403); a column constant on each map's rows at strength 2 is Yang Yu's (yu-2026-12-t2-onecol). Our own part is the tied-or-free search, the added maps and the arrays. Our label columns grew from Yang Yu's column through our first submission (its HOW.md, method 3), so the credit cell names Giovanni Arangio, Piyush Kumar and Yang Yu with Josh Means. The 396 also has 8 extra rows, with random values in the core's columns and free in every label column.
   - **The chains** (each construction cell gives its own):
     - The 288, 356, 388, 396, 404 and 436 continue from arrays of our third submission (the 280 at k = 145, the 356 at k = 292, the 388 at k = 544, the 396 at k = 552, the 404 at k = 558 and the 436 at k = 578) by adding label columns; the 288 also adds 2 maps, and its builds_on lists postop-nck2013, as the table does for CA(240; 3, 132, 4) and CA(280; 3, 145, 4), the arrays it starts from.
     - The 296 and 300 start with 7 label columns and add one label column at a time.
     - The 304, 308, 312, 324 and 332 continue from the 300, the 304, the 308, the 320 and the 328 here, each with one more map and one more label column.
     - The 360, 408, 412, 416, 420 and 424 continue from the 356, the 404, the 408, the 412, the 416 and the 420 here, each with one more map and 2 more label columns.
     - The 316, 320, 328, 336 and 428 went through finds that are not sent, because an array here has the same number of rows and more columns: CA(316; 3, 280, 4), CA(320; 3, 281, 4), CA(328; 3, 284, 4), CA(336; 3, 287, 4) and CA(428; 3, 576, 4). The 316 at k = 280 came from the 312 here, the 320 at k = 281 from the 316 at k = 280, the 328 at k = 284 from the 324 here, the 336 at k = 287 from the 332 here and the 428 at k = 576 from the 424 here, each with one more map and one more label column (2 for the 428). Then the 316, 320, 328, 336 and 428 here each added one more label column (2 for the 428) with the same maps.
2. **An additive-map array over GF(16), symbol fusion and tabu search (11 arrays of strength 2: the 400, 442, 453, 468, 394, 411, 421, 432, 381, 384 and 391).**
   - Our program lin2 developed 25 F_2-linear maps from F_2^6 to F_2^4 under the additive group of GF(16), giving CA(400; 2, 64, 16). The maps are a union of orbits of a small group. This is Giovanni Arangio's additive-map construction, with the maps taken as orbits of a group as in Piyush Kumar's submission kumar-2026-12-t3.
   - Our tabu search program sta then added two columns at 400 rows: the 400 here. From it, sta added one more column with 47 more rows (447) and removed rows one at a time with repair, down to 442: the 442. In the same way, sta went from the 442 with 22 more rows (464) down to 453: the 453; and from the 453 with 19 more rows (472) down to 468: the 468.
   - Fusing one symbol of CA(400; 2, 64, 16) (Lemma 3.1 of Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010, two rows fewer) gave CA(398; 2, 64, 15). This fusion starts from the 64-column array, not from the 66-column 400 here. sta removed rows one at a time with repair, down to 394, then added two columns: the 394. From the 394, sta added one more column with 30 more rows (424) and removed rows one at a time with repair, down to 411: the 411. In the same way, sta went from the 411 with 15 more rows (426) down to 421: the 421; and from the 421 with 15 more rows (436) down to 432: the 432.
   - Fusing one more symbol of the 394 gave CA(392; 2, 66, 14). From it, sta made two more arrays:
     - the 381, by removing rows, and from the 381 the 384, by adding one column with 3 more rows;
     - the 391, by adding two columns, then removing one row.
   - Fusion (in the 394, 381 and 391; the 411 starts from the 394, the 421 from the 411, the 432 from the 421 and the 384 from the 381), tabu search and row removal are credited in builds_on. The credit cell names Giovanni Arangio and Piyush Kumar with Josh Means.

Published methods (group development and cover starters, tabu search, row removal, symbol fusion) are credited in builds_on, as in our earlier submissions.

Other work on the same cores: pull requests 426, 437 and 441 (Abylay Dospayev) also add columns to the core of our CA(388; 3, 518, 4), and pull request 426 also builds on the starter list of our CA(240; 3, 129, 4), the start of our CA(240; 3, 132, 4); pull request 436 (Muhamat Mohamed) adds columns and rows to our CA(240; 3, 132, 4). The arrays here use none of those arrays or methods.

## Our earlier submissions

- **First submission** (pull request 420): beaten here are CA(482; 2, 69, 16) by the 468 (k = 69); CA(465; 2, 68, 16) by the 453 (k = 68); CA(448; 2, 67, 16) by the 400 (k = 37 to 66) and the 442 (k = 67); CA(443; 2, 68, 15) by the 421 (k = 68); CA(426; 2, 66, 15) by the 394 (k = 38 to 66).
- **Second submission** (pull request 443): beaten here is CA(433; 2, 67, 15) by the 411 (k = 67).
- **Third submission** (pull request 450): beaten here are CA(436; 3, 578, 4) by the 420 (k = 571 and 572), the 424 (k = 573 and 574) and the 428 (k = 575 to 578); CA(420; 3, 570, 4) by the 404 (k = 559 to 564), the 408 (k = 565 and 566), the 412 (k = 567 and 568) and the 416 (k = 569 and 570); CA(404; 3, 558, 4) by the 388 (k = 553 and 554) and the 396 (k = 555 to 558); CA(396; 3, 552, 4) by the 388 (k = 545 to 552); CA(340; 3, 288, 4) by the 316 (k = 280 and 281), the 320 (k = 282), the 324 (k = 283), the 328 (k = 284 and 285), the 332 (k = 286) and the 336 (k = 287 and 288). Six of its arrays are starting arrays here: CA(280; 3, 145, 4), CA(356; 3, 292, 4), CA(388; 3, 544, 4), CA(396; 3, 552, 4), CA(404; 3, 558, 4) and CA(436; 3, 578, 4). The 356, 388, 396, 404 and 436 here have the same sizes as their starting arrays, with more columns.

## Checks

Every array was checked on every set of t columns by checking programs written by Claude, separate from the search. For the 24 arrays of strength 3: two compiled exact counters (check2 and cacheck) and a separate numpy counter, each over all sets of three columns. For the 11 arrays of strength 2: check2, cacheck, check.py and a separate numpy counter, each over all pairs of columns. For every array, broken copies (the last row removed, or one symbol pair erased) were rejected.

## AI tools used: yes

The search programs, the checking programs and this text were written by Claude (Anthropic), working for Josh Means. Before sending, all 35 files were also checked by a program written by GPT (OpenAI) and one written by Gemini (Google). Josh Means takes responsibility for the submission.

## SHA-256 of the array files

- 94a0647dabb3e459075696b4d543927f336ac2f53c2f7141f9cafaa94915b7b1  CA_288_3_147_4.txt (84960 bytes)
- d26277981225621586a027821a46a1c28a92d2066f455cd2f3b244440be6df82  CA_296_3_275_4.txt (163096 bytes)
- 4ad749ab29b64a492f6822ba70198d2103d65cdcb500f0dec3bbfc7742031199  CA_300_3_276_4.txt (165900 bytes)
- fd45910af789980dce2f6dec0721f024fb96b5d10648d1b0d4130ad4333b864e  CA_304_3_277_4.txt (168720 bytes)
- afd4d28283b7f07dd1fe72f32f219e8f00b2f182d0bb8e714d3b82edd8e33170  CA_308_3_278_4.txt (171556 bytes)
- 8c2b27bfa5baea3df83b977b1d9c0083d77707f1060b1e29aa7a638f7edf5a2c  CA_312_3_279_4.txt (174408 bytes)
- 38d8822fae43618f0137f70419187d8a2bfe47f5a906fdc733fd988ca7024067  CA_316_3_281_4.txt (177908 bytes)
- d7226c5cec6d07eabb5dd3a7b45e34f2a4c66039c90aef5ebae98b54089dcc9f  CA_320_3_282_4.txt (180800 bytes)
- ce7f3d5ff7d4be3d14f2846ca44ea9579383e249d2fce607d69454ed19db0cf4  CA_324_3_283_4.txt (183708 bytes)
- 4bdc5fb09d80ef9c9d336052396f147757c4c53341c8276f5e3e5410611d76a1  CA_328_3_285_4.txt (187288 bytes)
- d094372dea525986eb812df93f152d1a465e05c6d0573cf0c07ec301b19cb0a9  CA_332_3_286_4.txt (190236 bytes)
- 738bde5978a6699aa2284ea4a909aca7f9564d593bbd621f86350ba4dfdd4335  CA_336_3_288_4.txt (193872 bytes)
- 40d48dbd409a971467a6791aa724e7efa4ea4c4593b3c536693194263f5ed8c8  CA_356_3_294_4.txt (209684 bytes)
- 217975e6d8a7cdf366ba2204ef5d12756b7071315fb96a660ab8f304ba6fac18  CA_360_3_296_4.txt (213480 bytes)
- b8c646b8460f0cba78098341389d3d3b03abec2fe94b8d614c144e0749db71a0  CA_388_3_554_4.txt (430292 bytes)
- ca5561e1e278726f2fc83b29e62490284f621e92eb7ab97b91bf22625b9e020d  CA_396_3_558_4.txt (442332 bytes)
- cf8caabb36364e1bc510ae357584f979d21b85eee5964a267e26e72fe9c1967f  CA_404_3_564_4.txt (456116 bytes)
- 75b8f31b8ad701c6022fb9dae9e501d549d152db7b127591b165217111efd0f4  CA_408_3_566_4.txt (462264 bytes)
- 1fa8cd0c379f7ce755748a8c9c3f4634ca5252e61e467dc917525d29a446519e  CA_412_3_568_4.txt (468444 bytes)
- 5e42ce27ec9d555ca51fca121ac020ad6cbc84e8509d8bc063f05753f3b71669  CA_416_3_570_4.txt (474656 bytes)
- 71f9e5ed844d326701fcf93d0f63570fdf729e6efa85b1f9f2705a55dc9f60c3  CA_420_3_572_4.txt (480900 bytes)
- 8ba9fbc56d8e36ceb3863e09bab592e56654d74c5d001b0327e3c283d2f8a755  CA_424_3_574_4.txt (487176 bytes)
- c4655ad94bad2464fb86be8d41fcae1b6034bc5f5be46fc7895077f790726aa2  CA_428_3_578_4.txt (495196 bytes)
- 91c7df26d9b5bc2985c3ab56d8c75e9b2ae3ff7edd09801cdfc26e771078af41  CA_436_3_582_4.txt (507940 bytes)
- 2034c0ff233ca84370c7e3ca4458d31ca9730f8a21d2470ae8e40e38530f9c6f  CA_400_2_66_16.txt (63126 bytes)
- a951864e58c446c8aa4b062a2dd80fdea86c18f7afade1120cc51569d27ca2fc  CA_442_2_67_16.txt (70783 bytes)
- 0cac85177d0893b9157e4aca006db12bd23858be80dc21e8ca0d514a3e80484f  CA_453_2_68_16.txt (73599 bytes)
- 99bcd572ac4309b5931fe8d9e426eb52a4591c4f95d69c1ab5c827e1f22835f3  CA_468_2_69_16.txt (77186 bytes)
- eb34d1ea10e944d69837da97855792ea605620debdf7f2751c83a8ee3dbb34dd  CA_394_2_66_15.txt (61113 bytes)
- 835f5112ed7811dbd12ca60c2aa361a89b4b5f369396d9bcf26d36ac025610f3  CA_411_2_67_15.txt (64610 bytes)
- 4317a01c3dcf9da201bea6ab692767a7ad4c78bbbc95467cb2ecf3fe03c7065e  CA_421_2_68_15.txt (67194 bytes)
- 795a2f797e177af1a6e3d7e0b45afdeec22491cfe7b85d25339619b8d30cf509  CA_432_2_69_15.txt (69985 bytes)
- 757d2de7015fbd113e6a1a7ff1a3e9d31b5fedeff348ce77701cfc3c4231b2cf  CA_381_2_66_14.txt (57959 bytes)
- 4d4e1504119d827335cdc7694262525463ae69378bd586b836323465b59f056a  CA_384_2_67_14.txt (59275 bytes)
- dde1e8f2d70e4adac33c1d8192c22f44368aa2123faa16141c0d2793acd03e9e  CA_391_2_68_14.txt (61235 bytes)
