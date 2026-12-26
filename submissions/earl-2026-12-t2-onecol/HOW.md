# 24 strength-2 arrays, each a table array with one more column

Construction: column extension of a table array by one column, then tabu search over all entries, dropping one row after each success.

Each run starts from the array listed below with one extra column (and extra rows where needed) filled at random. The tabu search may change any entry, so the starting array need not survive as a subarray. When every pair is covered, the array is saved, the least useful row is dropped, and the search goes on.

Built from: the following arrays of this repository, by the people named.

- CA_24_2_17_4.txt: from submissions/kim-2026-12-postopt/CA_24_2_16_4.txt (김동현 (Sogang University))
- CA_56_2_62_5.txt: from submissions/bai-xundi-2026-12-postopt2/CA_55_2_61_5.txt (Christopher Smolen (the starting array CA(55; 2, 55, 5) of the table's CA(55; 2, 60, 5)), Bai XunDi (the post-optimisations))
- CA_70_2_14_7.txt: from submissions/kim-2026-12-postopt/CA_70_2_13_7.txt (김동현 (Sogang University))
- CA_77_2_17_7.txt: from submissions/batzorig-2026-12-t2/CA_77_2_16_7.txt (Lkhagvajargal Batzorig)
- CA_84_2_21_7.txt: from submissions/kim-2026-12-postopt/CA_81_2_20_7.txt (김동현 (Sogang University))
- CA_102_2_73_7.txt: from submissions/kukuiev-2026-11-wave3/CA_101_2_72_7.txt (Oleksii Kukuiev)
- CA_118_2_112_7.txt: from submissions/bai-xundi-2026-12-postopt/CA_117_2_111_7.txt (Christopher Smolen (the starting array CA(120; 2, 111, 7)), Bai XunDi (the post-optimisation))
- CA_119_2_113_7.txt: from submissions/ptaszenski-2026-12-t2-products/CA_119_2_112_7.txt (Corey Ptaszenski)
- CA_126_2_145_7.txt: from submissions/thomas-2026-12-19-pairwise/CA_126_2_144_7.txt (Ryan Thomas)
- CA_102_2_20_8.txt: from submissions/christie-stefanitsis-2026-12-t2-six/CA_98_2_19_8.txt (David Christie & Kristina Stefanitsis)
- CA_113_2_37_8.txt: from submissions/christie-stefanitsis-2026-12-t2-six/CA_110_2_36_8.txt (David Christie & Kristina Stefanitsis)
- CA_138_2_103_8.txt: from submissions/kukuiev-2026-11-t2-ext/CA_137_2_102_8.txt (Oleksii Kukuiev)
- CA_144_2_160_8.txt: from submissions/budnitz-2026-12-cliff-extensions/CA_146_2_159_8.txt (Jacob Budnitz)
- CA_134_2_31_9.txt: from submissions/christie-stefanitsis-2026-12-t2-six/CA_126_2_30_9.txt (David Christie & Kristina Stefanitsis)
- CA_141_2_33_9.txt: from submissions/budnitz-2026-12-cliff-extensions/CA_142_2_32_9.txt (Jacob Budnitz)
- CA_144_2_83_9.txt: from submissions/yu-2026-12-t2-onecol/CA_144_2_82_9.txt (Yang Yu)
- CA_171_2_110_9.txt: from submissions/yuan-2026-12-codex-t2-products-a/CA_170_2_109_9.txt (Jack Yuan)
- CA_180_2_245_9.txt: from submissions/yu-2026-12-t2-onecol/CA_180_2_244_9.txt (Yang Yu)
- CA_187_2_28_10.txt: from submissions/kim-2026-12-postopt/CA_186_2_27_10.txt (김동현 (Sogang University))
- CA_222_2_171_10.txt: from submissions/bai-xundi-2026-12-postopt/CA_220_2_170_10.txt (Alexander LaVerdi and Christopher Smolen (the starting array CA(225; 2, 170, 10)), Bai XunDi (the post-optimisation))
- CA_232_2_176_10.txt: from submissions/bai-xundi-2026-12-postopt/CA_230_2_175_10.txt (Matt Van Horn (the starting array CA(234; 2, 172, 10)), Bai XunDi (the post-optimisation))
- CA_238_2_144_11.txt: from submissions/smolen-2026-11-engine-products-2/CA_231_2_143_11.txt (Christopher Smolen)
- CA_295_2_107_12.txt: from submissions/bai-xundi-2026-12-postopt2/CA_293_2_106_12.txt (Oleksii Kukuiev (the starting array CA(297; 2, 109, 12)), Bai XunDi (the post-optimisation))
- CA_441_2_35_16.txt: from submissions/christie-stefanitsis-2026-12-t2-six/CA_400_2_34_16.txt (David Christie & Kristina Stefanitsis)

Program: programs/search.cpp in this folder.

```
g++ -O3 -march=native -static -o search programs/search.cpp
./search OUT t k v N seconds seed START_FILE
```

N is one less than the best known size at the time. First pass: 60 seconds, seed 1, four runs at once. Second pass on the arrays found: up to 420 seconds, seed 2, aiming one row lower and continuing from the state file of the first pass. The runs are limited by time, so a rerun may give a different array or need longer.

AI tools used: yes
