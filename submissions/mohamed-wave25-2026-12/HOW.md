Construction: Power construction of Colbourn and Zhou 2012 (`powercz-1`, Theorem 2.2 with Lemma 2.3) using Reed-Solomon hash families over `GF(q)` (`e = 2, 3, 4`), including forbidden-symbol width matching (`forbidden`) for non-prime-power verified table arrays and constant-row-stripped quilting arrays (permuting `d <= v` disjoint rows to constant rows and omitting them from `M - 1` blocks), across 9 higher-strength certificates (`t = 4, 5, 6`; `v = 2, 3, 4`).

Built from: Counted VERIFIED covering arrays stored in `table/arrays/` (referenced by exact canonical `array_sha256` or included as constant-row-stripped ASCII quilting files checked exhaustively by `tools/construction_cert.py`; zero Torres-Jimenez ingredients).

Who made each starting array:
- Craig Vander Galien: `CA_258_4_18_3.txt`, `CA_978_5_25_3.txt`, `CA_1392_5_29_3.txt`
- Christopher Smolen: `CA_39_4_20_2_40d86cf3.txt`, `CA_134_5_36_2.txt`
- Jack Yuan: `CA_1012_4_35_4.txt`, `CA_1350_5_27_3.txt`
- Colbourn and Keri 2009 (built and checked in `ca-tools` by Christopher Smolen): `CA_214_5_108_2.txt`
- Ossama Moustafa: `CA_444_6_37_2.txt`

Program: `programs/wave25_build_powercz.py` (included in this submission folder), verified with `tools/construction_cert.py` and `tools/check_constructions.py --light`.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction & Verification

```bash
python3 tools/check_constructions.py submissions/mohamed-wave25-2026-12 --light
```

## Verified Certificates (9)

| Certificate | t | v | k | N | Family | Rows Saved | Canonical Array SHA-256 |
|---|---:|---:|---:|---:|---|---:|---|
| `CA_483_4_83521_2.cert.json` | 4 | 2 | 83521 | 483 | GF(17), e=4, M=13 | -11 | `ceaf5acb064a38913821f1e27155ad19fa00b2c727e98926c510fec20923c6eb` |
| `CA_4083_4_83521_3.cert.json` | 4 | 3 | 83521 | 4083 | GF(17), e=4, M=16 | -77 | `2aed331671717d289134bc04da9e65ddf7dcadf50bc4e98d81ac7da38044be2e` |
| `CA_13108_4_32768_4.cert.json` | 4 | 4 | 32768 | 13108 | GF(32), e=3, M=13 | -1085 | `197401c86326b81c762b978a8ef12f431060a476162dcfbdb1263779e1188092` |
| `CA_1498_5_11124_2.cert.json` | 5 | 2 | 11124 | 1498 | GF(109), e=2, M=7, f=1 | -23 | `a9c63053efbb73dd01a110a963f7beab67e109679c9ce392f256afa4640f051e` |
| `CA_1742_5_35676_2.cert.json` | 5 | 2 | 35676 | 1742 | GF(37), e=3, M=13, f=1 | -13 | `e316e87b341f699fa48d5712145993102bb3fdf483eb962244fdccb729a0ebd7` |
| `CA_16578_5_12167_3.cert.json` | 5 | 3 | 12167 | 16578 | GF(23), e=3, M=17 | -31 | `74e1221b766c029f5f5b36b9da9fadc2b6b28bd4a61466fe1fa385f58f171731` |
| `CA_22950_5_19683_3.cert.json` | 5 | 3 | 19683 | 22950 | GF(27), e=3, M=17 | -697 | `a74c3379cc42471d02ba03c345a3d12f73713a14aa448a89288d1f1184c4d171` |
| `CA_23664_5_24389_3.cert.json` | 5 | 3 | 24389 | 23664 | GF(29), e=3, M=17 | -761 | `16b505953082e0362375f5e4b0bb0557a0afd21a8e9f52a4be6a89aa1ef5ae1f` |
| `CA_8436_6_50653_2.cert.json` | 6 | 2 | 50653 | 8436 | GF(37), e=3, M=19 | -893 | `9a770b3ebe1affa6caa67e57b635ec8be0a5894ed7c62b74a55db07f7e831783` |
