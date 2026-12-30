Construction: Generalized direct product with disjoint constant rows (`product-ctj-1`, Colbourn and Torres-Jimenez 2013, Corollary 4.3), using general prefix-column truncation (`columns`) across stored PCA/product/Bose/MOLS/tabu arrays (including newly merged Waves 15-19) to expose larger mutually disjoint row cliques `d(k') > d(k)`, with 2-factor (`A x B`), nested 3-factor (`A x (B x C)`) trees across 73 strength-2 covering-array certificates (`v = 3, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18`).

Built from: Counted VERIFIED strength-2 arrays stored in `table/arrays/` (referenced by exact canonical `array_sha256` inside each `.cert.json` certificate).

Who made each starting array:
- Christopher Smolen: `CA_18_2_52_3.txt`, `CA_153_2_99_9.txt`, `CA_231_2_143_11.txt`, `CA_271_2_191_11.txt`, `CA_281_2_203_11.txt`, `CA_168_2_15_12.txt`, `CA_210_2_19_12.txt`, `CA_221_2_20_12.txt`, `CA_169_2_14_13.txt`, `CA_217_2_18_13.txt`, `CA_325_2_195_13.txt`, `CA_336_2_196_13.txt`, `CA_373_2_251_13.txt`, `CA_481_2_2717_13.txt.gz`, `CA_255_2_18_15.txt`, `CA_256_2_17_16.txt`, `CA_496_2_288_16.txt`, `CA_528_2_323_16.txt`, `CA_561_2_323_17.txt`
- Muhamat Mohamed and Antigravity: `CA_27_2_437_3.txt`, `CA_133_2_1629_6.txt`, `CA_134_2_1690_6.txt`, `CA_112_2_119_7.txt`, `CA_120_2_151_7.txt`, `CA_139_2_588_7.txt`, `CA_423_2_762_12.txt`, `CA_424_2_773_12.txt`, `CA_425_2_778_12.txt`, `CA_634_2_620_15.txt`
- Oleksii Kukuiev: `CA_42_2_8_6.txt`, `CA_156_2_100_9.txt`, `CA_179_2_133_9.txt`, `CA_246_2_205_10.txt`, `CA_297_2_109_12.txt`, `CA_484_2_2718_13.txt.gz`, `CA_490_2_2720_13.txt.gz`, `CA_532_2_324_16.txt`, `CA_656_2_148_18.txt`
- Orthogonal array of Bose 1938 (the construction); the file passed to Aaron Dwyer by C. J. Colbourn by personal communication, as listed in his CA_Database: `CA_49_2_8_7.txt`, `CA_81_2_10_9.txt`
- Muhamat Mohamed: `CA_71_2_15_7.txt`, `CA_133_2_506_7.txt`, `CA_134_2_517_7.txt`, `CA_154_2_881_7.txt`, `CA_144_2_84_9.txt`, `CA_180_2_256_9.txt`, `CA_182_2_257_9.txt`, `CA_184_2_258_9.txt`, `CA_207_2_756_9.txt`, `CA_212_2_761_9.txt`, `CA_216_2_836_9.txt`, `CA_227_2_997_9.txt`, `CA_640_2_577_16.txt`
- Jacob Earl: `CA_77_2_17_7.txt`, `CA_144_2_160_8.txt`
- Christopher Smolen (the starting array CA(133; 2, 497, 7) of the table's CA(139; 2, 535, 7)), Bai XunDi (the post-optimisations): `CA_135_2_526_7.txt`
- Oleksii Kukuiev (the starting array CA(178; 2, 732, 8)), Bai XunDi (the post-optimisation): `CA_176_2_734_8.txt`
- Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006: `CA_105_2_13_9.txt`
- David Christie & Kristina Stefanitsis: `CA_119_2_29_9.txt`
- Oleksii Kukuiev (the starting array CA(229; 2, 997, 9) of the table's CA(229; 2, 1004, 9)), Bai XunDi (the post-optimisations): `CA_225_2_996_9.txt`
- Alexander LaVerdi and Christopher Smolen (the starting array CA(225; 2, 170, 10)), Bai XunDi (the post-optimisation): `CA_220_2_170_10.txt`
- Matt Van Horn (the starting array CA(234; 2, 172, 10) of the table's CA(228; 2, 174, 10)), Bai XunDi (the post-optimisations): `CA_227_2_173_10.txt`
- 김동현 (Sogang University): `CA_292_2_105_12.txt`
- Oleksii Kukuiev (the starting array CA(299; 2, 110, 12)), Bai XunDi (the post-optimisation): `CA_298_2_110_12.txt`
- Alexander LaVerdi and Christopher Smolen (the starting array CA(319; 2, 226, 12)), Bai XunDi (the post-optimisation): `CA_312_2_226_12.txt`
- Jack Yuan: `CA_319_2_227_12.txt`
- Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012; fixed-point block: Bose 1938 (orthogonal arrays), Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006 (product): `CA_301_2_32_13.txt`, `CA_309_2_33_13.txt`
- Oleksii Kukuiev (the starting array CA(426; 2, 327, 13)), Bai XunDi (the post-optimisation): `CA_424_2_327_13.txt`
- Josh Means: `CA_448_2_67_16.txt`
- Oleksii Kukuiev (the starting array CA(550; 2, 362, 16)), Bai XunDi (the post-optimisation): `CA_544_2_344_16.txt`
- Oleksii Kukuiev (the starting array CA(702; 2, 442, 18)), Bai XunDi (the post-optimisation): `CA_696_2_441_18.txt`

Program: `programs/wave21_build_certs.py` (included in this submission folder), verified with the repository's `tools/construction_cert.py` and `tools/check_constructions.py --light`.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction & Verification

```bash
python3 tools/check_constructions.py submissions/mohamed-wave21-2026-12 --light
```

## Verified Certificates (73)

| Certificate | t | v | k | N | Tree | Rows Saved | Canonical Array SHA-256 |
|---|---:|---:|---:|---:|---|---:|---|
| `CA_43_2_22724_3.cert.json` | 2 | 3 | 22724 | 43 | 2f | -1 | `c5f436e3438f4b8e92465ab120dc00c32a5c9874d8b8dd1cbd8543d67e75515a` |
| `CA_169_2_13032_6.cert.json` | 2 | 6 | 13032 | 169 | 2f | -1 | `27aef27568c8868eed63cfe51f8af81f3787a5584af9f4f9e88cccb22ec2521b` |
| `CA_170_2_13520_6.cert.json` | 2 | 6 | 13520 | 170 | 2f | -1 | `381397fe8facc598aada135cf4b67da4b4c2d7d560fd64d36ea07b1f1b704e98` |
| `CA_186_2_4704_7.cert.json` | 2 | 7 | 4704 | 186 | 2f | -1 | `7153d81ddc620a0b31bd87120028bffb45810539bdd000ad93f7a5a36029c234` |
| `CA_200_2_7590_7.cert.json` | 2 | 7 | 7590 | 200 | 2f | -2 | `250e558696a613fb95c9bea2f9b929732456a6f87969000c6c940fdf2f1fe5d0` |
| `CA_201_2_7755_7.cert.json` | 2 | 7 | 7755 | 201 | 2f | -2 | `6ced539f09dea376eecd7f13c7db5c24262f43b1f174bfe4ab24a9f05ccec99e` |
| `CA_202_2_7890_7.cert.json` | 2 | 7 | 7890 | 202 | 2f | -1 | `61502f7744402fcdd4ed8f175bbe2d56372ef251398ec8da6d61f0d97a1d1f7a` |
| `CA_204_2_8602_7.cert.json` | 2 | 7 | 8602 | 204 | 2f | -1 | `694fd9e44762e2cab34235003f514fa688484a88426528a511be68c18e625e2b` |
| `CA_257_2_88788_7.cert.json` | 2 | 7 | 88788 | 257 | 2f | -1 | `05f7586ad4e690ad33c8ff71b32b7c47fffb2c589c27f9c094efd17f5708f643` |
| `CA_259_2_92463_7.cert.json` | 2 | 7 | 92463 | 259 | 2f | -2 | `07ef5afc191b31f13fcdd20746c16cbe3ea57bf32c6874d607fd36fe213607a5` |
| `CA_260_2_98672_7.cert.json` | 2 | 7 | 98672 | 260 | 2f | -1 | `0704e4352cf236d72d014b9c404fbb1609bfb31a9b58435932b849610452c392` |
| `CA_312_2_99792_8.cert.json` | 2 | 8 | 99792 | 312 | 2f | -3 | `665023a97ba532dea266933363ab570cb9eea540b7f4e77834c1f80d77ab9d25` |
| `CA_253_2_2450_9.cert.json` | 2 | 9 | 2450 | 253 | 2f | -6 | `c2964b8f4d140b549aba8a024b90611c6922509b9361e38557333b441158b25b` |
| `CA_255_2_2460_9.cert.json` | 2 | 9 | 2460 | 255 | 2f | -4 | `ff9d2c359bdd7c6c26bf3b6aa9bcf165bc3071a2b0e719c21a81f5b9aaa042d4` |
| `CA_256_2_2470_9.cert.json` | 2 | 9 | 2470 | 256 | 2f | -3 | `09d8c4d11bea43218519955f03a467a3fc2652acd8fc7744c594749e6f4335b5` |
| `CA_257_2_2500_9.cert.json` | 2 | 9 | 2500 | 257 | 2f | -2 | `351f345ec09d95e8270988d27bd104f05f717b1a7b80c35a4bbe5ee5dbdca316` |
| `CA_258_2_2530_9.cert.json` | 2 | 9 | 2530 | 258 | 2f | -1 | `5d7011c3d26bcd18e5857714f1871d49a1df84460a460e2575dd01cb624418e1` |
| `CA_277_2_3185_9.cert.json` | 2 | 9 | 3185 | 277 | 2f | -2 | `7db450d451ef6302e6c1a2a7bc5cb9e5d30fddd568762a1ae0f6b7a0218fa72d` |
| `CA_279_2_7310_9.cert.json` | 2 | 9 | 7310 | 279 | 2f | -7 | `319daa78c123e6547d921c8bcc1460a71186001cb2606bb0709d3bedb89f0178` |
| `CA_280_2_7320_9.cert.json` | 2 | 9 | 7320 | 280 | 2f | -6 | `85f0d9b327fcc0167139373eb5f56280eee3d9dd562f17b6e6d51fce00da2003` |
| `CA_281_2_7340_9.cert.json` | 2 | 9 | 7340 | 281 | 2f | -5 | `c8bb3a69d2c5e06a0b4a254f1f641c20a06642dee9ae9e6b52b6257ebfb1d1d1` |
| `CA_295_2_8360_9.cert.json` | 2 | 9 | 8360 | 295 | 2f | -1 | `37798700894e5141a84528e9b438650bfb0bc3c2c3329effe8efd6cf33f1076c` |
| `CA_314_2_11039_9.cert.json` | 2 | 9 | 11039 | 314 | 2f | -1 | `44e1043acfc656ffbe093f339d1f357f84b84caea625e75799783f34c59e8d4f` |
| `CA_315_2_20999_9.cert.json` | 2 | 9 | 20999 | 315 | 2f | -2 | `257a1b93d1cf2fef7b81767a0280bbb7f6c8044aa0c5da943aad3aca277312cc` |
| `CA_316_2_21248_9.cert.json` | 2 | 9 | 21248 | 316 | 2f | -6 | `7adea5c17209c15c0c54678684d5b233fa2749ff0292dfb4f633c9220157de29` |
| `CA_317_2_21286_9.cert.json` | 2 | 9 | 21286 | 317 | 2f | -5 | `ce1d43117cac065ee09462c73986095b70a775de8a7c6038014f6f8c21eb59a5` |
| `CA_318_2_21331_9.cert.json` | 2 | 9 | 21331 | 318 | 2f | -4 | `4d31a53c540b2a2ae6c244a37b169032fe3d4d42aded661d17b11a7af6c23940` |
| `CA_320_2_21414_9.cert.json` | 2 | 9 | 21414 | 320 | 2f | -2 | `69ef1403d08e782c5b8b2fac074ba98a06e9228681102cfb74b094b398c5ffa4` |
| `CA_321_2_21924_9.cert.json` | 2 | 9 | 21924 | 321 | 2f | -1 | `2c5393bc50d5f79b0b124a33dce5dbf715cbfe4798cbddbe4c63c31c95e80b60` |
| `CA_325_2_24255_9.cert.json` | 2 | 9 | 24255 | 325 | 2f | -2 | `c4d28932098c2a38aef391079b9fc5d6204f716907c7c2a3f1c0db0a80e13017` |
| `CA_328_2_24500_9.cert.json` | 2 | 9 | 24500 | 328 | 2f | -3 | `b7c3f58ffd53a11cbd186323431a58741b470767a284b09dd7cdf90da084cced` |
| `CA_329_2_24750_9.cert.json` | 2 | 9 | 24750 | 329 | 2f | -2 | `dde113e359d6f83f7e6218dc44fdab7b4d0a2933ca1c165261f3e4b07ea352ce` |
| `CA_330_2_25047_9.cert.json` | 2 | 9 | 25047 | 330 | 2f | -1 | `1774e622b4817802dc75ddfb440ce3c3d36c2c1c357af995309e3048dba01775` |
| `CA_331_2_25344_9.cert.json` | 2 | 9 | 25344 | 331 | 2f | -2 | `9285808c7e412d0a9fffa9543e1a9a50c19ea2332e24fa01cb6a947128fb16d1` |
| `CA_343_2_62748_9.cert.json` | 2 | 9 | 62748 | 343 | 2f | -1 | `0f7cd500cfe21f42326c91a2d91095a6c440bf21ab41cd149ff4cdf82ae2027d` |
| `CA_348_2_63163_9.cert.json` | 2 | 9 | 63163 | 348 | 2f | -1 | `183b21cf77f392e114a79f752884e42fce3c2121b9310a9925770e5714133cc8` |
| `CA_352_2_72468_9.cert.json` | 2 | 9 | 72468 | 352 | 2f | -1 | `8a8d67575a3301ee8dbc726cb8a3fc61be13b5e842d87b8445e5fd38a11c82d4` |
| `CA_361_2_82668_9.cert.json` | 2 | 9 | 82668 | 361 | 2f | -2 | `92b9c6d37570b6078aa57a6e5f903ca36e198041fc459c15f5e181dbe2a2a56c` |
| `CA_381_2_99700_9.cert.json` | 2 | 9 | 99700 | 381 | 2f | -2 | `fd75f97d957aa14a1ac6e5614922a95c7f87feb9ab1e1d32d9d341e0da5760c1` |
| `CA_435_2_28730_10.cert.json` | 2 | 10 | 28730 | 435 | 2f | -1 | `eb793c0e3e2cd3c8991e88df66551fb889e9b4c4f4f550c0094dbf38d07941c1` |
| `CA_450_2_29929_10.cert.json` | 2 | 10 | 29929 | 450 | 2f | -1 | `565da54e6dcaed230519e81458cb125b47d65db765cc5be3c072ea7f8e7928a1` |
| `CA_463_2_34850_10.cert.json` | 2 | 10 | 34850 | 463 | 2f | -1 | `602fa71e1e6be6dfc21cc254c75c319cd8ef85190d772800bd204eff975c9194` |
| `CA_496_2_25740_11.cert.json` | 2 | 11 | 25740 | 496 | 2f | -1 | `b012262b8b47ce3473c3172f81a6b08447abaf99ea64af1b27629d4628dd0c93` |
| `CA_510_2_29029_11.cert.json` | 2 | 11 | 29029 | 510 | 2f | -1 | `9a837ecd8fa765e725cc4e63cd5296981b757e5dd67b8a66e0c05a806dff8d00` |
| `CA_597_2_24525_12.cert.json` | 2 | 12 | 24525 | 597 | 2f | -4 | `b097696c89880b09692c3d06abf2ab8ed39e3b8a55c9db104143ee865bbf69e1` |
| `CA_598_2_24750_12.cert.json` | 2 | 12 | 24750 | 598 | 2f | -4 | `5a01552d9ac812002103685472d2a5ef183199c3b0ed03124cfefc7c93ed37af` |
| `CA_609_2_24970_12.cert.json` | 2 | 12 | 24970 | 609 | 2f | -1 | `d3ea7ae4c84501b8cfd7e34f50125c6b44329e404eab26afd948c7097db1d744` |
| `CA_669_2_63270_12.cert.json` | 2 | 12 | 63270 | 669 | 3f | -5 | `e5cc3ad43ec11195a00ca820c800ac6f52cfccb4472caa806ee95242217894b5` |
| `CA_670_2_64125_12.cert.json` | 2 | 12 | 64125 | 670 | 3f | -4 | `d890eb2504fc35cc9ce6fdf8d61bba4b960e3d10be184bcb0680c4b54437a92b` |
| `CA_680_2_66600_12.cert.json` | 2 | 12 | 66600 | 680 | 3f | -2 | `1559b190277f95261ba53eac26e9012a6db07f2d63451d6ec6c309564f8486b7` |
| `CA_681_2_67500_12.cert.json` | 2 | 12 | 67500 | 681 | 3f | -1 | `6460447b5001b00ecd0218c5d395dd6e69b64c86a05c68b110d59c90448ee476` |
| `CA_704_2_80010_12.cert.json` | 2 | 12 | 80010 | 704 | 2f | -4 | `6f72601e97a20f2801fe0be1c455c89bea44c0410b13df7a0e15da6689321481` |
| `CA_705_2_81165_12.cert.json` | 2 | 12 | 81165 | 705 | 2f | -3 | `a405c85a67018010a7117d94694ce07ab83e63e6eb9fc86df0ea4c9ad2eb1b6e` |
| `CA_706_2_81690_12.cert.json` | 2 | 12 | 81690 | 706 | 2f | -2 | `0b55ac7d1272df1a407fcd47b609454fed9aa091e67b45bc82208678a5d6320e` |
| `CA_637_2_35672_13.cert.json` | 2 | 13 | 35672 | 637 | 2f | -11 | `14459318c1842974bc7beeca757386b89a1342d5ce1c3eb9f0d6055dfefc97e3` |
| `CA_685_2_46189_13.cert.json` | 2 | 13 | 46189 | 685 | 2f | -6 | `fa0bba4f3db12b48eeaba5cb9b19e0089638dee610349303817c6abc5b8d2fe6` |
| `CA_688_2_46206_13.cert.json` | 2 | 13 | 46206 | 688 | 2f | -3 | `9aaf5879db83d477a1d8e4097fcdd2ec87da111b02d63fd35b460e4b0dfd40c5` |
| `CA_706_2_49196_13.cert.json` | 2 | 13 | 49196 | 706 | 2f | -2 | `f8fda82ea087d53de9285731efd989d8e2f98a8a0aa880a11f959e3a379e27cb` |
| `CA_736_2_59514_13.cert.json` | 2 | 13 | 59514 | 736 | 2f | -2 | `aaf024323e1ca6f4f33e4ac5cb4276cfe3a3cd11c33bb013e0f07e6e17224de2` |
| `CA_769_2_81536_13.cert.json` | 2 | 13 | 81536 | 769 | 2f | -9 | `d91e5f97171f7ebd6dae9da789180dc0e4f6ac0061eb9a3fc46c8a2427253348` |
| `CA_777_2_84084_13.cert.json` | 2 | 13 | 84084 | 777 | 2f | -1 | `9de5113f7bf0940d0a9acfe785bbee701573727a0fdcb0f807f2e743461a244b` |
| `CA_795_2_89760_13.cert.json` | 2 | 13 | 89760 | 795 | 2f | -1 | `2c37acdccb38cecb040518d98497f65e218cf3b48747acff34c73fe7453a92c9` |
| `CA_874_2_11160_15.cert.json` | 2 | 15 | 11160 | 874 | 2f | -9 | `ac130b9be6acfc6ae1aa8deedab961316dbf756db4f8dfe650a5f90cfde3f8ca` |
| `CA_688_2_1088_16.cert.json` | 2 | 16 | 1088 | 688 | 2f | -2 | `c09472a81d96517ee9f0d4990237996ae48749c9e9726e67a94f20a8a67bc20d` |
| `CA_880_2_9537_16.cert.json` | 2 | 16 | 9537 | 880 | 2f | -5 | `4cd7b7fa0c7ce755342a19ad3581a10beb13004861b21b3057957db93b7270cf` |
| `CA_885_2_9809_16.cert.json` | 2 | 16 | 9809 | 885 | 2f | -7 | `3fc700011c1c7f532f383fbeb1a5d9b7cd713bfba9d5f184dba73596feb29a9c` |
| `CA_928_2_18432_16.cert.json` | 2 | 16 | 18432 | 928 | 2f | -2 | `0f0e50ad2a6bb28927d958ea387d4da9d84714b4fef9930458a08cf8228739e4` |
| `CA_976_2_78336_16.cert.json` | 2 | 16 | 78336 | 976 | 2f | -14 | `348dbb953f4f2b77794430fedca7ba33b3b653b60fd2ff88e7f07a0be2b5e676` |
| `CA_1008_2_87856_16.cert.json` | 2 | 16 | 87856 | 1008 | 2f | -6 | `9cef39ec935e469609d30708f90c55e035e7cd5e79a3046e1394b044fd0e70f8` |
| `CA_1012_2_88128_16.cert.json` | 2 | 16 | 88128 | 1012 | 2f | -2 | `a5c2e392c9553c98c7aa8c02047d4632f4b2eaaaf7f350cb0591d691c8fe7989` |
| `CA_1027_2_98496_16.cert.json` | 2 | 16 | 98496 | 1027 | 2f | -5 | `d84ca8e3e2a7139b62bcb81425c0b895261926271f08930272133b03e02a2ded` |
| `CA_1105_2_98838_17.cert.json` | 2 | 17 | 98838 | 1105 | 2f | -15 | `2d0b786270d517ea2b82c633cf2643bd15e4ea707870b58faac7bbc7c4453008` |
| `CA_1336_2_64827_18.cert.json` | 2 | 18 | 64827 | 1336 | 2f | -1 | `14809e56e80be968811ca5c779178a4ddc0db04c34000cf530869470f87be1b3` |
