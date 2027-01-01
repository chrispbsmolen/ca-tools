# One covering array of strength 2 with 15,626 columns, by James Sheridan

Construction: one column added to a developed array, by Yang Yu's one-column extension.

| array | size in the table before |
|---|---|
| CA(1525; 2, 15626, 25) | 1748 |

Built from: CA(1525; 2, 15625, 25) by Josh Means (submission means-2026-12-additive-full-width, https://doi.org/10.5281/zenodo.25857713). That array uses Giovanni Arangio's additive-map construction (submission arangio-additive-maps-2026-12) and Piyush Kumar's idea of taking the maps as orbits of a group (submission kumar-2026-12-t3).

Program: append to row i, counted from 0, of the starting array the symbol floor(i/25) mod 25. Nothing is random.

The starting array has 61 blocks of 25 rows. In each block every old column takes each of the 25 symbols once. The new column is constant on a block and takes each symbol on at least one block, so it is covered with every old column. The old columns are unchanged.

AI tools used: yes.

The array is at https://zenodo.org/records/25875155. `external.csv` lists it with its SHA-256.
