# Five strength-two covering arrays

Construction: Two column extensions, a transversal construction and two row deletions with tabu repair.

Built from: CA_24_2_17_4.txt, CA_71_2_15_7.txt, CA_116_2_38_8.txt and CA_140_2_32_9.txt in the [ca-tools array collection](https://github.com/chrispbsmolen/ca-tools/tree/da31eebd823aa2168d22b0d4e38ac38dc359f72b/table/arrays).

Program: The two color strings, ten blocks and two edit lists below specify all five arrays exactly. Apply them to the named inputs in their published order. No random choices are needed for reconstruction.

AI tools used: yes

Rows, columns, blocks and symbols start at **0** throughout this file. In a digit string each character denotes one symbol. In the array files, separate entries by one space and end each row with a line feed.

## 1. Two extensions over four symbols

Start with Jacob Earl's 24 × 17 array. The first step gives [26 × 18](CA_26_2_18_4.txt). Use that entire result as the input to the second step, which gives [27 × 19](CA_27_2_19_4.txt).

Append one digit to each existing row, in order, using the second field on the corresponding line. The first field gives the final row count. Then add the new rows in the order shown. The rightmost digit of each new row is its color.

```text
26  130313023001202102311120    032020122120300302  000300000332122223
27  10321032032103310133200121  3011030033002220002
```

### Why these strings work

Group the old rows by the value $c$ in the appended column. Write $g(c,j)$ for the number of symbols absent from old column $j$ in group $c$. For a fixed string the minimum number of rows to add is

$$
D=\sum_c \max_j g(c,j).
$$

One new row of color $c$ can supply at most one missing symbol per old column. Conversely, with that maximum number of rows available, distribute each column's missing symbols over distinct rows of that color, filling spare cells with zero. Old column pairs remain covered. A tabu search over the color assignments gave the two strings. Their four maxima are $(0,0,1,1)$ and $(0,0,1,0)$ respectively. This proves sufficiency for the stated assignments.

## 2. Ten blocks over seven symbols

For the [70 × 15 array](CA_70_2_15_7.txt), delete row 40 of Muhamat Mohamed's 71 × 15 array. Retain columns 0 through 11 and regroup the rows. Replace all three remaining columns.

Each line below specifies seven rows. The fields are the block number, a twelve-digit vector $d$, three strings $X,Y,Z$, and the order in which to visit the seven values of $t$. For each digit $t$ in the order string, output

$$
((d_0+t)\bmod 7,\ldots,(d_{11}+t)\bmod 7, X[t],Y[t],Z[t]).
$$

Index $X,Y,Z$ by the **value** of $t$, even when the order is permuted.

```text
0  042024012225  0000000  0641325  6340152  0154632
1  024153225123  1111111  3250641  3260451  5421306
2  065432065432  2222222  5064132  5064132  3514206
3  050263000360  3564655  1325064  0000000  6301524
4  041646145666  6465535  2506413  1111111  1430625
5  053504455514  5344464  4132506  2222222  6241350
6  026316036011  4534446  6413250  3333333  6134205
7  034401313050  3346635  2003135  4444444  0316524
8  011455504241  6643653  3514406  5555555  0631425
9  003440631305  3356345  3516642  6666666  3541260
```

### How the last three columns fit together

A transversal here is a set of seven rows that exhibits every symbol in every retained column. Each block above is a transversal by construction. For any two old columns $i,j$, the ten differences $d_j-d_i$ modulo seven include every residue. Varying $t$ therefore supplies all 49 ordered pairs. The ten starter vectors occur at original row indices 4, 57, 66, 22, 26, 65, 68, 1, 18 and 56, respectively. Within each block the order string preserves the order of rows in the source.

* **Column X.** Blocks 0, 1 and 2 take constant colors 0, 1 and 2. On the remaining 49 rows a four-color search puts each color 3 through 6 in each of the 84 old column-symbol classes and each of the seven remaining blocks. This covers all old columns against $X$.
* **Column Y.** On blocks 0 through 6 each $Y$ value picks out another transversal, meeting each block exactly once. This gives coverage against the old columns and against the first three $X$ colors. For colors 3, 4, 5 and 6 the missing $Y$ values on those blocks are respectively `023456`, `014`, `0125` and `13456`. Blocks 7 through 9 supply all of them.
* **Column Z.** Each block from 3 through 9 takes its own constant $Z$ value, so all old columns meet each $Z$ value. Every one of these blocks contains all four residual $X$ colors. Permutations of $Z$ on blocks 0, 1 and 2 cover the other $X$ colors. Blocks 3 through 6 have every $Y$ value. For $Z=4,5,6$ the missing $Y$ values on blocks 7, 8 and 9 are respectively `46`, `2` and `0`. The three permutations supply them.

## 3. Deleting and repairing one row

In both cases the search keeps a multiplicity for every ordered pair of symbols in every pair of columns. It selects a missing pair and considers changing one or two cells of a row to realize it. It scores a move by how many gaps it closes and how many unique occurrences it destroys, with a balance term and randomized tie breaking. A short tabu list discourages immediate reversals. When progress stalls the search restarts at its best array.

The lists below give the **net changes** after deletion. They suffice even without the search code. Preserve the order of the surviving rows and renumber them starting at zero. A line gives a column index followed by `row=symbol` replacements in that column. Apply all replacements to the shortened array. Unlisted cells stay unchanged.

### [115 × 38 over eight symbols](CA_115_2_38_8.txt)

Delete row 115 of K. Itsuwa's 116-row array. This leaves 52 gaps. A first repair leaves only the pair $(1,2)$ in columns $(32,37)$ missing. The second repair closes it. The passes use seeds 17807470 and 1861113720 and take 43,000 and 23,021 steps, respectively. The final array differs from the shortened input in 169 cells across 80 rows.

<details>
<summary>Show the 169 cell replacements</summary>

```text
 0  32=5 111=1
 1  67=2
 2  110=6
 3  4=3
 4  57=5
 5  67=7
 6  4=7 57=2
 8  5=1 54=4 57=3 67=4 83=0
 9  3=6 114=3
10  4=6
11  4=3
12  6=2 32=3 57=2 67=0
13  4=1 5=3 54=4 57=6 67=6 83=5
15  3=1 4=1 5=3 57=5 111=6 114=4
16  5=6
17  3=1 67=6 111=1
18  4=1
20  4=2
21  3=7 111=7
23  3=1 67=0 111=1 114=5
25  4=3 32=1 67=5 114=3
29  6=6
31  5=0 6=7
32  5=7 7=0 15=0 20=2 26=4 32=5 44=5 45=5 51=6 56=2 60=2 65=2 66=4 67=4 75=7 90=4 94=3 96=0 107=5 110=0
33  5=2 17=7 24=7 31=1 36=6 50=1 52=3 61=0 65=2 67=4 76=4 82=4 91=3 94=3 102=5 103=7 109=7 112=2
34  23=0 28=2 35=6 38=3 43=0 44=3 53=7 57=3 65=7 68=1 74=2 86=4 89=4 94=6
35  1=1 15=1 17=2 23=4 28=0 30=2 34=5 42=7 43=7 49=2 58=2 59=2 60=7 66=7 90=2 107=0 108=2 109=6
36  2=4 11=2 14=0 17=3 18=4 19=3 25=6 36=6 40=3 48=3 62=5 63=5 69=0 76=2 82=6 84=2 85=5 86=0 95=3 96=5 104=6 105=2 108=2 109=5 113=5
37  1=5 2=0 6=4 9=2 15=2 19=0 25=4 35=1 38=0 39=0 40=2 47=6 48=3 49=3 50=0 56=6 63=2 84=3 96=4 105=7 107=7
```

</details>

### [139 × 32 over nine symbols](CA_139_2_32_9.txt)

Delete row 138 of K. Itsuwa's 140-row array. The old row 139 becomes row 138. A repair with seed 2460567155 closes the 30 missing interactions in 76,238 steps. The final array differs from the shortened input in 282 cells across 88 rows.

<details>
<summary>Show the 282 cell replacements</summary>

```text
 1  42=7 121=0 124=1 130=6 132=3 134=8 138=8
 2  26=4 109=6 133=4 134=7
 3  26=2 66=8 90=6 109=2 122=5 127=7 128=8 138=1
 4  109=0 136=0
 5  16=8 42=1 103=2 121=1 132=5 133=3
 6  16=5 26=0 109=8 124=0 128=0 132=1 137=5 138=3
 7  42=6 90=0 109=7 124=0 130=6 132=6
 8  90=5 103=5 109=2 121=0 125=2 127=1 128=4 129=7 133=6 134=7 135=8 137=0
 9  16=4 26=2 66=2 128=1 135=8
10  109=8 120=8 122=5 124=4 127=4 129=1 130=5 132=7 135=4 136=7 137=6 138=0
11  42=6 124=5 125=1 136=1 138=5
12  121=0 130=6 133=4 134=5 135=8
13  124=1 130=4 136=1
14  42=3 121=5 124=4 125=0 127=7 130=5 132=0 133=3 134=6 137=5 138=7
15  16=2 26=4 42=7 90=5 109=7 124=0 125=5 128=3
16  42=7 128=4
17  42=7 66=6 109=6 121=1 122=2 125=1 127=2 130=1 134=5
18  122=4 132=6
19  16=2 26=1 42=1 103=8 109=8 122=7 125=6 127=7 128=0 130=3 134=6 137=4
20  16=1 26=3 42=3 90=7 109=0 121=6 124=4 127=2 132=0 134=3
22  26=3 42=5 90=5 136=4 137=4 138=2
24  26=8 109=1 125=7 128=3 133=2
25  42=0 66=4 103=5 122=2 125=8 137=1
26  26=2 42=7 103=0 109=0 121=1 122=4 124=0 125=7 128=4 132=1 133=0 137=5 138=2
27  9=5 11=1 12=4 14=6 20=1 21=5 22=0 23=2 25=8 26=1 42=5 46=4 48=2 49=3 51=5 56=4 57=1 58=2 66=3 80=5 83=1 87=8 95=8 100=4 108=5 110=8 111=1 113=4 115=2 116=8 117=5 124=4 129=1 130=8 137=4
28  4=1 16=5 21=3 23=5 25=2 26=4 29=5 42=5 46=7 47=1 48=7 51=6 52=5 64=2 65=3 72=3 74=2 75=8 77=1 78=8 85=7 88=3 102=5 103=1 105=1 106=2 111=1 113=5 116=8 135=2
29  36=5 41=1 71=7 73=8 74=5 78=4 80=8 81=4 87=8 88=3 100=4 117=3 118=8 120=3 131=4 137=6
30  19=2 20=0 21=2 23=7 25=0 34=1 37=6 41=8 46=5 53=2 58=6 62=4 75=7 78=4 79=7 91=8 92=2 96=4 110=4 112=6 116=5 117=6 128=7
31  3=8 5=7 10=3 21=6 25=2 40=1 46=6 62=2 78=3 91=3 105=8
```

</details>

## Attribution and data license

Xi He adapted the four inputs listed below to obtain the five arrays. The inputs and the five adaptations, including their reconstruction data, are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit the adaptation and its corresponding source. The changes are specified above.

| Output rows | Starting array and contributor | Earlier ingredient |
|---|---|---|
| 26 and 27 | [CA_24_2_17_4.txt](https://github.com/chrispbsmolen/ca-tools/blob/da31eebd823aa2168d22b0d4e38ac38dc359f72b/table/arrays/CA_24_2_17_4.txt) by Jacob Earl ([PR 409](https://github.com/chrispbsmolen/ca-tools/pull/409)) | Kim Dong-hyeon (김동현, Sogang University), 24 × 16 |
| 70 | [CA_71_2_15_7.txt](https://github.com/chrispbsmolen/ca-tools/blob/da31eebd823aa2168d22b0d4e38ac38dc359f72b/table/arrays/CA_71_2_15_7.txt) by Muhamat Mohamed ([PR 435](https://github.com/chrispbsmolen/ca-tools/pull/435)) | Jacob Earl, 70 × 14, from Kim Dong-hyeon's 70 × 13 |
| 115 | [CA_116_2_38_8.txt](https://github.com/chrispbsmolen/ca-tools/blob/da31eebd823aa2168d22b0d4e38ac38dc359f72b/table/arrays/CA_116_2_38_8.txt) by K. Itsuwa ([PR 541](https://github.com/chrispbsmolen/ca-tools/pull/541)) | Jacob Earl, 113 × 37 |
| 139 | [CA_140_2_32_9.txt](https://github.com/chrispbsmolen/ca-tools/blob/da31eebd823aa2168d22b0d4e38ac38dc359f72b/table/arrays/CA_140_2_32_9.txt) by K. Itsuwa ([PR 541](https://github.com/chrispbsmolen/ca-tools/pull/541)) | Jacob Earl, 134 × 31 |

Table compilation © 2026 Christopher Smolen, [ca-tools](https://doi.org/10.5281/zenodo.24168008), [revision da31eebd823a](https://github.com/chrispbsmolen/ca-tools/blob/da31eebd823aa2168d22b0d4e38ac38dc359f72b/table/ca_table.csv), [data license](https://github.com/chrispbsmolen/ca-tools/blob/da31eebd823aa2168d22b0d4e38ac38dc359f72b/LICENSE-DATA). The [claims](claims.csv) carry the source rows' method identifiers from the [reference list](https://github.com/chrispbsmolen/ca-tools/blob/da31eebd823aa2168d22b0d4e38ac38dc359f72b/table/references.csv). For the tabu search background see [Nurmela (2004)](https://doi.org/10.1016/S0166-218X(03)00291-9).
