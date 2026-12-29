Construction: Iterative greedy column extension at fixed N followed by focused Hamming-1 tabu search (with small-gap exhaustive candidate scanning, stagnation 2-cell kicks, and triangular incremental pair-coverage updates) across 15 strength-2 covering arrays (`v = 3, 5, 7, 8, 12, 14, 16`) rooted at stored algebraic-product arrays.

Built from:
- `table/arrays/CA_27_2_436_3.txt` (made by Christopher Smolen) -> `CA_27_2_437_3.txt` (+1 column at +0 rows; beats live N=28 by -1 rows).
- `table/arrays/CA_57_2_71_5.txt` (made by Muhamat Mohamed) -> `CA_57_2_72_5.txt` (+1 column at +0 rows; beats live N=58 by -1 rows).
- `table/arrays/CA_78_2_486_5.txt` (made by Muhamat Mohamed) -> `CA_78_2_506_5.txt` (+20 columns at +0 rows; beats live N=79 by -1 rows).
- `table/arrays/CA_79_2_507_5.txt` (made by Muhamat Mohamed) -> `CA_79_2_522_5.txt` (+15 columns at +0 rows; beats live N=80 by -1 rows).
- `table/arrays/CA_94_2_1989_5.txt` (made by Muhamat Mohamed) -> `CA_94_2_2103_5.txt` (+114 columns at +0 rows; beats live N=95 by -1 rows).
- `table/arrays/CA_112_2_111_7.txt` (made by Muhamat Mohamed) -> `CA_112_2_119_7.txt` (+8 columns at +0 rows; beats live N=118 by -6 rows).
- `table/arrays/CA_115_2_112_7.txt` (made by Muhamat Mohamed) -> `CA_115_2_123_7.txt` (+11 columns at +0 rows; beats live N=119 by -4 rows).
- `table/arrays/CA_120_2_136_7.txt` (made by Muhamat Mohamed) -> `CA_120_2_151_7.txt` (+15 columns at +0 rows; beats live N=126 by -6 rows).
- `table/arrays/CA_191_2_889_8.txt` (made by Muhamat Mohamed) -> `CA_191_2_895_8.txt` (+6 columns at +0 rows; beats live N=193 by -2 rows).
- `table/arrays/CA_423_2_728_12.txt` (made by Christopher Smolen) -> `CA_423_2_762_12.txt` (+34 columns at +0 rows; beats live N=429 by -6 rows).
- `table/arrays/CA_424_2_735_12.txt` (made by Muhamat Mohamed) -> `CA_424_2_773_12.txt` (+38 columns at +0 rows; beats live N=429 by -5 rows).
- `table/arrays/CA_425_2_742_12.txt` (made by Muhamat Mohamed) -> `CA_425_2_778_12.txt` (+36 columns at +0 rows; beats live N=429 by -4 rows).
- `table/arrays/CA_431_2_798_12.txt` (made by Jack Yuan) -> `CA_431_2_822_12.txt` (+24 columns at +0 rows; beats live N=432 by -1 rows).
- `table/arrays/CA_398_2_60_14.txt` (made by Muhamat Mohamed) -> `CA_398_2_68_14.txt` (+8 columns at +0 rows; beats live N=399 by -1 rows).
- `table/arrays/CA_670_2_612_16.txt` (made by Muhamat Mohamed) -> `CA_670_2_613_16.txt` (+1 column at +0 rows; beats live N=686 by -16 rows).

Program: `programs/Wave15T2.cs`, `programs/Wave15B.cs`, and `programs/Wave15C.cs` (C# / .NET x64, deterministic per-thread seeds) and standalone exact verifier `programs/IndependentCAVerify.cs`, all included in this submission folder.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction commands

Place the root `table/arrays/*.txt` seed files in `wave15_seeds\`, `wave15b_seeds\`, and `wave15c_seeds\` and compile/run with .NET `csc` (or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave15T2.exe programs\Wave15T2.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave15B.exe programs\Wave15B.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave15C.exe programs\Wave15C.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\Wave15T2.exe
.\Wave15B.exe
.\Wave15C.exe
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and final-step deterministic seeds

| Array | t | v | k | N | Added Cols | Rows Saved | Final Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `CA_27_2_437_3.txt` | 2 | 3 | 437 | 27 | +1 | -1 | 2144700 | `9c51b1e077d7f5002146c4a4316f9b83342b0625d5e51e0ac5b315ceae9c41c2` |
| `CA_57_2_72_5.txt` | 2 | 5 | 72 | 57 | +1 | -1 | 2311196 | `407a846271e7b68601bafe109dade6d806e3839c683242590751a8b5b5bcf572` |
| `CA_78_2_506_5.txt` | 2 | 5 | 506 | 78 | +20 | -1 | 2130008 | `a251ddb8f9c04bdce911371258b26d9ad497f839dc715aaedd4575130b7ae1c3` |
| `CA_79_2_522_5.txt` | 2 | 5 | 522 | 79 | +15 | -1 | 1731768 | `4bd117e77a24ac3538c264d9026a4432fceefa399cbcb62ac1bb3248ad8a29f5` |
| `CA_94_2_2103_5.txt` | 2 | 5 | 2103 | 94 | +114 | -1 | 1905045 | `bb77d6b9653eb6dfbede41b2b165debc60dd47bbc296b1b83a7871dd3fc8acc9` |
| `CA_112_2_119_7.txt` | 2 | 7 | 119 | 112 | +8 | -6 | 2225918 | `b9dd3afd49039aac801fc296edbe89bea3aa6b999c5925937f1eb182195951ae` |
| `CA_115_2_123_7.txt` | 2 | 7 | 123 | 115 | +11 | -4 | 2027780 | `e4d1cb300bb1a8a6ef7ba4efa384657315a76f3490c7ca36e37625f4366caabc` |
| `CA_120_2_151_7.txt` | 2 | 7 | 151 | 120 | +15 | -6 | 1530876 | `bc80fc0d7e4ae47345f7d347f0f930152294d1184bfff7ecf5abdda0522d9466` |
| `CA_191_2_895_8.txt` | 2 | 8 | 895 | 191 | +6 | -2 | 1666883 | `847f43ff7fc9e372fe912cb70f23f98275781a38ed3b19d3d29ff0b30dfbc4e2` |
| `CA_423_2_762_12.txt` | 2 | 12 | 762 | 423 | +34 | -6 | 1788414 | `f46ce6f5904d0cf5cf694913319845b875b357d38c1c02da141c409a878af15b` |
| `CA_424_2_773_12.txt` | 2 | 12 | 773 | 424 | +38 | -5 | 2388344 | `72aa10881307f291d0aa1bb762a0aa4209c02fbf4058e1a3a78da4dd96086e7d` |
| `CA_425_2_778_12.txt` | 2 | 12 | 778 | 425 | +36 | -4 | 1889461 | `23ac0227ebcb87e91426dc7b5ebf657d4a7193d2d5d0d2993085744a6a8ca833` |
| `CA_431_2_822_12.txt` | 2 | 12 | 822 | 431 | +24 | -1 | 2393681 | `55dd015bb819ead455f53e2485eb10f12fdab80dde69802194663bbfc174e738` |
| `CA_398_2_68_14.txt` | 2 | 14 | 68 | 398 | +8 | -1 | 1564850 | `e1d9d0bc315dd09eddd9c0394df5ff102304a670b00793cd4b603f89699446a5` |
| `CA_670_2_613_16.txt` | 2 | 16 | 613 | 670 | +1 | -16 | 1818233 | `dc5cc4c3b82b33f58fe1c5aaf6c12693f664c842c599c762239caa482463d988` |
