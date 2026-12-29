Construction: Roux-type doubling (`roux-1` of `tools/construction_cert.py`; Martirosyan and Colbourn 2005, Corollary 2.2: `CAN(t, 2h, v) <= CAN(t, h, v) + (v - 1) CAN(t - 1, h, v) + CAN(t - 2, h, v^2)`) producing 2 strength-4 covering-array certificates for `t = 4, v = 5`: `CA(15995; 4, 11250, 5)` (`h = 5625`, saving -6677 rows vs live `N = 22672`) and `CA(16615; 4, 15706, 5)` (`h = 7853`, saving -7021 rows vs live `N = 23636`).

Built from: Counted VERIFIED rows of `table/ca_table.csv`, each rebuilt from its `table/ca_frame.csv` recipe and matched by its exact canonical `array_sha256`:
- `A1 = CA(9305; 4, 5625, 5)` (made by Arhan Canli (Quantavane)) (`table/certificates/CPHF_15_5625_5_4.txt`, affine expansion; sha256 `b23f2ee35c0c2641943760977cd333289a0fe432c515eb00a0ffdad3a33556e7`).
- `A2 = CA(9925; 4, 7853, 5)` (made by Arhan Canli (Quantavane)) (`table/certificates/CPHF_16_7853_5_4.txt`, affine expansion; sha256 `4ca5a3b8e4a58b8cbf0019b76f81bb3fe0ea7c1ef04148809056ce0b322448c7`).
- `C = CA(1205; 3, 9547, 5)` (made by Arhan Canli (Quantavane)) (`table/certificates/CPHF_10_9547_5_3.txt`, affine expansion; sha256 `c600e2cdc2b16a4043eeca9a0a981165df63a56f98dd32a502aa61cedd2c09b5`).
- `E = CA(1870; 2, 17576, 25)` (made by Colbourn and Torres-Jimenez 2013 (Corollary 4.3, the direct product saving one row per constant row of either ingredient, up to v), Bose 1938 (the ingredient OA(625; 2, 26, 25)), U. Groemping (can be built with function recBoseCA of R package CAs, type CA)) (`table/arrays/CA_1870_2_17576_25.txt.gz`; sha256 `f14a06a8d85ca72286671195adf0fcd3282129950dbd13f3635f1f37efc83c02`).

Program: `tools/construction_cert.py` (`roux-1`, checked with `tools/check_constructions.py --light`); independent cross-check program `programs/RouxExpander.cs` is included in this submission folder.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction & Verification

```bash
python3 tools/check_constructions.py submissions/mohamed-wave20-2026-12 --light
```

## Verified Certificates (2)

| Certificate | t | v | k | N | h | Rows Saved | Canonical Array SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---|
| `CA_15995_4_11250_5.cert.json` | 4 | 5 | 11250 | 15995 | 5625 | -6677 | `85e1da8a8fbf4f90bde30b2e46288da0f7b92ec6da69c127bcf126b93341e121` |
| `CA_16615_4_15706_5.cert.json` | 4 | 5 | 15706 | 16615 | 7853 | -7021 | `9da1e61e94d18ec45a5b1d799f831dd5281ec1be5b58460d0c286e95be4a75e8` |
