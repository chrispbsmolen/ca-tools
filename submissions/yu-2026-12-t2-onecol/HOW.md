# Seven strength-2 arrays with one more column and no more rows

Construction: one column that is constant on group orbits, added to arrays developed from starter rows under the additive group of GF(v) acting on the symbols.

Each starting array has M blocks of v consecutive rows. A block is one starter row developed under the group, so every column takes each symbol exactly once within a block. The new column has the constant symbol (block number mod v) on each block. Any old column with the new column covers the pair (a, s) inside any block whose constant is s, and every s occurs because M >= v. Pairs of old columns are covered as before. So k grows by one and N does not change.

Built from: table/arrays/CA_88_2_16_8.txt, CA_104_2_32_8.txt, CA_117_2_27_9.txt, CA_144_2_81_9.txt, CA_180_2_243_9.txt, CA_400_2_32_16.txt and CA_1050_2_125_25.txt, all by Giovanni Arangio (submission arangio-additive-maps-2026-12).

Program: from the root of the ca-tools repository, in Python 3:

```python
for N, k, v in [(88,16,8),(104,32,8),(117,27,9),(144,81,9),(180,243,9),(400,32,16),(1050,125,25)]:
    rows = open(f"table/arrays/CA_{N}_2_{k}_{v}.txt").read().splitlines()
    with open(f"CA_{N}_2_{k+1}_{v}.txt", "w") as out:
        for i, r in enumerate(rows):
            out.write(f"{r} {(i // v) % v}\n")
```

AI tools used: yes
