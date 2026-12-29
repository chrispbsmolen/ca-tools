Construction: Iterative greedy column extension and minimal added-row ladder climbing followed by Nurmela-style focused Hamming-1 tabu search (with exhaustive small-gap scanning and targeted 2-cell perturbation kicks on stagnation) across strength-2 covering arrays (`v = 5, 6, 7, 8`).

Built from:
- `table/arrays/CA_66_2_224_5.txt` (made by 김동현 (Sogang University)) -> `CA_66_2_225_5.txt` (+1 column at +0 rows; 1 don't-care entry instantiated before extension).
- `table/arrays/CA_67_2_225_5.txt` (made by Jack Yuan) -> `CA_67_2_230_5.txt` (+5 columns at +0 rows).
- `table/arrays/CA_97_2_168_6.txt` (made by Corey Ptaszenski) -> `CA_97_2_192_6.txt` (+24 columns at +0 rows, improving the live table by -4 rows) and climbed sequentially through `CA_98_2_202_6.txt`, `CA_99_2_204_6.txt`, `CA_100_2_207_6.txt`, `CA_101_2_213_6.txt`, and `CA_102_2_216_6.txt`.
- `table/arrays/CA_109_2_92_7.txt` (made by Oleksii Kukuiev (the starting array CA(110; 2, 96, 7)), Bai XunDi (the post-optimisation)) -> `CA_109_2_93_7.txt` (+1 column at +0 rows).
- `table/arrays/CA_135_2_100_8.txt` (made by Oleksii Kukuiev (the starting array CA(137; 2, 102, 8)), Bai XunDi (the post-optimisation)) -> `CA_136_2_101_8.txt` (+1 column at +1 row).

Program: `programs/Wave10T2.cs` (C# / .NET x64, deterministic per-thread seeds; default, `top`, and `v6_blitz` modes) and standalone exact verifier `programs/IndependentCAVerify.cs`, both included in this submission folder.

AI tools used: yes

## Reproduction commands

Place the five table seed arrays in `wave10_seeds\` and compile/run with .NET `csc` (or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave10T2.exe programs\Wave10T2.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\Wave10T2.exe
.\Wave10T2.exe top
.\Wave10T2.exe v6_blitz
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and final-step deterministic seeds

| Array | t | v | k | N | Final Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| `CA_66_2_225_5.txt` | 2 | 5 | 225 | 66 | 1799054 | `10d1aecec41ff57aa3b56395f50b211c15fb600da2e89ba1166c510a864274a5` |
| `CA_67_2_230_5.txt` | 2 | 5 | 230 | 67 | 1198380 | `d39fca910f5be1483e3410168ff4798dd256104438f9959db2f9a06d8b6a6db1` |
| `CA_97_2_192_6.txt` | 2 | 6 | 192 | 97 | 1610005 | `cb7146ea69defa8c0857af020d40059a85677e808d73e6a1c1e7fb00d01ae26a` |
| `CA_98_2_202_6.txt` | 2 | 6 | 202 | 98 | 1311534 | `9d5ea47569219e880f3611800ac68716042d1ab6ba0a41838c51a3e43a400aad` |
| `CA_99_2_204_6.txt` | 2 | 6 | 204 | 99 | 1711904 | `e4c0f6a526fb4c6bdd13b5b4f089218ee7531d5fdde565256a90dbf6b0540d5d` |
| `CA_100_2_207_6.txt` | 2 | 6 | 207 | 100 | 1112501 | `f85c01507b4751d12bd900cc835c26b7908537ae3546295aaf2f966fbf2d60ca` |
| `CA_101_2_213_6.txt` | 2 | 6 | 213 | 101 | 2213401 | `2e3c1ed0414383f4e81f8f17a9a22b0a1b4f4a942c90c2af94e07f9b21ffc7e4` |
| `CA_102_2_216_6.txt` | 2 | 6 | 216 | 102 | 1613998 | `b8918581d4643cb353cd254edb14d68ca1dfc69a67c57794e316810ff264879e` |
| `CA_109_2_93_7.txt` | 2 | 7 | 93 | 109 | 1600833 | `a880cdb588d181eea591a9e3ea13a9f9eaf86e1763076fc2f35d03912e709867` |
| `CA_136_2_101_8.txt` | 2 | 8 | 101 | 136 | 1588745 | `4ac90e2b305b0e41550db14a4d3ee488b9ece9c38f9d957bf69bba2a62f402c5` |
