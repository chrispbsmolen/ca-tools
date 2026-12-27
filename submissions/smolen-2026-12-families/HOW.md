# Nine covering arrays of strength 2 to 6

CA(423; 2, 728, 12) is smaller than the best size before, 426. The other eight equal the best size in the table, where no array was on file.

Construction: eight arrays come from covering perfect hash families found by depth-first search, and CA(423; 2, 728, 12) is a product of two arrays of the table. Both are described below.

## The eight arrays from families

Each array comes from a Sherwood covering perfect hash family (Sherwood, Martirosyan and Colbourn 2006). A family is a small table with one vector over GF(v) of length t in each cell, and every vector starts with 1. In seven of them the first two rows agree in their first coordinates in every column (Colbourn and Lanus 2018), which makes more rows of the array repeat. Every row of the family gives v^t rows of the array, one for each vector u, with the entry u.c in the column with vector c. Repeated rows are written once.

| array | family rows | coordinates shared by the first two rows | family file |
|---|---|---|---|
| CA(748; 4, 20, 4) | 3 | first 2 | `CPHF_3_20_4_4.txt` |
| CA(760; 4, 21, 4) | 3 | none | `CPHF_3_21_4_4.txt` |
| CA(1125; 4, 11, 5) | 2 | first 3 | `CPHF_2_11_5_4.txt` |
| CA(4459; 4, 15, 7) | 2 | first 3 | `CPHF_2_15_7_4.txt` |
| CA(6853; 4, 31, 7) | 3 | first 3 | `CPHF_3_31_7_4.txt` |
| CA(1792; 5, 10, 4) | 2 | first 4 | `CPHF_2_10_4_5.txt` |
| CA(5625; 5, 12, 5) | 2 | first 4 | `CPHF_2_12_5_5.txt` |
| CA(1431; 6, 10, 3) | 2 | first 3 | `CPHF_2_10_3_6.txt` |

In a family file each integer is one vector, written in base v with the first coordinate first. `programs/expand.py` states how the elements of GF(4) are numbered.

The families were found by a depth-first search over candidate columns, with seed 1. The search program is not included. The families above are complete, so the arrays can be rebuilt without it.

## CA(423; 2, 728, 12)

This is the generalized direct product with disjoint constant rows (Colbourn and Torres-Jimenez 2013, Corollary 4.3). CA(144; 2, 7, 12) has 9 rows that differ pairwise in every column. CA(291; 2, 104, 12) has 9 such rows and 3 of them are used, since the two sets together can use each of the 12 symbols once. The symbols in each column are renamed so that these 12 rows become constant, and the 12 rows are removed. That leaves 144 + 291 - 9 - 3 = 423 rows on 7 x 104 = 728 columns. `programs/product.py` lists the rows used.

CA(291; 2, 104, 12) has one free cell, which is filled with 0. The submission yuan-2026-12-codex-t2-products-b uses the same kind of product with other arrays.

Built from: `table/arrays/CA_144_2_7_12.txt`, by Brendan McKay (the squares, as stored in SageMath), and `table/arrays/CA_291_2_104_12.txt`, by 김동현 (Sogang University), both for the 423 rows. The other eight arrays use no input array. No array of Torres-Jimenez is an ingredient or start.

Program: `programs/expand.py` and `programs/product.py` rebuild all nine arrays exactly. They need only python3. From this folder, inside a copy of the repository:

    python3 programs/expand.py programs/families/CPHF_3_20_4_4.txt 4 4 CA_748_4_20_4.txt
    python3 programs/expand.py programs/families/CPHF_3_21_4_4.txt 4 4 CA_760_4_21_4.txt
    python3 programs/expand.py programs/families/CPHF_2_11_5_4.txt 4 5 CA_1125_4_11_5.txt
    python3 programs/expand.py programs/families/CPHF_2_15_7_4.txt 4 7 CA_4459_4_15_7.txt
    python3 programs/expand.py programs/families/CPHF_3_31_7_4.txt 4 7 CA_6853_4_31_7.txt
    python3 programs/expand.py programs/families/CPHF_2_10_4_5.txt 5 4 CA_1792_5_10_4.txt
    python3 programs/expand.py programs/families/CPHF_2_12_5_5.txt 5 5 CA_5625_5_12_5.txt
    python3 programs/expand.py programs/families/CPHF_2_10_3_6.txt 6 3 CA_1431_6_10_3.txt
    python3 programs/product.py ../../table/arrays CA_423_2_728_12.txt

AI tools used: yes
