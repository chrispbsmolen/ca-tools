Construction: Tau-stratified multi-species power construction of Colbourn and Zhou 2012 (`powercz-1`, Theorem 2.2 with Lemma 2.3) using Reed-Solomon hash families over `GF(q)` (`e = 2, 3, 4`) across 8 higher-strength certificates (`t = 3, 5, 6`; `v = 2, 3, 4, 6`). By Lemma 2.3, species `S` needs only `(e - 1) * tau(S) + 1` rows declaring it: constant rows (`tau = 0`) are stripped from `M - 1` blocks, and higher-`tau` blocks (such as rainbow `(1,1,1)` triples at `t = 3`, weights `[2, 4]` and `[3]` at `t = 6, v = 2`, `(2,2,2)` and `tau >= 11` at `t = 6, v = 3`, and `tau = 9` at `t = 5, v = 4`) use compact bespoke quilting arrays constructed by group-orbit set cover (`programs/Wave26OrbitQuilt.cs`) and breakout-weighted focused tabu row reduction (`programs/Wave26TauQuilt.cs`), each verified exhaustively by `tools/construction_cert.py`.

Built from: Counted VERIFIED covering arrays stored in `table/arrays/` (referenced by exact canonical `array_sha256` or stripped/stratified into ASCII quilting files verified exhaustively by `tools/construction_cert.py`; zero Torres-Jimenez ingredients).

Who made each starting array:
- Christopher Smolen: `CA_136_5_68_2.txt`, `CA_45_3_14_3.txt`
- Jack Yuan: `CA_3620_6_19_3.txt`, `CA_4489_5_23_4.txt`
- Ossama Moustafa: `CA_260_6_19_2.txt`, `CA_492_6_43_2.txt`
- Christopher Smolen (the starting array CA(726; 3, 122, 6)), Bai XunDi (the post-optimisation): `CA_725_3_122_6.txt`
- Giovanni Arangio: `CA_128_3_32_4.txt`

Program: `programs/wave26_build_powercz.py`, `programs/Wave26OrbitQuilt.cs`, and `programs/Wave26TauQuilt.cs` (all included in this submission folder), verified with `tools/construction_cert.py` and `tools/check_constructions.py --light`.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction & Verification

```bash
python3 tools/check_constructions.py submissions/mohamed-wave26-2026-12 --light
```

## Verified Certificates (8)

| Certificate | t | v | k | N | Construction Detail | Rows Saved | Canonical Array SHA-256 |
|---|---:|---:|---:|---:|---|---:|---|
| `CA_402_3_14641_3.cert.json` | 3 | 3 | 14641 | 402 | RS(GF(11), e=4, M=10; strip N=42, tau>=3 N=35) | -4 | `97501433dd5e1d6ec9799f15ba5657eda79d3df7ab5a7236899b02f1f5bfc976` |
| `CA_856_3_29791_4.cert.json` | 3 | 4 | 29791 | 856 | RS(GF(31), e=3, M=7; strip N=124, tau>=3 N=116) | -33 | `66b179a63393d1c2d6c2b2a1fb05f8037503e18c0cc7f83336a5434c98a2d6ea` |
| `CA_2884_3_14641_6.cert.json` | 3 | 6 | 14641 | 2884 | RS(GF(121), e=2, M=4; strip N=720, tau>=3 N=719) | -2 | `45d6faf5d5ffc4db9b52c7b25fdd03904db55745c1a632de40a5e179b9862cd0` |
| `CA_1744_5_79507_2.cert.json` | 5 | 2 | 79507 | 1744 | RS(GF(43), e=3, M=13; strip N=134) | -11 | `ac72c8539daa7d007bfa800cb0a2bf824c261eb27de8a2ef4394a04eff7009c1` |
| `CA_84629_5_11816_4.cert.json` | 5 | 4 | 11816 | 84629 | RS(GF(23), e=3, M=19; tau>=9 N=4158) | -3835 | `cb584ac56969d2fb40362fc610e6d270b42c62a230d818bb46863832605bb75a` |
| `CA_4832_6_6859_2.cert.json` | 6 | 2 | 6859 | 4832 | RS(GF(19), e=3, M=19; strip N=259, tau>=8 N=251, tau>=9 N=238) | -60 | `bc73ce679b23af981ce1ccffa024ebe0712345d9f78b848c54ceec421b497d03` |
| `CA_9348_6_79507_2.cert.json` | 6 | 2 | 79507 | 9348 | RS(GF(43), e=3, M=19; pure table) | -4 | `2d3b8c258ea1d5e2574ef51a8b3cef62f24e43f3c09349a5ddce77b40f411721` |
| `CA_45606_6_361_3.cert.json` | 6 | 3 | 361 | 45606 | RS(GF(19), e=2, M=13; strip N=3618, tau>=11 N=3476, tau>=12 N=2472) | -1441 | `503019ad0d709aefc268fd9ca9af5160da4a6d06948105f39b25e2394128cec3` |
