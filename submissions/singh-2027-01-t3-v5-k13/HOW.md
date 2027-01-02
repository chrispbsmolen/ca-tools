# CA(242; 3, 13, 5)

Construction: row deletion with simulated-annealing repair, starting from the CA(243; 3, 13, 5) of Ashish Bharti

Built from: CA_243_3_13_5.txt (table/arrays/, submission bharti-2026-12-t3-v5-k13, by Ashish Bharti)

Program: `python3 programs/rebuild.py CA_243_3_13_5.txt CA_242_3_13_5.txt` rebuilds the exact file. The search that found it is `programs/repair.c`, with the settings below.

AI tools used: yes

## The search

1. Each row of the starting array was scored by the number of triples that only it covers. The lowest score is 6. One of the rows with that score, row 197 counted from 1, was deleted.
2. The 6 uncovered triples were repaired by simulated annealing on single cells: 30% of the proposed changes try to cover an uncovered triple (a random cell is used when no suitable row is found) and 70% change a random cell. The temperature is fixed within a segment of 150 processor-seconds.
3. Seed 2 covered every triple after 164 processor-seconds, in its second segment, at temperature 0.20. Seeds 1 and 3 also reached 242 rows, after 321 and 607 processor-seconds. The array submitted is the one from seed 2.

The result differs from the starting array by the deleted row and 121 cells in 28 other rows.

Build and run (the program needs an ARM processor with NEON, and was run on an Apple M3 Pro):

    clang -O3 -mcpu=native -Wall -Wextra programs/repair.c -lm -o repair
    ./repair CA_243_3_13_5.txt 5 --drop best --seed 2 --seconds 3600 --temps 0.15,0.20,0.25,0.30 --segment 150 --out CA_242_3_13_5.txt

Segments end by processor time, so a rerun may give a different array. `programs/rebuild.py` gives the exact one.

The same kind of row deletion and repair was used for the starting array (245 to 243 rows). The programs were written and the searches run with AI assistants (Claude, Gemini, GPT).
