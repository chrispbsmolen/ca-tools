Construction: Deterministic algebraic covering-array products from Colbourn and Torres-Jimenez (2013) across eight alphabet sizes (`v = 4, 5, 6, 7, 8, 9, 15, 16`), producing 48 Pareto-optimal strength-2 world records (improving live bounds by up to -10 rows):
1. **Product of two partitioned covering arrays (`PCA x PCA`, Colbourn and Torres-Jimenez 2013):** For verified table arrays `A = CA(N1; 2, k1, v)` (having `v` pairwise-disjoint rows on `kc1` columns) and `B = CA(N2; 2, k2, v)` (having `v` rows that are pairwise-disjoint on `kd2` columns and single-symbol constant on `kc2` columns), deleting those `v` rows from `B` and forming the partitioned covering-array product yields `CA(N1 + N2 - v; 2, kd2 * k1 + kc2 * kc1, v)`.
2. **Partitioned covering-array product with Bose orthogonal arrays (`PCA x Bose OA`, Colbourn and Torres-Jimenez 2013; Bose 1938):** For prime powers `q in {4, 5, 7, 8}` and `A = CA(N1; 2, k1, q)` with `q` pairwise-disjoint rows on `kc` columns, combining `A` with `OA(q^2; 2, q+1, q)` yields `CA(N1 + q^2 - q; 2, q * k1 + kc, q)`.
3. **Generalized direct product with disjoint constant rows (Colbourn and Torres-Jimenez 2013, Corollary 4.3):** For verified table arrays `A` and `B` with `c1` and `c2` pairwise-disjoint rows (`c1 + c2 <= v`) on kept column sets `ks1` and `ks2`, deleting disjoint constant rows yields `CA(N1 + N2 - c1 - c2; 2, ks1 * ks2, v)`.

Built from (48 verified ingredient arrays in `table/arrays/`):
- `table/arrays/CA_104_2_34_8.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_105_2_13_9.txt` (made by Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006)
- `table/arrays/CA_109_2_93_7.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_112_2_111_7.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_120_2_136_7.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_120_2_80_8.txt` (made by Christopher Smolen)
- `table/arrays/CA_121_2_81_8.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_125_2_82_8.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_129_2_84_8.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_136_2_101_8.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_144_2_160_8.txt` (made by Jacob Earl)
- `table/arrays/CA_144_2_83_9.txt` (made by Jacob Earl)
- `table/arrays/CA_19_2_6_4.txt` (made by Meagher and Stevens 2005)
- `table/arrays/CA_24_2_17_4.txt` (made by Jacob Earl)
- `table/arrays/CA_252_2_17_15.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_255_2_18_15.txt` (made by Christopher Smolen)
- `table/arrays/CA_256_2_17_16.txt` (made by Christopher Smolen)
- `table/arrays/CA_285_2_18_16.txt` (made by Bai XunDi)
- `table/arrays/CA_29_2_29_4.txt` (made by Oleksii Kukuiev (the starting array CA(30; 2, 30, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_31_2_36_4.txt` (made by Lkhagvajargal Batzorig)
- `table/arrays/CA_36_2_89_4.txt` (made by Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_37_2_95_4.txt` (made by Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_38_2_99_4.txt` (made by Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_394_2_34_15.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_39_2_106_4.txt` (made by Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation))
- `table/arrays/CA_400_2_34_16.txt` (made by David Christie & Kristina Stefanitsis)
- `table/arrays/CA_40_2_171_4.txt` (made by Josh Means)
- `table/arrays/CA_42_2_8_6.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_48_2_444_4.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_52_2_863_4.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_55_2_9_7.txt` (made by Lkhagvajargal Batzorig)
- `table/arrays/CA_66_2_225_5.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_70_2_14_7.txt` (made by Jacob Earl)
- `table/arrays/CA_77_2_17_7.txt` (made by Jacob Earl)
- `table/arrays/CA_78_2_11_8.txt` (made by Meagher and Stevens 2005)
- `table/arrays/CA_78_2_486_5.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_81_2_20_7.txt` (made by 김동현 (Sogang University))
- `table/arrays/CA_84_2_21_7.txt` (made by Jacob Earl)
- `table/arrays/CA_91_2_63_7.txt` (made by Christopher Smolen)
- `table/arrays/CA_92_2_18_8.txt` (made by David Christie & Kristina Stefanitsis)
- `table/arrays/CA_93_2_64_7.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_94_2_65_7.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_95_2_66_7.txt` (made by Oleksii Kukuiev)
- `table/arrays/CA_97_2_192_6.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_97_2_71_7.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_98_2_19_8.txt` (made by David Christie & Kristina Stefanitsis)
- `table/arrays/CA_98_2_202_6.txt` (made by Muhamat Mohamed)
- `table/arrays/CA_99_2_204_6.txt` (made by Muhamat Mohamed)

Program: `programs/reproduce_wave12.py` (standalone Python 3 standard-library script that reproduces all 48 arrays byte-for-byte directly from `table/arrays/` and verifies every SHA-256), `programs/wave12_scan.py` and `programs/wave12_generate.py` (1-swap disjoint-row clique / PCA discovery and product generator), and `programs/IndependentCAVerify.cs` (standalone exact C# verifier over all `C(k,2)*v^2` tuples — 2,458,205,675 tuples checked across all 48 arrays with 0 missing).

AI tools used: yes

## Reproduction commands

From the `ca-tools` repository root:

```bash
python3 submissions/mohamed-wave12-2026-12/programs/reproduce_wave12.py --table-dir table/arrays --out-dir /tmp/wave12_repro
```

To independently verify every tuple of all 48 arrays with `IndependentCAVerify.cs` (Windows .NET `csc` or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and product recipes

| Array | t | v | k | N | Improvement | Construction Recipe | Canonical SHA-256 |
|---|---:|---:|---:|---:|---|---|---|
| `CA_51_2_577_4.txt` | 2 | 4 | 577 | 51 | -1 (vs 52) | PCA x PCA: `CA_24_2_17_4.txt` (k=17, kc=12) x `CA_31_2_36_4.txt` (kd=29, c1=7) | `5f62bb584faf99ae2f50c5cbb6eff63d21a5995f9789599ff87640449214f32d` |
| `CA_55_2_997_4.txt` | 2 | 4 | 997 | 55 | -1 (vs 56) | PCA x PCA: `CA_40_2_171_4.txt` (k=171, kc=142) x `CA_19_2_6_4.txt` (kd=5, c1=1) | `735a1ad955fc8f28fe86ff4cc074eeb09fa2a86c18efb84c085ed8dec61460df` |
| `CA_56_2_1453_4.txt` | 2 | 4 | 1453 | 56 | -2 (vs 58) | PCA x PCA: `CA_24_2_17_4.txt` (k=17, kc=12) x `CA_36_2_89_4.txt` (kd=77, c1=12) | `a392a251a8390790fd0429e18ce131cd91a1bb2733da66e3c18fb6ebff1fabe9` |
| `CA_57_2_1510_4.txt` | 2 | 4 | 1510 | 57 | -1 (vs 58) | PCA x PCA: `CA_24_2_17_4.txt` (k=17, kc=12) x `CA_37_2_95_4.txt` (kd=74, c1=21) | `8950a7c362568503a515c40e76dfbce1c721d445d7783a6acbd5a0e6858d6d49` |
| `CA_58_2_1573_4.txt` | 2 | 4 | 1573 | 58 | -1 (vs 59) | PCA x PCA: `CA_24_2_17_4.txt` (k=17, kc=12) x `CA_38_2_99_4.txt` (kd=77, c1=22) | `6934338af5c1c1f1e220b0240219ccf8381e4cbfa12c66cb2d6b394fed5038c3` |
| `CA_59_2_1631_4.txt` | 2 | 4 | 1631 | 59 | -1 (vs 60) | PCA x PCA: `CA_24_2_17_4.txt` (k=17, kc=12) x `CA_39_2_106_4.txt` (kd=79, c1=24) | `156a8bcba2e6a947b9d9ecf6600a3b842ae6d34a65432255e0bc048f78099991` |
| `CA_60_2_2606_4.txt` | 2 | 4 | 2606 | 60 | -1 (vs 61) | PCA x PCA: `CA_24_2_17_4.txt` (k=17, kc=12) x `CA_40_2_171_4.txt` (kd=142, c1=16) | `2473a91bf978476d8f30e17ea8913aa9ef5ffd193b2cb23dacd7336de0b2ec2f` |
| `CA_63_2_3120_4.txt` | 2 | 4 | 3120 | 63 | -1 (vs 64) | PCA x PCA: `CA_31_2_36_4.txt` (k=36, kc=29) x `CA_36_2_89_4.txt` (kd=77, c1=12) | `9789eaa35e400864a628a63d04c2f2c3a5c11b5de9eb0c8957cacd49276fa251` |
| `CA_64_2_4160_4.txt` | 2 | 4 | 4160 | 64 | -1 (vs 65) | PCA x Bose: `CA_52_2_863_4.txt` (k=863, kc=708) x `OA(16; 2, 5, 4)` | `3fa0cbe466b200165b151d767d0488bab47d55df7e594b8eb18364fd84d66835` |
| `CA_65_2_4422_4.txt` | 2 | 4 | 4422 | 65 | -1 (vs 66) | PCA x PCA: `CA_29_2_29_4.txt` (k=29, kc=19) x `CA_40_2_171_4.txt` (kd=142, c1=16) | `363fc5ce178ba214f97d36ecdaf9d45ca7be2dca1ab97178f42f47c3ce0a3094` |
| `CA_67_2_5953_4.txt` | 2 | 4 | 5953 | 67 | -1 (vs 68) | PCA x PCA: `CA_40_2_171_4.txt` (k=171, kc=142) x `CA_31_2_36_4.txt` (kd=29, c1=7) | `edd8e8b123c15116de15421a68dc8da0b085ae909d6a45b6cc6e32a44f332865` |
| `CA_68_2_7172_4.txt` | 2 | 4 | 7172 | 68 | -1 (vs 69) | PCA x PCA: `CA_24_2_17_4.txt` (k=17, kc=12) x `CA_48_2_444_4.txt` (kd=376, c1=65) | `ca57f1fe6b2d0c2356173bca3339fa525e7cd62a3858a541f8b6bb43c2b7a57b` |
| `CA_86_2_1307_5.txt` | 2 | 5 | 1307 | 86 | -1 (vs 87) | PCA x Bose: `CA_66_2_225_5.txt` (k=225, kc=182) x `OA(25; 2, 6, 5)` | `8e1480fbf0904c5a1bc2706fa7cc96dfbe91dfea820e1c527ffc3f443fd262ec` |
| `CA_98_2_2850_5.txt` | 2 | 5 | 2850 | 98 | -1 (vs 99) | PCA x Bose: `CA_78_2_486_5.txt` (k=486, kc=420) x `OA(25; 2, 6, 5)` | `040088e308774804c27888a5eaa9e39df6ed5c9164e7cb37dfda183d4379908d` |
| `CA_133_2_1536_6.txt` | 2 | 6 | 1536 | 133 | -2 (vs 135) | Cor 4.3: `CA_42_2_8_6.txt` (c=5, k=8) x `CA_97_2_192_6.txt` (c=1, k=192) | `92c569e1176f109bf3a0147a0f5997aa62cf5142a4cb73826bb4c6c4088ab3b4` |
| `CA_134_2_1616_6.txt` | 2 | 6 | 1616 | 134 | -1 (vs 135) | Cor 4.3: `CA_42_2_8_6.txt` (c=5, k=8) x `CA_98_2_202_6.txt` (c=1, k=202) | `c9b2cd15a7c83b8b8ac1b8e7f1d45997f3bc7695ade31633ddac631717e6a988` |
| `CA_135_2_1632_6.txt` | 2 | 6 | 1632 | 135 | -1 (vs 136) | Cor 4.3: `CA_42_2_8_6.txt` (c=5, k=8) x `CA_99_2_204_6.txt` (c=1, k=204) | `f48e68dda2276c3cda0aa85632342267c5c79aa3f39f5a2a30bd4e9026d623cd` |
| `CA_118_2_125_7.txt` | 2 | 7 | 125 | 118 | -1 (vs 119) | PCA x PCA: `CA_55_2_9_7.txt` (k=9, kc=8) x `CA_70_2_14_7.txt` (kd=13, c1=1) | `edc968d9bcab2f03b39a7791b10fb36bef85a1c3027ac0f583bf8c85440bd8c7` |
| `CA_119_2_135_7.txt` | 2 | 7 | 135 | 119 | -1 (vs 120) | PCA x Bose: `CA_77_2_17_7.txt` (k=17, kc=16) x `OA(49; 2, 8, 7)` | `5d0f41ee15820b97c47501e54fee45ee05770a946e1ae8e72b9a81c4bb2a88ec` |
| `CA_123_2_152_7.txt` | 2 | 7 | 152 | 123 | -3 (vs 126) | PCA x Bose: `CA_81_2_20_7.txt` (k=20, kc=12) x `OA(49; 2, 8, 7)` | `74cedfa00919e2a7cddb7d740de6b208b8a602f6aaccb71d15fa7bd569df55cb` |
| `CA_126_2_157_7.txt` | 2 | 7 | 157 | 126 | -1 (vs 127) | PCA x Bose: `CA_84_2_21_7.txt` (k=21, kc=10) x `OA(49; 2, 8, 7)` | `4fe68c409ea4bfddecc6112eb4a087e0485490bb35f1db94fb224bf9a04dbd03` |
| `CA_139_2_560_7.txt` | 2 | 7 | 560 | 139 | -3 (vs 142) | PCA x Bose: `CA_97_2_71_7.txt` (k=71, kc=63) x `OA(49; 2, 8, 7)` | `2fa8800ebc8429d86f232659b56e6754fe3e304a53d786d9494d3edb14646b17` |
| `CA_141_2_568_7.txt` | 2 | 7 | 568 | 141 | -2 (vs 143) | PCA x PCA: `CA_93_2_64_7.txt` (k=64, kc=56) x `CA_55_2_9_7.txt` (kd=8, c1=1) | `2eebbacc5e63194da75858b137ab33deecdfadf65723177506fe21fcce833901` |
| `CA_142_2_576_7.txt` | 2 | 7 | 576 | 142 | -1 (vs 143) | PCA x PCA: `CA_94_2_65_7.txt` (k=65, kc=56) x `CA_55_2_9_7.txt` (kd=8, c1=1) | `bee063358d4521ce4c197bc9f284c98ebf0fb78883985ed61cdab5307db5e6bc` |
| `CA_151_2_728_7.txt` | 2 | 7 | 728 | 151 | -1 (vs 152) | PCA x Bose: `CA_109_2_93_7.txt` (k=93, kc=77) x `OA(49; 2, 8, 7)` | `dc8d9413e27149acc36757457cbaee7556103e255fa74944c91ab615cbc6a813` |
| `CA_154_2_881_7.txt` | 2 | 7 | 881 | 154 | -5 (vs 159) | PCA x Bose: `CA_112_2_111_7.txt` (k=111, kc=104) x `OA(49; 2, 8, 7)` | `80bfb9ddb8e2a11fe33b40eeeed5e1b6b55264c904b3f205f7c076b746464c48` |
| `CA_156_2_888_7.txt` | 2 | 7 | 888 | 156 | -3 (vs 159) | PCA x PCA: `CA_93_2_64_7.txt` (k=64, kc=56) x `CA_70_2_14_7.txt` (kd=13, c1=1) | `d2857bc0d8eda887b6890773336a9b720eb705a9dd89d69795450c5752af93ee` |
| `CA_157_2_901_7.txt` | 2 | 7 | 901 | 157 | -2 (vs 159) | PCA x PCA: `CA_94_2_65_7.txt` (k=65, kc=56) x `CA_70_2_14_7.txt` (kd=13, c1=1) | `56f55018bb9063592ade2d355cf7951f2d557de3ce1a3cb8aa8494d4d9fd18b2` |
| `CA_158_2_914_7.txt` | 2 | 7 | 914 | 158 | -2 (vs 160) | PCA x PCA: `CA_95_2_66_7.txt` (k=66, kc=56) x `CA_70_2_14_7.txt` (kd=13, c1=1) | `0456367f7fe3fd1d826070c2337816aa8a98f061eb6c06df39649c72d161454d` |
| `CA_160_2_992_7.txt` | 2 | 7 | 992 | 160 | -2 (vs 162) | PCA x PCA: `CA_112_2_111_7.txt` (k=111, kc=104) x `CA_55_2_9_7.txt` (kd=8, c1=1) | `5b9edb5975fa49d6dab9cb35e6e4f04430e08614a5f6e84ae83ac3ff0e9f43c8` |
| `CA_161_2_1064_7.txt` | 2 | 7 | 1064 | 161 | -5 (vs 166) | PCA x PCA: `CA_77_2_17_7.txt` (k=17, kc=16) x `CA_91_2_63_7.txt` (kd=56, c1=7) | `607bf45585bb3782f52da223dcc29bdea02d1f866e32bcf2839de2a5a83108f8` |
| `CA_162_2_1080_7.txt` | 2 | 7 | 1080 | 162 | -4 (vs 166) | PCA x Bose: `CA_120_2_136_7.txt` (k=136, kc=128) x `OA(49; 2, 8, 7)` | `1ae5beb80c91a15ada9f2bfdcbd01ea098a70dac6c75949aee9d63ecf3ec8d52` |
| `CA_164_2_1105_7.txt` | 2 | 7 | 1105 | 164 | -2 (vs 166) | Cor 4.3: `CA_77_2_17_7.txt` (c=5, k=17) x `CA_94_2_65_7.txt` (c=2, k=65) | `7da17678c30cf09bbfec2a3b40d7c3967ff67750cc1a556691f8b1005d7e5491` |
| `CA_165_2_1204_7.txt` | 2 | 7 | 1204 | 165 | -5 (vs 170) | PCA x PCA: `CA_81_2_20_7.txt` (k=20, kc=12) x `CA_91_2_63_7.txt` (kd=56, c1=7) | `e375fd5a0b0b0c527c41f2214abad485bf298e73730657b300e8312ba3e0d54f` |
| `CA_168_2_1246_7.txt` | 2 | 7 | 1246 | 168 | -2 (vs 170) | PCA x PCA: `CA_84_2_21_7.txt` (k=21, kc=10) x `CA_91_2_63_7.txt` (kd=56, c1=7) | `0562e649fee7562b4e9a9ad017ab8c3757be74fb0f60250edf538a0845d4a9fa` |
| `CA_174_2_372_8.txt` | 2 | 8 | 372 | 174 | -2 (vs 176) | PCA x PCA: `CA_104_2_34_8.txt` (k=34, kc=32) x `CA_78_2_11_8.txt` (kd=10, c1=1) | `17f1fab19e2f799b06c6cdb93e3a406891e47530aa63b1397dbb413a1a05af50` |
| `CA_192_2_896_8.txt` | 2 | 8 | 896 | 192 | -1 (vs 193) | PCA x Bose: `CA_136_2_101_8.txt` (k=101, kc=88) x `OA(64; 2, 9, 8)` | `3cdbc395aa9e631d896d6cb2148b0c83ae733ab249576992ac5edcddf1c3a7e0` |
| `CA_204_2_1432_8.txt` | 2 | 8 | 1432 | 204 | -2 (vs 206) | PCA x PCA: `CA_120_2_80_8.txt` (k=80, kc=72) x `CA_92_2_18_8.txt` (kd=17, c1=1) | `fb2c0ba4afa5ac1cca58fd9f3605ba0f7f5edd97ac1b52c3cf7e6cc4d550f3ef` |
| `CA_205_2_1449_8.txt` | 2 | 8 | 1449 | 205 | -5 (vs 210) | PCA x PCA: `CA_121_2_81_8.txt` (k=81, kc=72) x `CA_92_2_18_8.txt` (kd=17, c1=1) | `d7804b5666090616c4dd8b752301a76a76d2c934338573b5e523a3d880d63cf4` |
| `CA_209_2_1466_8.txt` | 2 | 8 | 1466 | 209 | -4 (vs 213) | PCA x PCA: `CA_125_2_82_8.txt` (k=82, kc=72) x `CA_92_2_18_8.txt` (kd=17, c1=1) | `2414d79555c792a4678777538787a0078e3fe3a61e65093afc81ac4defe704e1` |
| `CA_210_2_1496_8.txt` | 2 | 8 | 1496 | 210 | -4 (vs 214) | PCA x PCA: `CA_98_2_19_8.txt` (k=19, kc=16) x `CA_120_2_80_8.txt` (kd=72, c1=8) | `1af9d7fe160594aae8fb1ceb5930ce1ae0488004ba9d01d008b17c7fe24ee74b` |
| `CA_213_2_1500_8.txt` | 2 | 8 | 1500 | 213 | -1 (vs 214) | PCA x PCA: `CA_129_2_84_8.txt` (k=84, kc=72) x `CA_92_2_18_8.txt` (kd=17, c1=1) | `5dd8b1ddb55c187fd2fb15b6f52db48a0804ba2cf6d92a599346108206530217` |
| `CA_214_2_1746_8.txt` | 2 | 8 | 1746 | 214 | -2 (vs 216) | PCA x PCA: `CA_144_2_160_8.txt` (k=160, kc=146) x `CA_78_2_11_8.txt` (kd=10, c1=1) | `fdffbf40d89a91a8fabfa0cd100d88935082cecc5f0670238074991533b09387` |
| `CA_240_2_1078_9.txt` | 2 | 9 | 1078 | 240 | -2 (vs 242) | PCA x PCA: `CA_105_2_13_9.txt` (k=13, kc=12) x `CA_144_2_83_9.txt` (kd=82, c1=1) | `d954f45fa4657bd8bf08d0fab8a73d93a1d6565d73620fc385e200b2f0b423de` |
| `CA_632_2_578_15.txt` | 2 | 15 | 578 | 632 | -2 (vs 634) | Cor 4.3: `CA_252_2_17_15.txt` (c=4, k=17) x `CA_394_2_34_15.txt` (c=10, k=34) | `7971f1a68dcf85f5e061df23cf402e9a6c4f15c0c427d43857d8c86f8308ebef` |
| `CA_634_2_612_15.txt` | 2 | 15 | 612 | 634 | -10 (vs 644) | Cor 4.3: `CA_255_2_18_15.txt` (c=5, k=18) x `CA_394_2_34_15.txt` (c=10, k=34) | `c02cf6cd7b800cf8a7fb58f6ea054e05290c3baea306b5c86fffd2a89cce072e` |
| `CA_640_2_577_16.txt` | 2 | 16 | 577 | 640 | -5 (vs 645) | PCA x PCA: `CA_256_2_17_16.txt` (k=17, kc=16) x `CA_400_2_34_16.txt` (kd=33, c1=1) | `044cba8e0a957b190e83e7eeaeef9be4b77609eea6f6eef6ab98451a79e7fa54` |
| `CA_669_2_605_16.txt` | 2 | 16 | 605 | 669 | -1 (vs 670) | PCA x PCA: `CA_285_2_18_16.txt` (k=18, kc=11) x `CA_400_2_34_16.txt` (kd=33, c1=1) | `3ab96b6faa863d98745ccbf943d57a08db7d3203dddde4efd51d18e6ff5aae55` |
