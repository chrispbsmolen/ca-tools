Construction: Depth-1 chained Roux-type doubling (`roux-1` of `tools/construction_cert.py`; Martirosyan and Colbourn 2005, Corollary 2.2: `CAN(t, 2h, v) <= CAN(t, h, v) + (v - 1) CAN(t - 1, h, v) + CAN(t - 2, h, v^2)`) producing 2 strength-4 covering-array certificates for `t = 4, v = 5`: `CA(22685; 4, 19094, 5)` (`h = 9547`, saving -951 rows vs live `N = 23636`) and `CA(23165; 4, 22500, 5)` (`h = 11250`, saving -471 rows vs live `N = 23636`).

Built from: Counted VERIFIED rows of `table/ca_table.csv`, each rebuilt from its `table/ca_frame.csv` recipe and matched by its exact canonical `array_sha256`:
- `A = CA(15995; 4, 11250, 5)` (`table/constructions/mohamed-wave20-2026-12/CA_15995_4_11250_5.cert.json`; sha256 `85e1da8a8fbf4f90bde30b2e46288da0f7b92ec6da69c127bcf126b93341e121`).
- `C1 = CA(1205; 3, 9547, 5)` (`table/certificates/CPHF_10_9547_5_3.txt`, affine expansion; sha256 `c600e2cdc2b16a4043eeca9a0a981165df63a56f98dd32a502aa61cedd2c09b5`).
- `C2 = CA(1325; 3, 17873, 5)` (`table/certificates/CPHF_11_17873_5_3.txt`, affine expansion; sha256 `84bfe4b528d563c8691cec3c1d982bdc3f465ed7d9b6bcdfad6e19c30ddddf02`).
- `E = CA(1870; 2, 17576, 25)` (`table/arrays/CA_1870_2_17576_25.txt.gz`; sha256 `f14a06a8d85ca72286671195adf0fcd3282129950dbd13f3635f1f37efc83c02`).

Who made each starting array:
- Muhamat Mohamed and Antigravity: `CA(15995; 4, 11250, 5)`
- Arhan Canli (Quantavane): `CPHF_10_9547_5_3.txt`
- Arhan Canli (Quantavane): `CPHF_11_17873_5_3.txt`
- Colbourn and Torres-Jimenez 2013 (Corollary 4.3, the direct product saving one row per constant row of either ingredient, up to v), Bose 1938 (the ingredient OA(625; 2, 26, 25)), U. Groemping (can be built with function recBoseCA of R package CAs, type CA): `CA_1870_2_17576_25.txt.gz`

Program: `tools/construction_cert.py` (`roux-1`, checked with `tools/check_constructions.py --light`); independent cross-check program `programs/RouxExpander22.cs` is included in this submission folder.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction & Verification

```bash
python3 tools/check_constructions.py submissions/mohamed-wave22-2026-12 --light
```

## Verified Certificates (2)

| Certificate | t | v | k | N | h | Rows Saved | Canonical Array SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---|
| `CA_22685_4_19094_5.cert.json` | 4 | 5 | 19094 | 22685 | 9547 | -951 | `976923f209c477c8c5b4182695b86dddb6648245270af041cc96dbc6cc261f50` |
| `CA_23165_4_22500_5.cert.json` | 4 | 5 | 22500 | 23165 | 11250 | -471 | `7df8aa52e02bccae53fc11abc2ae7edf87f41e7ab699193a46a7b77ccb56f988` |
