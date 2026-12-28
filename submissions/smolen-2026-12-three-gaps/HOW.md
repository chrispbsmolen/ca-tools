# Three covering arrays of strength 3 to 5

CA(384; 4, 7, 4), CA(1984; 5, 11, 4) and CA(102; 3, 54, 3) equal the best sizes in the table, where no array was on file.

Construction: the first two are derived arrays, and CA(102; 3, 54, 3) is a Roux-type construction (Colbourn, Martirosyan, Tran Van Trung and Walker 2006, Theorem 3.4). Both are described below.

## CA(384; 4, 7, 4) and CA(1984; 5, 11, 4)

Take a covering array of strength t + 1. Keep the rows that hold one chosen symbol in one chosen column, and remove that column. What is left is a covering array of strength t. The symbol and the column are the ones that keep the fewest rows.

| array | starting array | symbol | column, counted from 0 |
|---|---|---|---|
| CA(384; 4, 7, 4) | CA(1536; 5, 8, 4) | 0 | 0 |
| CA(1984; 5, 11, 4) | CA(7936; 6, 12, 4) | 0 | 0 |

The table holds CA(7936; 6, 12, 4) as a certificate, `table/certificates/CPHF_2_12_4_6.txt`. The array is written out from it first.

## CA(102; 3, 54, 3)

The construction uses A = CA(54; 3, 18, 3) and B = CA(15; 2, 18, 3). The 54 columns are three blocks of 18, one block for each g in GF(3). There are three kinds of rows.

- Each row of A, repeated in all three blocks. This gives 54 rows.
- For m = 1 and 2, each row of B with m g added to every entry of block g. This gives 2 x 15 = 30 rows.
- For a = 1 and 2 and every b and c, the row with a g^2 + b g + c in every column of block g. This gives 18 rows.

54 + 30 + 18 = 102. The size rule of the table gives the same 102 at 54 columns.

## Files

Built from: `table/arrays/CA_1536_5_8_4.txt`, by Craig Vander Galien, for the 384 rows. `table/certificates/CPHF_2_12_4_6.txt`, by Christopher Smolen, for the 1984 rows. `table/arrays/CA_54_3_18_3.txt`, by Timothée Raso, and the first 18 columns of `table/arrays/CA_15_2_20_3_fd13075b.txt`, by Christopher Smolen, for the 102 rows. No array of Torres-Jimenez is an ingredient or start.

Program: `programs/rebuild.py` rebuilds the three arrays exactly. It needs only python3. The certificate is written out with two tools of the repository. From this folder, inside a copy of the repository:

    python3 programs/rebuild.py ca384 ../../table/arrays CA_384_4_7_4.txt
    cc -O3 -o cphfcheck ../../tools/cphf/cphfcheck.c
    ./cphfcheck ../../table/certificates/CPHF_2_12_4_6.txt 6 4 expand full.txt affine
    python3 ../../tools/cphf_cert.py pairs 2 4 6 4 full.txt CA_7936_6_12_4.txt
    python3 programs/rebuild.py ca1984 CA_7936_6_12_4.txt CA_1984_5_11_4.txt
    python3 programs/rebuild.py ca102 ../../table/arrays CA_102_3_54_3.txt

AI tools used: yes
