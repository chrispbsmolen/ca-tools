Construction: Power construction of Colbourn and Zhou 2012 (`powercz-1`, Theorem 2.2 with Lemma 2.3) using Reed-Solomon hash families over `GF(q)` (`e = 2, 3, 4`) combined with verified `table/arrays/` covering arrays (either exact-width `table` ingredients or constant-row-stripped quilting arrays where `d <= v` pairwise-disjoint rows are permuted to constant rows and omitted from `M - 1` of the `M` blocks, since `tau(constant) = 0` requires only 1 block) across 24 higher-strength certificates (`t = 3, 4, 5, 6`; `v = 2, 3, 4`).

Built from: Counted VERIFIED covering arrays stored in `table/arrays/` (referenced by exact canonical `array_sha256` or included as constant-row-stripped ASCII quilting files checked exhaustively by `tools/construction_cert.py`).

Who made each starting array:
- Christopher Smolen: `CA_12_3_11_2.txt`, `CA_46_4_24_2.txt`, `CA_126_5_28_2.txt`, `CA_128_5_32_2.txt`, `CA_45_3_14_3.txt`, `CA_51_3_16_3.txt`, `CA_718_6_181_2.txt`
- Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010 (the ingredient CA(64; 5, 14, 2)), Christopher Smolen (the derivation): `CA_32_4_13_2_973d586c.txt`
- Colbourn and Keri 2009: `CA_206_5_103_2.txt`
- Ossama Moustafa: `CA_310_6_23_2.txt`, `CA_325_6_25_2.txt`, `CA_335_6_27_2.txt`, `CA_341_6_29_2.txt`, `CA_398_6_32_2.txt`
- Timothée Raso: `CA_54_3_18_3.txt`
- Craig Vander Galien: `CA_219_4_16_3.txt`, `CA_297_4_27_3.txt`, `CA_978_5_25_3.txt`
- Dimitrios Noulas: `CA_312_4_29_3.txt`
- Giovanni Arangio: `CA_128_3_32_4.txt`
- Jack Yuan: `CA_976_4_28_4.txt`, `CA_988_4_30_4.txt`, `CA_1711_4_107_4.txt`, `CA_1730_4_109_4.txt`

Program: `programs/wave24_build_powercz.py` (included in this submission folder), verified with `tools/construction_cert.py` and `tools/check_constructions.py --light`.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction & Verification

```bash
python3 tools/check_constructions.py submissions/mohamed-wave24-2026-12 --light
```

## Verified Certificates (24)

| Certificate | t | v | k | N | Family | Rows Saved | Canonical Array SHA-256 |
|---|---:|---:|---:|---:|---|---:|---|
| `CA_78_3_14641_2.cert.json` | 3 | 2 | 14641 | 78 | GF(11), e=4, M=7 | -14 | `b4e78093d317df3a27b11664742bb85212a11456894a2e060f05edf4215cf9dd` |
| `CA_423_3_28561_3.cert.json` | 3 | 3 | 28561 | 423 | GF(13), e=4, M=10 | -37 | `9c8a1413bddfce763dd25342bc42603f169645d46ae3fa50417e361067c8308e` |
| `CA_483_3_65536_3.cert.json` | 3 | 3 | 65536 | 483 | GF(16), e=4, M=10 | -47 | `34a554e298705ffbe429484a4fe7bbb9f7b74369407cdb0eff6482f742d20902` |
| `CA_513_3_83521_3.cert.json` | 3 | 3 | 83521 | 513 | GF(17), e=4, M=10 | -55 | `fb0a3f17fbe78f8cb772f8af1f40f01838dc4c6980f0d5471a6915ab15bd8ef5` |
| `CA_872_3_32768_4.cert.json` | 3 | 4 | 32768 | 872 | GF(32), e=3, M=7 | -32 | `ec1a99396f6f5710803a342e22638d2c12d6f3c66435812071fb9ece87941b3f` |
| `CA_398_4_12167_2.cert.json` | 4 | 2 | 12167 | 398 | GF(23), e=3, M=9 | -5 | `86cc925e6e1ed5c524cad4368636a7fdccc1d4ff9894d456c56cc49efdb4e032` |
| `CA_404_4_28561_2.cert.json` | 4 | 2 | 28561 | 404 | GF(13), e=4, M=13 | -38 | `9dc9a6a03aca472cea06c8a664c37b792986d162f90bdf959745f4cc95e3317f` |
| `CA_3237_4_19683_3.cert.json` | 4 | 3 | 19683 | 3237 | GF(27), e=3, M=11 | -184 | `829508679478b2b390fd339e269775b354fdbe5bf01be379e7c8fa4e69658f73` |
| `CA_3412_4_24389_3.cert.json` | 4 | 3 | 24389 | 3412 | GF(29), e=3, M=11 | -76 | `451aeec8dbb195730e3a97b1824b14a9ecba889b9a63d8ab3b1f5cb75732c5d0` |
| `CA_3459_4_65536_3.cert.json` | 4 | 3 | 65536 | 3459 | GF(16), e=4, M=16 | -317 | `0383910919cae59e3f1eefaf98b3f070f6d01600672e53fa9d665709618c95b4` |
| `CA_11977_4_11449_4.cert.json` | 4 | 4 | 11449 | 11977 | GF(107), e=2, M=7 | -230 | `23db1bbdc6898f1f3ab665a659cd6c9c7a1772a7b9ca9e57a663e5d9ef64fe51` |
| `CA_12110_4_11881_4.cert.json` | 4 | 4 | 11881 | 12110 | GF(109), e=2, M=7 | -97 | `63b92d42de9006c533cd6bd5310740b2ffae6b05d24e5f60a0e6ce9a69fc7037` |
| `CA_12640_4_19683_4.cert.json` | 4 | 4 | 19683 | 12640 | GF(27), e=3, M=13 | -191 | `92fde9b9eb7156595d2f0d924d19d73a3cf82b67827e1414bdc7e9896c49ca88` |
| `CA_12796_4_24389_4.cert.json` | 4 | 4 | 24389 | 12796 | GF(29), e=3, M=13 | -191 | `86283b97ea1ac684eb950417b83f041a5e2cb36e414a2f5852b81478c3e4a141` |
| `CA_1442_5_10609_2.cert.json` | 5 | 2 | 10609 | 1442 | GF(103), e=2, M=7 | -27 | `5c1a2af15e3a37d1f48b4545ca14132f25ac1e954078672de393796f601f80e9` |
| `CA_1614_5_19683_2.cert.json` | 5 | 2 | 19683 | 1614 | GF(27), e=3, M=13 | -37 | `e2dfa98a828b8851cd4ff302135f31d61eba1109280b9f16bd846a27773d7e2a` |
| `CA_1640_5_32768_2.cert.json` | 5 | 2 | 32768 | 1640 | GF(32), e=3, M=13 | -115 | `e0861443dabd17a01bd7dc71dba9c7e341e433ae54eb71588ed53eda2989adf2` |
| `CA_16626_5_15625_3.cert.json` | 5 | 3 | 15625 | 16626 | GF(25), e=3, M=17 | -6307 | `6c052135582d3ce483bde3e8f751fde7adb5bc2075a2c1b1d8889f67d196ae06` |
| `CA_5890_6_12167_2.cert.json` | 6 | 2 | 12167 | 5890 | GF(23), e=3, M=19 | -266 | `5dd9938f8949e4c2d80a36fe362e2f735c6b96640a6a864b9c6fa5d30d2f45ec` |
| `CA_6175_6_15625_2.cert.json` | 6 | 2 | 15625 | 6175 | GF(25), e=3, M=19 | -171 | `e2d3a4980ca980d2341678abd0422f1b429fa74c8c0dee65ef8725584fc7ef31` |
| `CA_6365_6_19683_2.cert.json` | 6 | 2 | 19683 | 6365 | GF(27), e=3, M=19 | -95 | `66ab827738700799d4ba871cb295c06ee2a07f0700a91da315755a63a4aa18b5` |
| `CA_6479_6_24389_2.cert.json` | 6 | 2 | 24389 | 6479 | GF(29), e=3, M=19 | -190 | `d11bd8bddbe65e28b38c93699960da0bf5697be6bb79267826930da357f33167` |
| `CA_7180_6_32761_2.cert.json` | 6 | 2 | 32761 | 7180 | GF(181), e=2, M=10 | -1237 | `e96328a91605889be7400e664b7d727205cc66dd48f0e7e00504651bb4c237ba` |
| `CA_7562_6_32768_2.cert.json` | 6 | 2 | 32768 | 7562 | GF(32), e=3, M=19 | -855 | `abddb8faa1347c61e213b31e3ea02dc8a31d5bcc3e3facc75fceba6e6eb2b6c8` |
