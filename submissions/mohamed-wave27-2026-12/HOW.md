Construction: Power construction of Colbourn and Zhou 2012 (`powercz-1`, Theorem 2.2 with Lemma 2.3) using Reed-Solomon hash families over `GF(q)` (`e = 2, 3`), including forbidden-symbol width matching (`forbidden`) for non-prime-power table arrays and constant-row stripping on `q <= 19` (`t = 7, 8`), across 32 binary high-strength certificates (`t = 7, 8, 9, 10`; `v = 2`). These extend the covering-array table beyond its prior `k <= 35` frontier up to `k = 32,768` (`t = 7`), `k = 15,376` (`t = 8`), `k = 1,024` (`t = 9`), and `k = 841` (`t = 10`).

Built from: Counted VERIFIED binary covering arrays stored in `table/arrays/` (referenced by exact canonical `array_sha256`, plus 5 constant-row-stripped binary quilting files checked exhaustively by `tools/construction_cert.py`; zero Torres-Jimenez ingredients).

Who made each starting array:
- Ossama Moustafa: `CA_1159_8_19_2.txt`, `CA_1485_8_23_2.txt`, `CA_1660_8_25_2.txt`, `CA_1692_8_27_2.txt`, `CA_1740_8_28_2.txt`, `CA_1742_8_30_2.txt`, `CA_1744_8_31_2.txt`, `CA_2046_8_32_2.txt`, `CA_3256_9_22_2.txt`, `CA_3522_9_23_2.txt`, `CA_358_7_17_2.txt`, `CA_3636_9_25_2.txt`, `CA_3915_9_27_2.txt`, `CA_4346_9_29_2.txt`, `CA_4464_9_32_2.txt`, `CA_518_7_19_2.txt`, `CA_601_7_22_2.txt`, `CA_665_7_23_2.txt`, `CA_688_7_25_2.txt`, `CA_704_7_32_2.txt`, `CA_736_8_16_2.txt`, `CA_768_8_17_2.txt`, `CA_7920_10_25_2.txt`, `CA_8931_10_27_2.txt`, `CA_9717_10_29_2.txt`
- Yang Yu: `CA_256_7_16_2.txt`

Program: `programs/wave27_build_t7_t10.py` (included in this submission folder), verified with `tools/construction_cert.py` and `tools/check_constructions.py --light`.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction & Verification

```bash
python3 tools/check_constructions.py submissions/mohamed-wave27-2026-12 --light
```

## Verified Certificates (32)

| Certificate | t | v | k | N | Family | Canonical Array SHA-256 |
|---|---:|---:|---:|---:|---|---|
| `CA_3304_7_256_2.cert.json` | 7 | 2 | 256 | 3304 | RS(GF(16), e=2, M=13) with 2 constant rows stripped on 12 blocks | `4af972233581fedcbca3b3f09817e785a9d93809c0acfb0b4925dd5d05177022` |
| `CA_4630_7_289_2.cert.json` | 7 | 2 | 289 | 4630 | RS(GF(17), e=2, M=13) with 2 constant rows stripped on 12 blocks | `6b3c4962bdc4fb0e3e98e333f64a0da309329b14b89fdb99d1762e9ba0651f87` |
| `CA_6710_7_361_2.cert.json` | 7 | 2 | 361 | 6710 | RS(GF(19), e=2, M=13) with 2 constant rows stripped on 12 blocks | `5913804e94cb6e54b3879eb9601a979368cfa1e0d71d5b3d4f07ab2a8e095449` |
| `CA_8645_7_529_2.cert.json` | 7 | 2 | 529 | 8645 | RS(GF(23), e=2, M=13) pure table | `abeec5675c6a134c3058595ae61553b135cb53fd1abcec8c53c6b458ad4d7bb9` |
| `CA_8944_7_625_2.cert.json` | 7 | 2 | 625 | 8944 | RS(GF(25), e=2, M=13) pure table | `21c0da2cbad475d6c8bd2af284740d08dcd80ed9c14bd3aa39dffc5da48b6155` |
| `CA_9152_7_1024_2.cert.json` | 7 | 2 | 1024 | 9152 | RS(GF(32), e=2, M=13) pure table | `b8031713a92a791b436ee7411b527b01e982cc1abe3ad648b8c211e475d67632` |
| `CA_15025_7_1222_2.cert.json` | 7 | 2 | 1222 | 15025 | RS(GF(25), e=3, M=25, forbidden=[0, 1, 2]) pure table | `071f11b17e68285b640797b6ebcca42212111679976ef7b278d95bbc67b810e0` |
| `CA_16625_7_3323_2.cert.json` | 7 | 2 | 3323 | 16625 | RS(GF(25), e=3, M=25, forbidden=[0, 1]) pure table | `0624a0c9f1d2521af18b0c845d23d60955689a4f70f87560279579e56027f64c` |
| `CA_17200_7_15625_2.cert.json` | 7 | 2 | 15625 | 17200 | RS(GF(25), e=3, M=25) pure table | `1b9d3aa8c0eedac823bd55c3d1a64aadfc04b71f4e00e3194e8f28cd33ce66f6` |
| `CA_17600_7_32768_2.cert.json` | 7 | 2 | 32768 | 17600 | RS(GF(32), e=3, M=25) pure table | `2d9263b5e01b3ed6304ea68d2ec6add272aa0d3c6c05e533e676d9faa1a8e2a6` |
| `CA_12480_8_256_2.cert.json` | 8 | 2 | 256 | 12480 | RS(GF(16), e=2, M=17) with 2 constant rows stripped on 16 blocks | `a384b511f52f49e3358de05d2611f4506c8a629c9b851afb4d7f1f116868d653` |
| `CA_13040_8_289_2.cert.json` | 8 | 2 | 289 | 13040 | RS(GF(17), e=2, M=17) with 1 constant rows stripped on 16 blocks | `b794d7ff6a56e50ac40decd5df65503dd58f7dacfb05f66caa08d23fc15422f5` |
| `CA_19703_8_361_2.cert.json` | 8 | 2 | 361 | 19703 | RS(GF(19), e=2, M=17) pure table | `1f21d6b8f8876621eb3c8b28bed3b5cbbc2fa4130dd7538094e50c5a75172b5e` |
| `CA_25245_8_529_2.cert.json` | 8 | 2 | 529 | 25245 | RS(GF(23), e=2, M=17) pure table | `5b4dc92f53c34749e7a09a19272c1908e66f1cdf6047cdb0fd65e69a99c05cff` |
| `CA_28220_8_625_2.cert.json` | 8 | 2 | 625 | 28220 | RS(GF(25), e=2, M=17) pure table | `08a146d37e9858db20aed2bef6dec0e9f459ffde8a96cf90c441d51ae9aff5a8` |
| `CA_28764_8_729_2.cert.json` | 8 | 2 | 729 | 28764 | RS(GF(27), e=2, M=17) pure table | `da752d1fcf7a7ce2247d92a4c7b501b68c92236ff85a239e54956a61c6079236` |
| `CA_29648_8_961_2.cert.json` | 8 | 2 | 961 | 29648 | RS(GF(31), e=2, M=17) pure table | `020a3b9dff143f249c5e0221f7c1d003095dd239182df08746ef394b3ad450ec` |
| `CA_34782_8_1024_2.cert.json` | 8 | 2 | 1024 | 34782 | RS(GF(32), e=2, M=17) pure table | `f5dfde7aa80b0e630d09a341f55ff04fea4d8706f71aa8e38b9f7f47d87646f8` |
| `CA_54780_8_1200_2.cert.json` | 8 | 2 | 1200 | 54780 | RS(GF(32), e=3, M=33, forbidden=[0, 1, 2, 3, 4, 5, 6]) pure table | `8ecf017e65e56e0f88f3767871234835e433532b23416097c5e4115d42d8837e` |
| `CA_55836_8_1296_2.cert.json` | 8 | 2 | 1296 | 55836 | RS(GF(32), e=3, M=33, forbidden=[0, 1, 2, 3, 4]) pure table | `a094e44dacc370f90c6a443dcd6efc507b7285d51de81dfad6d14b5628f3abfb` |
| `CA_57420_8_3136_2.cert.json` | 8 | 2 | 3136 | 57420 | RS(GF(32), e=3, M=33, forbidden=[0, 1, 2, 3]) pure table | `3c392e71030653111eeb4400bbad7de70e42a6ceabdf9efb6729243275fdcd37` |
| `CA_57486_8_7200_2.cert.json` | 8 | 2 | 7200 | 57486 | RS(GF(32), e=3, M=33, forbidden=[0, 1]) pure table | `10db44c6b0e32804ddc323836cbf1540c9273eeb69e9f408e6e087761eb611ab` |
| `CA_57552_8_15376_2.cert.json` | 8 | 2 | 15376 | 57552 | RS(GF(32), e=3, M=33, forbidden=[0]) pure table | `4cec6c8642ac240745aad3975ea2eb9f73649a65324a80fe10ff539ff4d3981b` |
| `CA_68376_9_66_2.cert.json` | 9 | 2 | 66 | 68376 | RS(GF(23), e=2, M=21, forbidden=[0]) pure table | `a10c47428817b4b00108b31ad6fbec986621cbc9447905fe123e222e270a275f` |
| `CA_73962_9_529_2.cert.json` | 9 | 2 | 529 | 73962 | RS(GF(23), e=2, M=21) pure table | `9e5d82e21911c6edb5a563c2782fe056da5e18028688256debc520180dd5e28d` |
| `CA_76356_9_625_2.cert.json` | 9 | 2 | 625 | 76356 | RS(GF(25), e=2, M=21) pure table | `74906a98abfd626804bbbdebec3bdb1da2033e641e4170db36bc15e07edcba1c` |
| `CA_82215_9_729_2.cert.json` | 9 | 2 | 729 | 82215 | RS(GF(27), e=2, M=21) pure table | `49dae4e2392e49e06b2e153022abd796abaaeaed14e9f20c6ff6955c91c02288` |
| `CA_91266_9_841_2.cert.json` | 9 | 2 | 841 | 91266 | RS(GF(29), e=2, M=21) pure table | `b4b37d6e6ff837fa5456581256794a583b6863b614ff6bc700f937f5913dd30d` |
| `CA_93744_9_1024_2.cert.json` | 9 | 2 | 1024 | 93744 | RS(GF(32), e=2, M=21) pure table | `edf7be01ade710d4b67d498f5a73cd438efe582047dad35c7c478a450787b690` |
| `CA_205920_10_625_2.cert.json` | 10 | 2 | 625 | 205920 | RS(GF(25), e=2, M=26) pure table | `f947e0ec1a3c903387a4bbb7044ce941a48236aa0e97cf28eeccf7eaaf500547` |
| `CA_232206_10_729_2.cert.json` | 10 | 2 | 729 | 232206 | RS(GF(27), e=2, M=26) pure table | `61dfde36ef7c2bc69ea28fd9c1280857e3b0963080bb4111a81c651a42b6fae2` |
| `CA_252642_10_841_2.cert.json` | 10 | 2 | 841 | 252642 | RS(GF(29), e=2, M=26) pure table | `d14fbe57ea8200d3e6a2a15a544795344fa2757ba5bc59771dd67c3b4c5aba6d` |
