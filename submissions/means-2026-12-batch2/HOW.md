# 23 covering arrays from additive maps, fusion, four copies, row orbits and tabu search

Submitted by Josh Means, Independent researcher

Construction: the second batch of the submitter. Additive maps over a small field (one array), symbol fusion, four copies, the power construction, a union of row orbits under a group (one array, made from scratch), and column extension and row removal by tabu search, mostly starting from arrays of our first submission, which were merged into the table.

We do not claim a new method. The arrays come from known methods and a longer search. The credits are in the next section.

## Methods and credit

1. Additive maps. This is Giovanni Arangio's construction (submission arangio-additive-maps-2026-12). Let v = p^s and take the points of F_p^m as columns. For a set S of F_p-linear maps L from F_p^m to F_p^s, the array has the v|S| rows L(x) + c, one for each L in S and each c in F_p^s. Development under a group on the symbols goes back to Chateauneuf, Colbourn and Kreher 1999 and Meagher and Stevens 2005, and cover starters to Lobb et al. 2012. Orbits of a small group follow Piyush Kumar (submission kumar-2026-12-t3), and the one-column extension Yang Yu (submission yu-2026-12-t2-onecol). CA(1525; 2, 15625, 25) is made this way from 61 maps of F_5^6 to F_5^2, a union of orbits of a group, with no extra column; its map list is below. Its claim and the claims of the two arrays fused from it (method 2) name Giovanni Arangio (the construction) and Piyush Kumar (the idea of taking the maps as orbits of a group) in the credit with us; the group, which our program found, the maps and the arrays are ours. In this submission the one-column extension is only in the arrays that go back to CA(40; 2, 129, 4), CA(240; 3, 129, 4) and CA(1125; 2, 626, 25) of our first submission.
2. Fusion. Removing a symbol and two rows is Lemma 3.1 of Colbourn, Keri, Rivas Soriano and Schlage-Puchta, Discrete Appl. Math. 158 (2010) 1158-1180. It gives the arrays with 23 and 24 symbols from CA(1525; 2, 15625, 25), and CA(1121; 2, 626, 23) from CA(1123; 2, 626, 24) of our first submission. Fusion is also one of the earlier steps, made for our first submission, on the way to CA(888; 2, 126, 22), CA(920; 2, 128, 22), CA(942; 2, 129, 22) and CA(433; 2, 67, 15) (steps below). The three arrays with 22 symbols go back to CA(925; 2, 125, 25) of our first submission, made from 37 maps; as our first submission says, the closest published results we found for this construction are in K. Shokri, Constructing New Families of Covering Arrays Using Finite Geometry and Finite Fields, PhD thesis, University of Ottawa (2026), doi:10.20381/ruor-31663.
3. Tabu search. For the remaining arrays with t = 2 or t = 3 and v = 2, 4, 15 or 22, columns were added and rows removed, and the few missing tuples were repaired by a focused tabu search in the style of Nurmela 2004. Removing rows from a finished array and repairing it follows Nayeri, Colbourn and Konjevod 2013.
4. Four copies. CA(434; 3, 548, 4) uses Theorem 3.4 of Colbourn, Martirosyan, Tran Van Trung and Walker, Des. Codes Cryptogr. 41 (2006) 33-57, over GF(4): a CA(N1; 3, k, 4) and a CA(N2; 2, k, 4) give a CA(N1 + 3 N2 + 48; 3, 4k, 4). Here k = 137, the strength 3 array is CA(266; 3, 137, 4) of this submission and the strength 2 array is the first 137 columns of CA(40; 2, 171, 4) of our first submission, so N = 266 + 3 x 40 + 48 = 434.
5. Power construction. The 46-row array of strength 2 with 256 columns is made from two copies of a 24-row array with 16 columns, less one constant row each, by the power construction of Colbourn and Torres-Jimenez 2010. The 24-row array is CA_24_2_16_4.txt of the table (see Built from). Our claim for CA(46; 2, 256, 4) names 김동현, who made the 24-row array, in the credit with us, and credits the power construction and the four methods that this array's row in the table credits: group construction (Meagher and Stevens 2005), cover starters (Lobb et al. 2012), tabu search (Nurmela 2004) and post-optimization (Nayeri, Colbourn and Konjevod 2013).
6. Row orbits. CA(246; 3, 6, 6) is a union of row orbits under a group of order 15 that acts on the 6 columns and the 6 symbols (our program names it PGaL3_2/6+sym). Our own program osc takes random groups of this kind, splits the interactions (3 columns with 3 symbols) into orbits under the group, and chooses row orbits by a weighted set cover until every interaction is covered. Development under a group goes back to Chateauneuf, Colbourn and Kreher 1999 and Meagher and Stevens 2005.

Built from: CA_24_2_16_4.txt of the table (김동현, Sogang University, pull request 364), used only as the ingredient of CA(46; 2, 256, 4). It is copied in the program below. The other starting arrays are arrays of our first submission, which are in the table; where one is used it is named in the steps below. Nothing else comes from the table or from another submission. For CA(246; 3, 6, 6): none. It is made from scratch, with no starting array or ingredient (method 6).

## Why the additive arrays cover

Strength 2: columns x and y are covered if L(y-x) takes every value in F_p^s as L runs over S. For CA(1525; 2, 15625, 25) the 15625 columns are all the points of F_5^6 and the 61 maps have this property.

## What is sent, and what is not

Three arrays are sent in a shorter form so that each file stays under the 50 MiB limit for one file: CA(1525; 2, 13200, 25), CA(1523; 2, 13400, 24) and CA(1521; 2, 13600, 23) are the first 13200, 13400 and 13600 columns of the arrays with 15625 columns. Their sizes are below the table for the k shown. The full arrays with 15625 columns (about 56 to 59 MiB as text) can be put in a public file deposit; the program below rebuilds them. A fourth full array, CA(1519; 2, 15625, 22), is not sent: it is below the table only from k = 15123 and has no useful shorter version. Three arrays made by four copies in the same way, CA(408; 3, 532, 4), CA(413; 3, 536, 4) and CA(418; 3, 540, 4) from CA(240; 3, 133, 4), CA(245; 3, 134, 4) and CA(250; 3, 135, 4), are not sent either: the table now has CA(399; 3, 544, 4), which is smaller at every k up to 544. The program below still writes them.

All 23 arrays were checked on every set of t columns (t = 2 or 3) by two programs written by Claude, one of which reads N, k and v from the file itself.

## Sizes

"Improves" gives the columns where the array is below both the verified and cited rows of table/ca_table.csv (which already contain our first submission) and the sizes of table/derived.csv, read again on 2026-12-28 at 5:35 PM. The smaller of the two sizes there is in brackets. Where a smaller array of ours covers part of the range, only the columns that no smaller array of ours covers are listed. Two arrays are ties, not improvements: at these k the table has their sizes only from a rule of table/derived.csv, not from an array. For CA(46; 2, 256, 4), table/derived.csv gives 46 up to k = 289 by its rule PCT, "M=2 x (CAN(2,17,4)=24 - 1)", from CA(24; 2, 17, 4) in the table. For CA(1121; 2, 626, 23), it gives 1121 up to k = 626 by its rule fuse, "CAN(2,626,24)=1123 - 2x1", from our CA(1123; 2, 626, 24). We send the two as checked arrays of these sizes.

| array | improves | made by |
|---|---|---|
| CA(41; 2, 177, 4) | k = 177 (42) | tabu search |
| CA(42; 2, 184, 4) | k = 184 (43) | tabu search |
| CA(43; 2, 191, 4) | k = 191 (44) | tabu search |
| CA(46; 2, 256, 4) | tie, no improvement: table/derived.csv gives 46 up to k = 289 (rule PCT); the table rows give 47 for k = 242 to 256 | power construction |
| CA(433; 2, 67, 15) | k = 67 (434) | tabu search |
| CA(888; 2, 126, 22) | k = 43 to 126 (889) | tabu search |
| CA(920; 2, 128, 22) | k = 128 (972) | tabu search |
| CA(942; 2, 129, 22) | k = 129 (972) | tabu search |
| CA(1121; 2, 626, 23) | tie, no improvement: table/derived.csv gives 1121 up to k = 626 (rule fuse); the table rows give 1124 for k = 625 to 626 | fused |
| CA(1521; 2, 13600, 23) | k = 3386 to 13600 (1524 to 1541) | fused |
| CA(1523; 2, 13400, 24) | k = 3127 to 13400 (1536 to 1742) | fused |
| CA(1525; 2, 13200, 25) | k = 3127 to 13200 (1548 to 1748) | map list |
| CA(41; 3, 188, 2) | k = 164 to 188 (42) | tabu search |
| CA(42; 3, 204, 2) | k = 204 (43) | tabu search |
| CA(240; 3, 133, 4) | k = 133 (250) | tabu search |
| CA(245; 3, 134, 4) | k = 134 (253) | tabu search |
| CA(250; 3, 135, 4) | k = 135 (266) | tabu search |
| CA(257; 3, 136, 4) | k = 136 (273) | tabu search |
| CA(266; 3, 137, 4) | k = 137 (278) | tabu search |
| CA(272; 3, 138, 4) | k = 138 (283) | tabu search |
| CA(281; 3, 139, 4) | k = 139 (289) | tabu search |
| CA(434; 3, 548, 4) | k = 545 to 548 (439) | four copies |
| CA(246; 3, 6, 6) | k = 6 (252) | row orbits |

## Rebuilding

Program: the Python 3 program below. Saved in a folder with CA_1123_2_626_24.txt and CA_40_2_171_4.txt of our first submission and with CA_240_3_133_4.txt, CA_245_3_134_4.txt, CA_250_3_135_4.txt and CA_266_3_137_4.txt of this submission, it writes CA_1525_2_15625_25.txt, CA_1525_2_13200_25.txt, the full and shorter files of the 23 and 24 symbol arrays (CA_1521_2_15625_23.txt, CA_1521_2_13600_23.txt, CA_1523_2_15625_24.txt, CA_1523_2_13400_24.txt), CA_1121_2_626_23.txt, CA_46_2_256_4.txt and the four files made of four copies, of which only CA_434_3_548_4.txt is sent (see above). It writes lines ending in LF. We compared its output with the submitted files, and the files that are not sent with our own copies, row for row: all agree, and the files that are not identical byte for byte (some submitted files have CR LF line endings) agree after the CR is removed.

```python
import os
S1525 = "0 223156250 112750000 4883 82000000 10269 211713943 192406250 14522 136138549 9136 93461837 169037231 126525188 64247284 115467407 178647467 82147841 76297050 240925371 187755248 160453525 221074814 226906825 142750350 186756928 216426904 221373542 108261952 116741846 77541606 78591976 83802238 161827068 188433934 227634174 143348712 151780571 198977788 90171597 104567084 172038986 238903568 57369867 212972933 120428674 131105544 66269087 184743981 156943154 226135702 73173784 138466351 158893217 10757350 69273803 231985746 29833675 146266313 40512150 21435825"
def dg(a, p, n):                      # n base-p digits, least significant first
    return [a // p**i % p for i in range(n)]
def un(d, p):
    return sum(x * p**i for i, x in enumerate(d))
def build(p, s, m, S):                # additive maps: rows L(x) + c, one block of p^s rows per map
    rows = []
    for a in S:
        L = [dg(x, p, m) for x in dg(a, p**m, s)]
        y = [[sum(u * w for u, w in zip(g, dg(x, p, m))) % p for g in L] for x in range(p**m)]
        for c in range(p**s):
            cc = dg(c, p, s)
            rows.append([un([(yi[i] + cc[i]) % p for i in range(s)], p) for yi in y])
    return rows
def fuse(A, v, w):                    # symbols v-1, ..., w removed, two rows fewer each time (Lemma 3.1)
    A = [r[:] for r in A]
    for u in range(v - 1, w - 1, -1):
        a = A.pop(0)
        A = [[-1 if x == y else y if x == u else x for x, y in zip(r, a)] for r in A]
        b = [max(x, 0) for x in A.pop(0)]
        A = [[y if x < 0 else x for x, y in zip(r, b)] for r in A]
    return A
MUL = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))      # GF(4), addition is ^
def quad(A, B, k):                    # four copies, Theorem 3.4 of Colbourn, Martirosyan, Tran Van Trung, Walker
    H, C = range(4), range(k)
    R = [[r[c] for h in H for c in C] for r in A]
    R += [[r[c] ^ MUL[m][h] for h in H for c in C] for m in (1, 2, 3) for r in B]
    return R + [[u ^ MUL[m][h] ^ MUL[n][MUL[h][h]] for h in H for c in C]
                for n in (1, 2, 3) for m in H for u in H]
def without_constant_row(A, c):       # rename symbols so that row 0 is all c, then drop it
    A = [[c if x == z else z if x == c else x for x, z in zip(r, A[0])] for r in A]
    return A[1:]
def power(A):                         # CA(N; 2, k, 4) -> CA(2N-2; 2, k^2, 4), Colbourn and Torres-Jimenez 2010
    P, Q, K = without_constant_row(A, 0), without_constant_row(A, 1), range(len(A[0]))
    return [[r[a] for a in K for b in K] for r in P] + [[r[b] for a in K for b in K] for r in Q]
def read(name):
    return [list(map(int, l.split())) for l in open(name)]
def write(name, rows, k=None):
    with open(name, "w", newline="\n") as f:
        f.writelines(" ".join(map(str, r[:k])) + "\n" for r in rows)
INGREDIENT = """
0 0 1 3 0 1 1 0 0 1 0 3 2 0 1 3
0 0 2 1 3 2 1 1 2 0 1 0 2 3 3 0
1 0 2 0 1 3 2 1 1 2 0 3 1 1 3 2
1 1 2 0 2 1 3 2 2 1 2 3 0 3 1 1
2 1 1 0 2 0 1 3 2 2 1 0 1 1 0 3
3 2 1 1 2 0 0 1 1 2 2 1 0 0 1 0
1 3 0 1 1 0 0 0 0 1 2 0 2 3 0 2
0 1 3 2 1 1 0 0 1 0 1 1 1 0 3 1
2 3 3 1 1 1 2 3 3 1 1 3 3 1 1 0
3 2 3 3 1 1 1 2 2 3 1 0 0 2 2 2
2 3 0 3 3 1 1 1 1 2 3 2 3 3 0 1
1 2 3 2 3 3 1 1 3 1 2 1 1 3 2 3
1 1 0 3 0 3 3 1 0 3 1 2 1 2 1 0
1 1 1 2 3 2 3 3 3 0 3 0 3 0 1 2
3 1 1 1 0 3 2 3 1 3 0 0 2 3 2 1
3 3 1 1 1 2 3 2 1 1 3 2 1 2 3 3
2 0 2 3 0 0 0 3 3 3 2 1 3 2 3 3
3 0 0 0 3 0 2 0 3 0 3 3 0 2 2 1
2 3 0 2 0 3 2 2 2 0 0 1 0 0 0 3
0 0 3 2 2 0 3 2 3 2 0 2 2 2 0 0
0 2 0 3 2 2 2 3 0 0 2 2 0 1 3 2
3 2 2 2 3 2 0 2 0 3 0 3 3 1 0 1
2 2 3 0 0 2 3 0 0 2 3 1 2 1 2 2
0 3 2 0 2 3 0 0 2 3 3 2 3 0 2 0
"""   # CA(24; 2, 16, 4), CA_24_2_16_4.txt of the table
def run():
    # needs in this folder: CA_1123_2_626_24.txt and CA_40_2_171_4.txt (batch 1), CA_240_3_133_4.txt, CA_245_3_134_4.txt, CA_250_3_135_4.txt, CA_266_3_137_4.txt (this batch)
    A = build(5, 2, 6, [int(x) for x in S1525.split()])
    write("CA_1525_2_15625_25.txt", A)
    write("CA_1525_2_13200_25.txt", A, 13200)
    for w, k in ((24, 13400), (23, 13600)):
        F = fuse(A, 25, w)
        write("CA_%d_2_15625_%d.txt" % (len(F), w), F)
        write("CA_%d_2_%d_%d.txt" % (len(F), k, w), F, k)
    write("CA_1121_2_626_23.txt", fuse(read("CA_1123_2_626_24.txt"), 24, 23))
    write("CA_46_2_256_4.txt", power([list(map(int, l.split())) for l in INGREDIENT.split("\n") if l]))
    B = read("CA_40_2_171_4.txt")
    for N1, k in ((240, 133), (245, 134), (250, 135), (266, 137)):
        R = quad(read("CA_%d_3_%d_4.txt" % (N1, k)), B, k)
        write("CA_%d_3_%d_4.txt" % (len(R), 4 * k), R)
if __name__ == "__main__":
    run()
```

Map list of CA(1525; 2, 15625, 25), in the program as S1525 (p = 5, s = 2, m = 6). Conventions: column j is the point whose coordinates are the base-p digits of j, least significant first. A map index a is written in base p^m, least significant digit first, as f_0, f_1, ..., f_(s-1), and the base-p digits of f_i are the coefficients of coordinate i of L. The symbol for (y_0, ..., y_(s-1)) is y_0 + y_1 p + ... . The rows come in blocks of 25, one block per map in the order of the list, with c = 0, 1, ..., 24 in each block.

The other arrays (listed below) came from tabu searches that add columns and remove rows. A new run need not give the same array. For these the array file itself is the record. The starting arrays are arrays of our first submission, and these are the steps:

- CA_41_2_177_4.txt: one column added to CA(41; 2, 176, 4) of our first submission (merged into the table), then repaired.
- CA_42_2_184_4.txt: one column added to CA(42; 2, 183, 4) of our first submission (merged into the table), then repaired.
- CA_43_2_191_4.txt: one column added to CA(43; 2, 190, 4) of our first submission (merged into the table), then repaired.
- CA_433_2_67_15.txt: one row removed from CA(434; 2, 67, 15) of our first submission (merged into the table; its steps are listed there), then repaired.
- CA_888_2_126_22.txt: start CA(889; 2, 125, 22), the array that gave CA(889; 2, 126, 22) of our first submission (merged into the table; the steps from CA(925; 2, 125, 25) to it are listed there); one row removed with tabu repair, giving CA(888; 2, 125, 22); then one column added at 888 rows and repaired.
- CA_920_2_128_22.txt: start CA(905; 2, 127, 22) of our first submission; one column added with extra rows (942 rows), then rows deleted with tabu repair through 938, 931, 927, 924, 922 and 921 to 920 rows.
- CA_942_2_129_22.txt: one column added to CA(920; 2, 128, 22) of this submission, with about 22 extra rows, then repaired.
- CA_41_3_188_2.txt: start CA(42; 3, 128, 2) in the map lists of our first submission; 53 columns added one at a time at 42 rows, giving CA(42; 3, 181, 2) (the same chain gave CA(42; 3, 203, 2) of our first submission); one row removed with tabu repair, giving CA(41; 3, 181, 2); then 7 columns added one at a time at 41 rows, each repaired.
- CA_42_3_204_2.txt: one column added to CA(42; 3, 203, 2) of our first submission (merged into the table), then repaired.
- CA_240_3_133_4.txt: one column added to CA(240; 3, 132, 4) of our first submission (merged into the table), 243 rows, then rows deleted to 241 and 240.
- CA_245_3_134_4.txt: one column added to CA(240; 3, 133, 4) of this submission (247 rows), rows deleted to 245.
- CA_250_3_135_4.txt: one column added to CA(245; 3, 134, 4) (252 rows), rows deleted to 250.
- CA_257_3_136_4.txt: one column added to CA(250; 3, 135, 4) (260 rows), rows deleted to 257.
- CA_266_3_137_4.txt: one column added to CA(257; 3, 136, 4) (268 rows), rows deleted to 266.
- CA_272_3_138_4.txt: one column added to CA(266; 3, 137, 4) with 8 more rows, giving 274, then rows deleted with tabu repair to 273 and 272.
- CA_281_3_139_4.txt: one column added to CA(272; 3, 138, 4) with 9 more rows, giving 281, then repaired.

CA_246_3_6_6.txt came from a search over groups (method 6), not from a starting array. Here too the array file is the record: the program takes random groups, its seed was the clock time and was not kept, and a new run need not give the same array. In the run that gave it, 13 of 71 tries reached 246 rows, with three different groups (of orders 15, 20 and 12); the file is the first of these, from the group of order 15.

## AI tools used: yes

The programs and this text were written by Claude (Anthropic), working for the submitter. Every array was checked, on every set of t columns, by checking programs written by Claude and separate from the search. The submitter takes responsibility for the submission. The arrays are given under CC BY 4.0.

## SHA-256 of the array files

```text
c66f79de9f1584a375b2e45f1499afce2cc6eb7d288329a05620cbe55089b1ed  CA_41_2_177_4.txt
adc14cd872b434d0c209a23d973fe73daf6a8ffce8bb93a6015fcc86226745ae  CA_42_2_184_4.txt
fafcb214f23551236fa20451527892d1cf3f9a6ffc23151b7da1596beedc6da8  CA_43_2_191_4.txt
c84860f54e3597ece6ab8ccf603eaeb129c1901043237b768d61959d55c8d548  CA_46_2_256_4.txt
37754caa98635bb575a74f0cdbd47adb508441bd5ccca8d7bcc89dae002fb4a6  CA_433_2_67_15.txt
f105b4d82475725e061d9239c2853399eef8de9c0cceb22b1426de0088008988  CA_888_2_126_22.txt
3f9e4412941efeb2adcfeac58c38e4247aee51554c072c6dd8baff3a27e473b1  CA_920_2_128_22.txt
135dbe17bca2e26cefc2741c7d068a2f1f75cd9e6bbac8429180c3dcba13ac7c  CA_942_2_129_22.txt
726ce72b7fb61536be9974080f9bfabb33e10b1fed48b0ddce2c6f0713a57151  CA_1121_2_626_23.txt
9fa0e647c92713fe2d48e666331131d1d417a24aa02b48fa802d4e4f79c3c800  CA_1521_2_13600_23.txt
1fc96e9e2c77f5721d189c7773bc0d03fe33295cfb273f44af58adb1bcefae6c  CA_1523_2_13400_24.txt
e0aa088e418b63b0a504f27520019743be88c5187a9a57960603eae0c0df57d5  CA_1525_2_13200_25.txt
b99c083611aa7f93222b7cba1dc775988c9d4f2076096fe9b39a18ee2f675b24  CA_41_3_188_2.txt
29c1c70b1debf36dc934420e029bc434e5b677164ec54cac7276ac140fca685e  CA_42_3_204_2.txt
b79b3ca01650c80467df5574c4b345795cca1dad6225d73ea027d6aefc2cb878  CA_240_3_133_4.txt
f8a723a039b43c7ab8fe0a938d20969ca296691e00d49972907eec6992811a6e  CA_245_3_134_4.txt
c0cd919a93797502d5294a84efa7d6f1c0400fac63a771400b87e0c3456a58ec  CA_250_3_135_4.txt
2a8e73467f1240d6a53cbb55cab13d8f55ba4e0439a968534da2b6f82fe5f11f  CA_257_3_136_4.txt
e35cb4d4839c1800e6655406dc1ad177624b603ea2f9ca464462c4ef8bb475eb  CA_266_3_137_4.txt
028f86ea823c688ddd9a4f442a80ab54921d454e251f3f292cb3808f7be162c2  CA_272_3_138_4.txt
3fac8afb447b62d608c6925136fc56387ced91fe193f65ee53690569e1552a0a  CA_281_3_139_4.txt
5bc147f4a341a159215e5617adeae525d6e828d43a66cfa5663bcc6aa0366206  CA_434_3_548_4.txt
4e2549173b2e23174a4cd409b5974d1b2177160e09772b232d80c5c3ab08cf25  CA_246_3_6_6.txt
```
