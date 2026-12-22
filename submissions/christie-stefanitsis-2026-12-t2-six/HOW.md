# Six strength-2 covering arrays (v = 8, 9, 16)

David Christie and Kristina Stefanitsis

Construction: column extension of known arrays, then removal of rows one at a time with repair by a deterministic tabu search on single cells and pairs of cells

Built from: table/arrays/CA_400_2_32_16.txt, table/arrays/CA_104_2_32_8.txt and table/arrays/CA_88_2_16_8.txt (Giovanni Arangio), and table/arrays/CA_117_2_28_9.txt and table/arrays/CA_88_2_17_8.txt (Yang Yu, one column added to arrays of Giovanni Arangio). The line for each array is in the table below.

Program: our own C++20 search program, which is not published; the steps and settings are given below, and each array is given in full in this folder

AI tools used: yes

## Where each array came from

| Array | Table array it started from | Steps | What is left of the start |
|---|---|---|---|
| CA(400; 2, 34, 16) | CA_400_2_32_16.txt | 2 columns added at 418 rows, then rows removed down to 400 | all 400 rows, unchanged on the first 32 columns; the 2 new columns were found by the search |
| CA(110; 2, 36, 8) | CA_104_2_32_8.txt | widened to 34 columns, then to 36 at 113 rows, then rows removed down to 110 | all 104 rows, unchanged on the first 32 columns |
| CA(98; 2, 19, 8) | CA_88_2_16_8.txt | 3 columns added at 99 rows, then 1 row removed | all 88 rows, unchanged on the first 16 columns |
| CA(92; 2, 18, 8) | CA_88_2_17_8.txt | 1 column added at 93 rows (our CA_93_2_18_8.txt, submission christie-stefanitsis-t2v8-k18), then 1 row removed | 44 of its rows, on the first 17 columns |
| CA(119; 2, 29, 9) | CA_117_2_28_9.txt | 1 column added at 122 rows (our CA_122_2_29_9.txt, submission christie-stefanitsis-t2v9-k29), then rows removed down to 119 | 5 of its rows, on the first 28 columns |
| CA(126; 2, 30, 9) | CA_117_2_28_9.txt | through our CA(120; 2, 29, 9), found on the way to the 119; 1 column added at 128 rows, then rows removed down to 126 | 17 of its rows, on the first 28 columns |

## The steps

1. Adding columns. Each row of the start is kept. In every new cell the program puts the symbol that covers the most pairs not yet covered. Rows are then added greedily up to the row count being tried.
2. Removing a row. The rows are ranked by how many pairs only they cover. One of the lowest is removed. Eight searches run side by side, each from a different low-ranked row.
3. Repair. The search takes an uncovered pair and changes one cell, or two cells together, to cover it with the least new loss. Changed cells are tabu for a while, and pairs that stay uncovered gain weight. It stops when no pair is uncovered or at the time limit.
4. Steps 2 and 3 are repeated from each new array until a limit is reached. The limits were 300 s for each row count, 900 to 3600 s for the 29-column array.

No random numbers are used. The searches run in parallel and stop when the first one finishes, so a rerun can end with a different array of the same size.

Each array was checked over every pair of columns by two separate programs. Removing any single row leaves some pair uncovered.
