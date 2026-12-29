Construction: Iterative greedy column extension (primarily fixed-N at +0 rows, with minimal added-row steps where needed) followed by Nurmela-style focused Hamming-1 tabu search (with exhaustive small-gap scanning and targeted 2-cell perturbation kicks on stagnation) applied to 14 verified partitioned-product strength-2 covering arrays (`v = 4, 5, 7, 8, 9`).

Built from:
- `table/arrays/CA_51_2_507_4.txt` (made by Ulrike Grömping) -> `CA_51_2_512_4.txt` (+5 columns at +0 rows).
- `table/arrays/CA_52_2_826_4.txt` (made by Ulrike Grömping) -> `CA_52_2_863_4.txt` (+37 columns at +0 rows).
- `table/arrays/CA_53_2_847_4.txt` (made by Ulrike Grömping) -> `CA_53_2_892_4.txt` (+45 columns at +0 rows).
- `table/arrays/CA_54_2_876_4.txt` (made by Ulrike Grömping) -> `CA_54_2_922_4.txt` (+46 columns at +0 rows).
- `table/arrays/CA_74_2_320_5.txt` (made by Jack Yuan) -> `CA_74_2_335_5.txt` (+15 columns at +0 rows).
- `table/arrays/CA_88_2_1350_5.txt` (made by Jack Yuan) -> `CA_88_2_1474_5.txt` (+124 columns at +0 rows).
- `table/arrays/CA_133_2_505_7.txt` (made by Christopher Smolen (the starting array CA(133; 2, 497, 7) of the table's CA(136; 2, 524, 7)), Bai XunDi (the post-optimisations)) -> `CA_133_2_506_7.txt` (+1 column at +0 rows) and `CA_134_2_517_7.txt` (+12 columns at +1 row).
- `table/arrays/CA_143_2_568_7.txt` (made by Christopher Smolen (the starting array CA(143; 2, 560, 7)), Bai XunDi (the post-optimisation)) -> `CA_143_2_596_7.txt` (+28 columns at +0 rows) and `CA_144_2_598_7.txt` (+30 columns at +1 row).
- `table/arrays/CA_151_2_711_7.txt` (made by Jack Yuan) -> `CA_151_2_719_7.txt` (+8 columns at +0 rows).
- `table/arrays/CA_156_2_816_7.txt` (made by Jack Yuan) -> `CA_156_2_822_7.txt` (+6 columns at +0 rows).
- `table/arrays/CA_161_2_896_7.txt` (made by Corey Ptaszenski) -> `CA_161_2_990_7.txt` (+94 columns at +0 rows).
- `table/arrays/CA_187_2_752_8.txt` (made by Jack Yuan) -> `CA_187_2_755_8.txt` (+3 columns at +0 rows).
- `table/arrays/CA_206_2_310_9.txt` (made by Matt Van Horn) -> `CA_206_2_314_9.txt` (+4 columns at +0 rows).
- `table/arrays/CA_225_2_996_9.txt` (made by Oleksii Kukuiev (the starting array CA(229; 2, 997, 9) of the table's CA(229; 2, 1004, 9)), Bai XunDi (the post-optimisations)) -> `CA_227_2_997_9.txt` (+1 column at +2 rows).

Program: `programs/Wave7T2.cs` (C# / .NET x64, deterministic per-thread seeds; modes `batch2`, `batch3`, `batch3_top`) and standalone exact verifier `programs/IndependentCAVerify.cs`, both included in this submission folder.

AI tools used: yes

## Reproduction commands

Place the 14 table seed arrays in `wave7_seeds\` and compile/run with .NET `csc` (or Mono `mcs`):

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Wave7T2.exe programs\Wave7T2.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\Wave7T2.exe batch2
.\Wave7T2.exe batch3
.\Wave7T2.exe batch3_top
.\IndependentCAVerify.exe .
```

## Canonical SHA-256 checksums and final-step deterministic seeds

| Array | t | v | k | N | Final Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| `CA_51_2_512_4.txt` | 2 | 4 | 512 | 51 | 1418050 | `b6a30f7bb5aa619753c9373735040457f70a565c0c8804d70e7d8d289fa7a7e8` |
| `CA_52_2_863_4.txt` | 2 | 4 | 863 | 52 | 1337423 | `4b4e510c8b3ffadeb0c68bd368510f430d53346a47bab64a06e8b3b22db4b3f0` |
| `CA_53_2_892_4.txt` | 2 | 4 | 892 | 53 | 1845383 | `feb665cc2ac53887822c6f0f4178770cf5e58f74c1a2e7783e79c462fccc7387` |
| `CA_54_2_922_4.txt` | 2 | 4 | 922 | 54 | 1142743 | `ff8d902294d247164191889d6600b35ae194383ed96742e21383f93373606b9d` |
| `CA_74_2_335_5.txt` | 2 | 5 | 335 | 74 | 1916544 | `2cddea949dee4514c83a61140f122fa2cbe5aa17d90eaa1b455f21e8984111d5` |
| `CA_88_2_1474_5.txt` | 2 | 5 | 1474 | 88 | 879489 | `6978489a0d8a25dfec88d608662d2619ed837074f9fd744bb9da2211b00cce52` |
| `CA_133_2_506_7.txt` | 2 | 7 | 506 | 133 | 806327 | `90fa7418b6e70ca76fdc39b461f5e0390747d323eb5f33604f2bf095003086bd` |
| `CA_134_2_517_7.txt` | 2 | 7 | 517 | 134 | 907957 | `af00f935670fd3d40d2ed4e7e0aa7aab27282cc089f9bd2ebf4a7e2958423d40` |
| `CA_143_2_596_7.txt` | 2 | 7 | 596 | 143 | 1114650 | `f4193debc87392e11c8203a0787ed8df45e2d506efee3b707f3807405def5720` |
| `CA_144_2_598_7.txt` | 2 | 7 | 598 | 144 | 1215047 | `ca3100140b931d91cfe5f7bebe3e086dd4fe667128f0ccd790137a1e8deb65fd` |
| `CA_151_2_719_7.txt` | 2 | 7 | 719 | 151 | 945275 | `295f496cfd17c6fde5d4d9f930882c41cb9b5e13877885555ae71f8f1260d3fc` |
| `CA_156_2_822_7.txt` | 2 | 7 | 822 | 156 | 1150528 | `18c36dcd86a0724a2637f0233f5b7c62a93382e7eeb5e9ab0b4e0e9773a7d0e3` |
| `CA_161_2_990_7.txt` | 2 | 7 | 990 | 161 | 869231 | `56a5df0251786dea22b1e72f162b4e7bb6a4dacdf8b6dea2fb0a1622392a8037` |
| `CA_187_2_755_8.txt` | 2 | 8 | 755 | 187 | 1552857 | `8569d23738a53dc031f8b3c2676c99666dd6c91704b9d8203390544e4c53fa70` |
| `CA_206_2_314_9.txt` | 2 | 9 | 314 | 206 | 1033155 | `490913aaf0d387cc06138fe9586638710b2785e29e6dfbaa2f7dec643e0ce8a4` |
| `CA_227_2_997_9.txt` | 2 | 9 | 997 | 227 | 1438907 | `e3b23600201525676ffbf5ae45e37be2523eb979a6583052319035e43786caa0` |
