Construction: Greedy column extension and greedy added-row initialization followed by Nurmela-style focused Hamming-1 tabu search (with exhaustive small-gap scanning and targeted t-cell perturbation kicks on stagnation) for strength 3 (t = 3, v = 4) and strength 2 (t = 2, v = 12).

Built from:
- `table/arrays/CA_240_3_132_4.txt` (Josh Means, PR #420 / `means-2026-12-additive-maps`) — root for `CA_247_3_133_4.txt`.
- `table/arrays/CA_253_3_134_4.txt` (Abylay Dospayev, PR #426 / `dospayev-label-extensions-2026-12`, built from Josh Means's 129-column starter list and Bush OA(64; 3, 6, 4)) — root for `CA_261_3_135_4.txt`, `CA_269_3_136_4.txt`, `CA_277_3_137_4.txt`, and `CA_282_3_138_4.txt`.
- `table/arrays/CA_340_2_241_12.txt` (Bai XunDi, PR #272 / `bai-xundi-2026-12-postopt2`, built from `CA_342_2_240_12.txt` of Bai XunDi, Matt Van Horn, and Christopher Smolen) — root for `CA_342_2_243_12.txt` (two column extensions via intermediate `CA(342; 2, 242, 12)`, seed 1294119).

Program: `programs/Strength3Laser.cs`, `programs/PolishT3.cs`, `programs/FinishT3Stair.cs`, `programs/Wave5BoseT2.cs`, `programs/PolishV12.cs` (C# / .NET x64, deterministic per-thread seeds), and standalone exact verifier `programs/IndependentCAVerify.cs`, all included in this submission folder.

AI tools used: yes

## Reproduction commands

Place the three table seed arrays in the working directory and compile/run with .NET `csc` (or Mono `mcs`):

``powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:Strength3Laser.exe programs\Strength3Laser.cs
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /out:IndependentCAVerify.exe programs\IndependentCAVerify.cs
.\IndependentCAVerify.exe .
``

## Canonical SHA-256 checksums and winning deterministic seeds

| Array | t | v | k | N | Winning Seed | Canonical SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| `CA_342_2_243_12.txt` | 2 | 12 | 243 | 342 | 1187192 | `ae62a09b55ed143b5e428adfd634c9d677b8d7b8155511f23f6df9ed91b07243` |
| `CA_247_3_133_4.txt` | 3 | 4 | 133 | 247 | 807544 | `e43fad99ec667b3f0452c1d27155f44ca0fcea0aded556c5082ab41649dc7ba7` |
| `CA_261_3_135_4.txt` | 3 | 4 | 135 | 261 | 719475 | `ae60c3914c2410abb4055ea12288f4595cd4907632ad3b01a4acd901c7c76922` |
| `CA_269_3_136_4.txt` | 3 | 4 | 136 | 269 | 830559 | `1eb49ad2ecd08e33433894076704e7a1784f3bba3c69bcafcd68d57d8fa885fd` |
| `CA_277_3_137_4.txt` | 3 | 4 | 137 | 277 | 751661 | `3313913e74916d7d841ec8096b584227cc422afda0575c5d81e02bf6182ee742` |
| `CA_282_3_138_4.txt` | 3 | 4 | 138 | 282 | 752458 | `1ceaa1d04e4e9f6476f549307ff43a9d28b331be8a02a7bd3bb134ac3090c796` |
