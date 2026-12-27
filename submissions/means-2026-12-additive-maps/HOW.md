# 42 covering arrays from additive maps, with fusion and tabu search

Submitted by Josh Means, Independent researcher

Construction: additive maps over a small field with the maps chosen as orbits of random groups, then symbol fusion, column extension and row removal by tabu search

We do not claim a new method. The arrays come from known methods and a longer search. The credits are in the next section.

## Methods and credit

1. Additive maps. This is Giovanni Arangio's construction (submission arangio-additive-maps-2026-12). Let v = p^s and take the points of F_p^m as columns. For a set S of F_p-linear maps L from F_p^m to F_p^s, the array has the v|S| rows L(x) + c, one for each L in S and each c in F_p^s. Development under a group on the symbols goes back to Chateauneuf, Colbourn and Kreher 1999 and Meagher and Stevens 2005, and cover starters to Lobb et al. 2012.
2. Orbits. S is a union of orbits of a small group. Piyush Kumar restricted the maps to orbits of a multiplicative subgroup of the field (submission kumar-2026-12-t3) and traces the structure to Chateauneuf, Colbourn and Kreher 1999. Here the group is a random subgroup of GL(m,p) x GL(s,p), so it can move columns and symbols at the same time. The orbits are chosen by a local search for weighted set cover.
3. One more column. A column that is constant on the v rows of each map, and takes every symbol, extends an array of strength 2 by one column. This is Yang Yu's extension (submission yu-2026-12-t2-onecol, pull request 311). The arrays with 3126, 2188, 730, 626 and 126 columns and v = 25 or 9 use it. At strength 3 the same kind of column is part of the search (CA(180; 3, 66, 4) and CA(896; 3, 17, 8)). For CA(292; 3, 262, 4) and CA(388; 3, 518, 4) six such columns were added to finished sets of maps: the six symbols of the maps contain an orthogonal array OA(64; 3, 6, 4), so every triple of these columns is covered, and a local search assigned its rows to the maps.
4. Fusion. Removing a symbol and two rows is Lemma 3.1 of Colbourn, Keri, Rivas Soriano and Schlage-Puchta, Discrete Appl. Math. 158 (2010) 1158-1180. It gives the wide arrays with v = 21 to 24 from the ones with v = 25, and it is one of the steps for the smaller arrays with v = 15 and v = 21 to 24.
5. Tabu search. For the remaining arrays, columns were added and rows removed one at a time, and the few missing tuples were repaired by a focused tabu search in the style of Nurmela 2004. Removing rows from a finished array and repairing it follows Nayeri, Colbourn and Konjevod 2013.
6. Four copies. CA(408; 3, 528, 4) and CA(478; 3, 1024, 4) use Theorem 3.4 of Colbourn, Martirosyan, Tran Van Trung and Walker, Des. Codes Cryptogr. 41 (2006) 33-57, over GF(4): a CA(N1; 3, k, 4) and a CA(N2; 2, k, 4) give a CA(N1 + 3 N2 + 48; 3, 4k, 4). The 46-row array of strength 2 with 256 columns is made from two copies of a 24-row array with 16 columns, less one constant row each, by the power construction of Colbourn and Torres-Jimenez 2010.

Built from: CA_24_2_16_4.txt of the table (김동현, Sogang University, pull request 364), used only as an ingredient of CA(478; 3, 1024, 4). It is copied in the lists below. Nothing else comes from the table or from another submission; every other starting array is in the map lists below.

## Why the additive arrays cover

Strength 2: columns x and y are covered if L(y-x) takes every value in F_p^s as L runs over S.

Strength 3: columns x, y, z that are not on a line have independent differences y-x and z-x, and they are covered if (L(y-x), L(z-x)) takes all v^2 values. For p = 2 no three points are on a line. For CA(1089; 3, 12, 9), over F_3^4, the 12 columns are points with no three on a line, and they are listed. A column that is constant on the rows of each map is covered with x and y if, for each of its symbols, L(y-x) takes every value over the maps with that symbol. If there are several such columns, every pair, or every triple, of their symbols must also occur.

## The arrays with v = 25

CA(925; 2, 126, 25) comes from 37 maps. Seen as 37 rows and 125 columns over the additive group of GF(25), they form a difference covering array. The closest published results we found are in K. Shokri, Constructing New Families of Covering Arrays Using Finite Geometry and Finite Fields, PhD thesis, University of Ottawa (2026), doi:10.20381/ruor-31663. Theorem 5.1.14 has the same 37 rows for q = 25, but with 26 columns. Theorem 5.1.13 needs 49 rows for more than 25 columns. We found no published construction with at most 925 rows for 39 to 126 columns. Arangio's array has 42 maps, for 1050 rows.

CA(1125; 2, 626, 25) comes from 45 maps on F_5^4 and CA(1325; 2, 3126, 25) from 53 maps on F_5^5, both in the same way. The table sizes they are compared with come mostly from product constructions.

Our literature search was short: the table and its derived sizes, the open pull requests, the thesis above and a web search. If one of these sizes is already known, please tell us and we will correct the credit.

## What follows from other rows

The wide arrays with v = 21 to 24 follow from the v = 25 arrays by fusion, a rule that table/derived.csv already applies. They are included as checked arrays, not as separate discoveries. More sizes follow in the same way and are not included. One example: the product rule gives CA(1925; 2, 78150, 25) from CA(1325; 2, 3126, 25). The two arrays made of four copies follow from other rows as well.

Newest work we know of: pull request 403 (Piyush Kumar) has CA(304; 3, 276, 4) and CA(344; 3, 286, 4). It was merged on 2026-12-26 at 18:05 UTC, but the table files did not show it yet when these sizes were read. We counted its arrays as part of the table by hand. Every array here is still smaller.

## Sizes

"Improves" gives the columns where the array is below both the verified and cited rows of table/ca_table.csv and the lines of table/derived.csv, read on 2026-12-26 at 11:15 AM (US Mountain time), with the arrays of pull request 403 added. The size there is in brackets.

| array | improves | made by |
|---|---|---|
| CA(40; 2, 171, 4) | k = 134 to 139 (41); k = 140 to 148 (42); k = 149 to 170 (43); k = 171 (44) | tabu search |
| CA(41; 2, 176, 4) | k = 140 to 148 (42); k = 149 to 170 (43); k = 171 to 176 (44) | tabu search |
| CA(42; 2, 183, 4) | k = 149 to 170 (43); k = 171 to 183 (44) | tabu search |
| CA(43; 2, 190, 4) | k = 171 to 190 (44) | tabu search |
| CA(207; 2, 730, 9) | k = 311 to 378 (213); k = 379 to 730 (216) | map list |
| CA(243; 2, 2188, 9) | k = 1093 to 1300 (249); k = 1301 to 1307 (250); k = 1308 to 1317 (251); k = 1318 to 2187 (252); k = 2188 (259) | map list |
| CA(426; 2, 66, 15) | k = 38 (428); k = 39 (438); k = 40 (446); k = 41 to 66 (450) | tabu search |
| CA(434; 2, 67, 15) | k = 39 (438); k = 40 (446); k = 41 to 67 (450) | tabu search |
| CA(443; 2, 68, 15) | k = 40 (446); k = 41 to 68 (450) | tabu search |
| CA(448; 2, 67, 16) | k = 37 to 38 (466); k = 39 (478); k = 40 (483); k = 41 to 45 (490); k = 46 to 67 (496) | tabu search |
| CA(465; 2, 68, 16) | k = 37 to 38 (466); k = 39 (478); k = 40 (483); k = 41 to 45 (490); k = 46 to 68 (496) | tabu search |
| CA(482; 2, 69, 16) | k = 40 (483); k = 41 to 45 (490); k = 46 to 69 (496) | tabu search |
| CA(868; 2, 126, 21) | k = 56 (875); k = 57 (889); k = 58 to 126 (902) | tabu search |
| CA(881; 2, 127, 21) | k = 57 (889); k = 58 to 127 (902) | tabu search |
| CA(1317; 2, 3126, 21) | k = 1089 to 3126 (12 steps, table 1321 at k = 1089 up to 1363 at k = 3126) | fused |
| CA(889; 2, 126, 22) | k = 43 to 126 (11 steps, table 904 at k = 43 up to 972 at k = 126) | tabu search |
| CA(905; 2, 127, 22) | k = 44 to 127 (10 steps, table 925 at k = 44 up to 972 at k = 127) | tabu search |
| CA(1319; 2, 3126, 22) | k = 991 to 3126 (47 steps, table 1329 at k = 991 up to 1456 at k = 3126) | fused |
| CA(904; 2, 126, 23) | k = 41 to 126 (14 steps, table 921 at k = 41 up to 1035 at k = 126) | tabu search |
| CA(1321; 2, 3126, 23) | k = 897 to 3126 (49 steps, table 1322 at k = 897 up to 1541 at k = 3126) | fused |
| CA(917; 2, 126, 24) | k = 40 to 126 (8 steps, table 951 at k = 40 up to 1048 at k = 126) | tabu search |
| CA(1123; 2, 626, 24) | k = 127 to 626 (13 steps, table 1152 at k = 127 up to 1198 at k = 626) | fused |
| CA(1323; 2, 3126, 24) | k = 838 to 3126 (72 steps, table 1340 at k = 838 up to 1667 at k = 3126) | fused |
| CA(925; 2, 126, 25) | k = 39 (967); k = 40 (970); k = 41 to 126 (1050) | map list |
| CA(1125; 2, 626, 25) | k = 127 to 626 (1225) | map list |
| CA(1325; 2, 3126, 25) | k = 755 to 3126 (32 steps, table 1326 at k = 755 up to 1673 at k = 3126) | map list |
| CA(42; 3, 203, 2) | k = 181 to 203 (43) | tabu search |
| CA(180; 3, 66, 4) | k = 40 to 66 (184) | map list |
| CA(190; 3, 67, 4) | k = 67 (204) | tabu search |
| CA(202; 3, 68, 4) | k = 67 (204); k = 68 (213) | tabu search |
| CA(212; 3, 69, 4) | k = 68 (213); k = 69 (224) | tabu search |
| CA(221; 3, 70, 4) | k = 69 (224); k = 70 (231) | tabu search |
| CA(226; 3, 71, 4) | k = 70 (231); k = 71 (232) | tabu search |
| CA(240; 3, 132, 4) | k = 87 (246); k = 88 to 98 (253); k = 99 to 132 (260) | tabu search |
| CA(292; 3, 262, 4) | k = 153 to 154 (298); k = 155 to 262 (304) | map list |
| CA(388; 3, 518, 4) | k = 344 to 518 (16 steps, table 390 at k = 344 up to 428 at k = 518) | map list |
| CA(408; 3, 528, 4) | k = 401 to 528 (9 steps, table 412 at k = 401 up to 428 at k = 528) | four copies |
| CA(478; 3, 1024, 4) | k = 828 to 837 (481); k = 838 to 922 (484); k = 923 to 948 (487); k = 949 to 1024 (490) | four copies |
| CA(784; 3, 16, 8) | k = 11 (803); k = 12 to 16 (848) | map list |
| CA(896; 3, 17, 8) | k = 17 (904) | map list |
| CA(1008; 3, 32, 8) | k = 19 to 32 (1016) | map list |
| CA(1089; 3, 12, 9) | k = 12 (1183) | map list |

## Rebuilding

Program: the Python 3 program below. Saved next to this HOW.md and run without arguments, it writes the 12 files made from a map list, the 5 fused files and the 2 files made of four copies, row for row as submitted. The files made of four copies read CA_240_3_132_4.txt and CA_40_2_171_4.txt from the same folder.

```python
import itertools, re
def dg(a, p, n):                      # n base-p digits, least significant first
    return [a // p**i % p for i in range(n)]
def un(d, p):
    return sum(x * p**i for i, x in enumerate(d))
def build(p, s, m, order, S, points=None):
    points = points or range(p**m)
    rows = []
    for item in S.split():
        a, *label = map(int, item.split(":"))
        L = [dg(x, p, m) for x in dg(a, p**m, s)]
        y = [[sum(u * w for u, w in zip(g, dg(x, p, m))) % p for g in L] for x in points]
        for c in range(p**s):
            cc = dg(c, p, s)
            rows.append([un([(yi[i] + cc[i]) % p for i in range(s)], p) for yi in y] + label)
    return sorted(rows) if order == "sorted" else rows
def fuse(A, v, w):                    # symbols v-1, ..., w removed, two rows fewer each time
    A = [r[:] for r in A]
    for u in range(v - 1, w - 1, -1):
        a = A.pop(0)
        A = [[-1 if x == y else y if x == u else x for x, y in zip(r, a)] for r in A]
        b = [max(x, 0) for x in A.pop(0)]
        A = [[y if x < 0 else x for x, y in zip(r, b)] for r in A]
    return A
def fuse_and_extend(B, v, w):         # B has a last column that is constant on blocks of v rows
    F = fuse([r[:-1] for r in B], v, w)
    return [r + [max(0, (i + 2 * (v - w)) // v - 1) % w] for i, r in enumerate(F)]
MUL = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))      # GF(4), addition is ^
def without_constant_row(A, c):       # rename symbols so that row 0 is all c, then drop it
    A = [[c if x == z else z if x == c else x for x, z in zip(r, A[0])] for r in A]
    return A[1:]
def power(A):                         # CA(N; 2, k, 4) -> CA(2N-2; 2, k^2, 4)
    P, Q, K = without_constant_row(A, 0), without_constant_row(A, 1), range(len(A[0]))
    return [[r[a] for a in K for b in K] for r in P] + [[r[b] for a in K for b in K] for r in Q]
def quad(A, B, k):                    # column c of copy h
    H, C = range(4), range(k)
    R = [[r[c] for h in H for c in C] for r in A]
    R += [[r[c] ^ MUL[m][h] for h in H for c in C] for m in (1, 2, 3) for r in B]
    return R + [[u ^ MUL[m][h] ^ MUL[n][MUL[h][h]] for h in H for c in C]
                for n in (1, 2, 3) for m in H for u in H]
def read(name):                       # an array file of this folder
    return [list(map(int, l.split())) for l in open(name)]
def run(how):                         # rebuilds the files from the lists at the end of HOW.md
    lists = how.split("\n## Map lists\n")[1]
    done, later = {}, []
    for name, body in re.findall(r"\[([^\]]+)\]\n([^\[`]+)", lists):
        if body.startswith(("fuse ", "quad ")):
            later.append((name, body.split()))
            continue
        if body.startswith("rows"):
            done[name] = [list(map(int, l.split())) for l in body.strip().split("\n")[1:]]
            continue
        head, S = body.split("S = ")
        h = dict(x.split("=") for x in head.split())
        pts = [int(x) for x in h["points"].split(",")] if "points" in h else None
        done[name] = build(int(h["p"]), int(h["s"]), int(h["m"]), h["order"], S, pts)
    for name, cmd in later:
        if cmd[0] == "quad":
            A = done[cmd[1]] if cmd[1] in done else read(cmd[1])
            B = power(done["ingredient " + cmd[3]]) if cmd[2] == "power" else read(cmd[2])
            done[name] = quad(A, B, int(cmd[-1]))
        else:
            v, w = (int(x[:-4].split("_")[4]) for x in (cmd[1], name))
            done[name] = fuse_and_extend(done[cmd[1]], v, w)
    for name, rows in done.items():
        if name.endswith(".txt"):
            with open(name, "w", newline="\n") as f:
                f.writelines(" ".join(map(str, r)) + "\n" for r in rows)
if __name__ == "__main__":
    run(open("HOW.md", encoding="utf-8").read())
```

Conventions: column j is the point whose coordinates are the base-p digits of j, least significant first, unless "points" lists other points. A map index a is written in base p^m, least significant digit first, as f_0, f_1, ..., f_(s-1), and the base-p digits of f_i are the coefficients of coordinate i of L. The symbol for (y_0, ..., y_(s-1)) is y_0 + y_1 p + ... . An entry a:b is the map a with the symbol b in the last column, and further numbers are further such columns. "order=sorted" means that the finished rows are sorted.

The other 23 files came from tabu searches on several threads that were not seeded, so a new run gives different arrays of about the same size. For these the array file itself is the record. The starting arrays are in the map lists, marked "start", and these are the steps:

- CA_40_2_171_4.txt: start CA(40; 2, 129, 4); add 42 columns, one at a time, at 40 rows -> CA(40; 2, 171, 4).
- CA_41_2_176_4.txt: start CA(40; 2, 129, 4); add 42 columns, one at a time, at 40 rows -> CA(40; 2, 171, 4); add a random row and 5 columns -> CA(41; 2, 176, 4).
- CA_42_2_183_4.txt: start CA(40; 2, 129, 4); add 42 columns, one at a time, at 40 rows -> CA(40; 2, 171, 4); add a random row and 5 columns -> CA(41; 2, 176, 4); add a random row and 7 columns -> CA(42; 2, 183, 4).
- CA_43_2_190_4.txt: start CA(40; 2, 129, 4); add 42 columns, one at a time, at 40 rows -> CA(40; 2, 171, 4); add a random row and 5 columns -> CA(41; 2, 176, 4); add a random row and 7 columns -> CA(42; 2, 183, 4); add a random row and 7 columns -> CA(43; 2, 190, 4).
- CA_426_2_66_15.txt: start CA(448; 2, 64, 16); add a column -> CA(448; 2, 65, 16); fuse 1 symbol -> CA(446; 2, 65, 15); remove rows -> CA(426; 2, 65, 15); add a column -> CA(426; 2, 66, 15).
- CA_434_2_67_15.txt: start CA(448; 2, 64, 16); add a column -> CA(448; 2, 65, 16); fuse 1 symbol -> CA(446; 2, 65, 15); remove rows -> CA(426; 2, 65, 15); add a column -> CA(426; 2, 66, 15); add a column with extra rows -> CA(434; 2, 67, 15).
- CA_443_2_68_15.txt: start CA(448; 2, 64, 16); add a column -> CA(448; 2, 65, 16); fuse 1 symbol -> CA(446; 2, 65, 15); remove rows -> CA(426; 2, 65, 15); add a column -> CA(426; 2, 66, 15); add a column with extra rows -> CA(434; 2, 67, 15); add a column with extra rows -> CA(443; 2, 68, 15).
- CA_448_2_67_16.txt: start CA(448; 2, 64, 16); add a column -> CA(448; 2, 65, 16); add a column -> CA(448; 2, 66, 16); add a column with extra rows -> CA(458; 2, 67, 16); remove rows -> CA(448; 2, 67, 16).
- CA_465_2_68_16.txt: start CA(448; 2, 64, 16); add a column -> CA(448; 2, 65, 16); add a column -> CA(448; 2, 66, 16); add a column with extra rows -> CA(458; 2, 67, 16); remove rows -> CA(448; 2, 67, 16); add a column with extra rows -> CA(470; 2, 68, 16); remove rows -> CA(467; 2, 68, 16); remove rows -> CA(466; 2, 68, 16); remove rows -> CA(465; 2, 68, 16).
- CA_482_2_69_16.txt: start CA(448; 2, 64, 16); add a column -> CA(448; 2, 65, 16); add a column -> CA(448; 2, 66, 16); add a column with extra rows -> CA(458; 2, 67, 16); remove rows -> CA(448; 2, 67, 16); add a column with extra rows -> CA(470; 2, 68, 16); remove rows -> CA(467; 2, 68, 16); remove rows -> CA(466; 2, 68, 16); remove rows -> CA(465; 2, 68, 16); add a column with extra rows -> CA(483; 2, 69, 16); remove rows -> CA(482; 2, 69, 16).
- CA_868_2_126_21.txt: start CA(925; 2, 125, 25); fuse 3 symbols -> CA(919; 2, 125, 22); remove rows -> CA(889; 2, 125, 22); fuse 1 symbol -> CA(887; 2, 125, 21); remove rows -> CA(869; 2, 125, 21); add a column -> CA(869; 2, 126, 21); remove rows -> CA(868; 2, 126, 21).
- CA_881_2_127_21.txt: start CA(925; 2, 125, 25); fuse 3 symbols -> CA(919; 2, 125, 22); remove rows -> CA(889; 2, 125, 22); add a column -> CA(889; 2, 126, 22); fuse 1 symbol -> CA(887; 2, 126, 21); add a column -> CA(887; 2, 127, 21); remove rows -> CA(882; 2, 127, 21); remove rows -> CA(881; 2, 127, 21).
- CA_889_2_126_22.txt: start CA(925; 2, 125, 25); fuse 3 symbols -> CA(919; 2, 125, 22); remove rows -> CA(889; 2, 125, 22); add a column -> CA(889; 2, 126, 22).
- CA_905_2_127_22.txt: start CA(925; 2, 125, 25); fuse 3 symbols -> CA(919; 2, 125, 22); add a column -> CA(919; 2, 126, 22); add a column -> CA(919; 2, 127, 22); remove rows -> CA(909; 2, 127, 22); remove rows -> CA(906; 2, 127, 22); remove rows -> CA(905; 2, 127, 22).
- CA_904_2_126_23.txt: start CA(925; 2, 125, 25); fuse 2 symbols -> CA(921; 2, 125, 23); remove rows -> CA(904; 2, 125, 23); add a column -> CA(904; 2, 126, 23).
- CA_917_2_126_24.txt: start CA(925; 2, 125, 25); fuse 1 symbol -> CA(923; 2, 125, 24); remove rows -> CA(917; 2, 125, 24); add a column -> CA(917; 2, 126, 24).
- CA_42_3_203_2.txt: start CA(42; 3, 128, 2); add 75 columns, one at a time, at 42 rows -> CA(42; 3, 203, 2).
- CA_190_3_67_4.txt: start CA(180; 3, 64, 4); add a column -> CA(180; 3, 65, 4); add a column -> CA(180; 3, 66, 4); add a column with extra rows -> CA(190; 3, 67, 4).
- CA_202_3_68_4.txt: start CA(180; 3, 64, 4); add a column -> CA(180; 3, 65, 4); add a column -> CA(180; 3, 66, 4); add a column with extra rows -> CA(190; 3, 67, 4); add a column with extra rows -> CA(205; 3, 68, 4); remove rows -> CA(204; 3, 68, 4); remove rows -> CA(202; 3, 68, 4).
- CA_212_3_69_4.txt: start CA(180; 3, 64, 4); add a column -> CA(180; 3, 65, 4); add a column -> CA(180; 3, 66, 4); add a column with extra rows -> CA(190; 3, 67, 4); add a column with extra rows -> CA(205; 3, 68, 4); remove rows -> CA(204; 3, 68, 4); remove rows -> CA(202; 3, 68, 4); add a column with extra rows -> CA(213; 3, 69, 4); remove rows -> CA(212; 3, 69, 4).
- CA_221_3_70_4.txt: start CA(180; 3, 64, 4); add a column -> CA(180; 3, 65, 4); add a column -> CA(180; 3, 66, 4); add a column with extra rows -> CA(190; 3, 67, 4); add a column with extra rows -> CA(205; 3, 68, 4); remove rows -> CA(204; 3, 68, 4); remove rows -> CA(202; 3, 68, 4); add a column with extra rows -> CA(213; 3, 69, 4); remove rows -> CA(212; 3, 69, 4); add a column with extra rows -> CA(221; 3, 70, 4).
- CA_226_3_71_4.txt: start CA(180; 3, 64, 4); add a column -> CA(180; 3, 65, 4); add a column -> CA(180; 3, 66, 4); add a column with extra rows -> CA(190; 3, 67, 4); add a column with extra rows -> CA(205; 3, 68, 4); remove rows -> CA(204; 3, 68, 4); remove rows -> CA(202; 3, 68, 4); add a column with extra rows -> CA(213; 3, 69, 4); remove rows -> CA(212; 3, 69, 4); add a column with extra rows -> CA(221; 3, 70, 4); add a column with extra rows -> CA(226; 3, 71, 4).
- CA_240_3_132_4.txt: start CA(240; 3, 129, 4); add a column -> CA(240; 3, 130, 4); add a column -> CA(240; 3, 131, 4); add a column -> CA(240; 3, 132, 4).

The searches that picked the maps were not seeded either. That is why the full map lists are given.

AI tools used: yes

The programs and this text were written by Claude (Anthropic), working for the submitter. The use of four copies was suggested by Gemini (Google). Every array was checked, on every set of t columns, by checking programs written by Claude and separate from the search. All 42 were also checked by a program written by GPT (OpenAI) and by one written by Gemini (Google). The submitter takes responsibility for the submission. The arrays are given under CC BY 4.0.

## SHA-256 of the array files

```text
37a2d9a00ff1f5384e574efb19b69c0e7ea81234f3824a3b42ae014c90c0104d  CA_40_2_171_4.txt
45a681abd72c4dac62ed66b98d0e471a0b56e84e8dd735867a35d8876a0f8acc  CA_41_2_176_4.txt
bf49e1165b05cbdfe3443efbdca3592673510431300569cb7a2380b2e18f5c0b  CA_42_2_183_4.txt
6740ab804ed9b2993a76ba3c310ffb962ffbba864453d50fa7de9cac2e15a310  CA_43_2_190_4.txt
028ea4ab3c85b3ae3c0dd3b942aa9e1159f17daa455fc82893bb046aeafaf438  CA_207_2_730_9.txt
a768eec4e8cf7de0e604379642803597d8b3f31d3307b35083976e090a82be64  CA_243_2_2188_9.txt
cf4fe49d92304c1cb06321e3843766c401c101fb79bdce36f837ca664de8be44  CA_426_2_66_15.txt
165fd54164edf45ccbaa0de35788443c1cc16d4ab55120ad6fd8e9ef0751cdf3  CA_434_2_67_15.txt
3aa1507ccfce9dd414f3fa9fca931dadaac1e496c264ca73865e57fb7f5eb69f  CA_443_2_68_15.txt
7ba4462457376a4a004335fe775e282766cf48a47ee889b7a7a365595132b45b  CA_448_2_67_16.txt
b525062638d2266b1becb3b0ba06757d1e925385e11a6c09803810512533d56e  CA_465_2_68_16.txt
6a9f3e3e8fa5ff134dac91fa6440d5d2de3378d356e700a4e250d12eb9095b5e  CA_482_2_69_16.txt
4c294526eff93d44cd79493467770c3c21cadbb043bb878b5ef72127c8d026c5  CA_868_2_126_21.txt
a35cc4d0954ae1e0b89f43f117ed55851bdf41bdcebbebac7d270088c2bc451e  CA_881_2_127_21.txt
0e30ba9531b187cde7320126086fcf5aae0a6e510d8b30cb5b8825ddefc34830  CA_1317_2_3126_21.txt
22b2245342d31a709659fed3a9311d11051506dbe7e98d5e9abeb8f4eb58de34  CA_889_2_126_22.txt
c4d6e5baad2c784d12d0bb732dd53acee101bb0e8f80e2d6db9e43aabbcfa8ba  CA_905_2_127_22.txt
0e3d3278e72c248b36ee55da63a29ebe2ba8b45b828cb597fb7e8585e716ef6d  CA_1319_2_3126_22.txt
c12f7d45e0dc03c94c5513b1f94c40db3d83a9dd6ae69393a4bc271a14b78606  CA_904_2_126_23.txt
115246af28bcd5075024c4357fceb1c02485600c213bffb5526541eb22f25aaf  CA_1321_2_3126_23.txt
6bf69dd7614e58d74ec88f490646b77abac731d8b33b9f15eee996b7b6aab0aa  CA_917_2_126_24.txt
54d540947b724bc06a6e9071d20625b61aa6253de5dcc50908b87595a9f9c191  CA_1123_2_626_24.txt
fa892e6c7d4b9a9426b2f83cc0eae414af9d018bfbeae64bf4d33e5be8ce50fe  CA_1323_2_3126_24.txt
b929871cd1f31397c9f22cc50555437fd4ab4a4a9dfcf46618c6e6385fe6ac80  CA_925_2_126_25.txt
35245dba630170d7fcfe3332b57e1280a1aafd339db4fa5dca2b388fb0ebaf93  CA_1125_2_626_25.txt
47fb7b1451d0dc9dcc04d78517de6f2e6ec03cd47ff82d3122b76aca5317186f  CA_1325_2_3126_25.txt
f2bbdb99d0834a9e83f2bd434a9a050638a0738991bd704eb20d14b81693818c  CA_42_3_203_2.txt
6d08a906cdfd9d274e0b57dfd43de4794521851c7eb5414bde45feaae5038bdc  CA_180_3_66_4.txt
74f956364be4aa6051a07e5999d898c5b80230089115a8b75a121bec44e12249  CA_190_3_67_4.txt
c2b516a3d9aae4a43cce8edcd67c5d6f7ef46412826183e761ff131b0095daf3  CA_202_3_68_4.txt
0f1e6d22b7479a91534b498db17511565f1d15f99c30701915397368772f8614  CA_212_3_69_4.txt
52685b022b322a3d4069b699f9aeaa1b3ab110a4922a2d52fc66324d9beddbcf  CA_221_3_70_4.txt
113bf4a253b7c9df4b7bdadbe7b2f56ebc87889773b45ffbed2013d22216c308  CA_226_3_71_4.txt
d324fbbba674fdcb2136f44449f49a92254bbcd8cd341e567cc746670f2e86cb  CA_240_3_132_4.txt
9c86ab389854fcfcdc16eed44917c213a4b04e2d8fb99075fadb1b550f03c611  CA_292_3_262_4.txt
a488bbf8fc87e9744eea242874beee1f0c5b3a03d37d50cb2c2e4292f95761f4  CA_388_3_518_4.txt
be3e7e9400ba7152c0bd15c906fb7de72b1a521cd593bc5e544c2c92eed95107  CA_408_3_528_4.txt
af4a9d114c5491f048b9d7ae0cf23a4815be77e159c3178284d15a346eb8238f  CA_478_3_1024_4.txt
7f8c263f8ff44745ea27eac32751af7c8104096fda8f3bfa7fbdc0f2e6e0df0f  CA_784_3_16_8.txt
d6985dca0cc60c914b61532f159907258d17bf36a699aa8a402be548ee65bf36  CA_896_3_17_8.txt
14540c6c4e31bccc0957dd9c4a37d2e646f8c381c77e71101a030b0c9b09101f  CA_1008_3_32_8.txt
146066fe2e705bd9026a289ca7e56f9d791b47029efa44877b52bcb1887aec44  CA_1089_3_12_9.txt
```

## Map lists

```text
[CA_207_2_730_9.txt]
p=3 s=2 m=6 order=maps
S = 0:0 412410:1 207357:2 403757:3 216256:4 169343:5 95647:6 122519:7 61300:8 382809:0 234177:1 47221:2 34547:3 156866:4 108124:5 515660:6 261493:7 112095:8 144621:0 132872:1 66481:2 68497:3 135986:4

[CA_243_2_2188_9.txt]
p=3 s=2 m=7 order=maps
S = 0:0 4268788:1 2137676:2 3413907:3 1985796:4 4628600:5 2348212:6 639491:7 1219822:8 680917:0 1178126:1 2125156:2 3454244:3 1662904:4 3325727:5 461:6 595:7 4551458:8 2541832:0 1010070:1 1302561:2 2191162:3 4372847:4 1189249:5 604832:6 1996882:7 3403184:8

[CA_1317_2_3126_21.txt]
fuse CA_1325_2_3126_25.txt

[CA_1319_2_3126_22.txt]
fuse CA_1325_2_3126_25.txt

[CA_1321_2_3126_23.txt]
fuse CA_1325_2_3126_25.txt

[CA_1123_2_626_24.txt]
fuse CA_1125_2_626_25.txt

[CA_1323_2_3126_24.txt]
fuse CA_1325_2_3126_25.txt

[CA_925_2_126_25.txt]
p=5 s=2 m=3 order=maps
S = 3375:0 12875:1 4342:2 15188:3 7434:4 12096:5 4948:6 14582:7 43:8 112:9 6578:10 9802:11 0:12 7909:13 11621:14 6304:15 9451:16 5292:17 14238:18 5601:19 13904:20 56:21 99:22 3354:23 13026:24 9241:0 10289:1 6750:2 9500:3 3152:4 12603:5 7327:6 12178:7 5489:8 14041:9 7098:10 12432:11

[CA_1125_2_626_25.txt]
p=5 s=2 m=4 order=maps
S = 20:0 10:1 5:2 15:3 61189:4 69657:5 36466:6 27998:7 365980:8 222065:9 119170:10 263085:11 349308:12 184044:13 138972:14 304236:15 326875:16 165000:17 82500:18 244375:19 387007:20 201641:21 101148:22 286514:23 316399:24 167887:0 93631:1 242143:2 341065:3 209920:4 144085:5 275230:6 9496:7 12563:8 6284:9 3217:10 0:11 372635:12 227255:13 115515:14 260895:15 364761:16 231133:17 123394:18 257022:19

[CA_1325_2_3126_25.txt]
p=5 s=2 m=5 order=maps
S = 0:0 6608364:1 9165432:2 5598666:3 3041598:4 3002949:5 6579912:6 9188456:7 5611493:8 3055:9 1540:10 845:11 2360:12 8759375:13 4387500:14 3365625:15 7737500:16 6852671:17 8348588:18 5354359:19 3858442:20 1734860:21 906805:22 687790:23 1515845:24 3248228:0 7678804:1 8958152:2 4527576:3 9549648:4 4813889:5 2641632:6 7377391:7 9535779:8 4776077:9 2593101:10 7352803:11 3051252:12 6416251:13 9076878:14 5711879:15 7969450:16 3986350:17 2190050:18 6173150:19 2444251:20 7315878:21 9759504:22 4887877:23 8271496:24 5120438:0 3544909:1 6695967:2

[CA_180_3_66_4.txt]
p=2 s=2 m=6 order=sorted
S = 312:0:1 2062:0:2 1598:0:0 1794:3:2 1286:0:2 2728:3:3 3236:2:1 2464:1:1 1436:0:3 162:1:0 402:2:2 3369:0:0 801:1:3 3091:3:2 2595:2:3 551:3:1 3899:3:3 657:3:0 925:1:3 1715:3:0 1183:3:0 1660:1:1 2372:3:3 2158:1:2 2910:2:1 3788:2:3 2496:0:1 1012:1:1 4052:0:0 1738:0:3 2026:1:1 1097:0:1 3669:2:0 2669:0:3 893:2:2 639:2:2 1371:2:1 761:1:2 485:2:2 2251:1:2 1259:1:1 3271:0:0 207:3:0 2807:2:0 3055:1:3

[CA_292_3_262_4.txt]
p=2 s=2 m=8 order=maps
S = 0:2:0:1:3:0:2 37598:1:2:3:0:3:0 56908:3:3:1:1:2:2 34957:0:0:2:2:2:2 19602:1:0:2:3:1:0 36101:2:2:1:1:3:3 6739:3:3:2:2:1:1 1416:3:0:3:0:1:2 21321:2:2:3:3:1:1 18714:3:0:0:3:2:1 35716:2:1:1:2:2:1 33807:0:1:3:2:1:0 3979:1:3:0:2:2:0 44536:2:0:2:0:3:1 63573:2:0:3:1:2:0 48957:2:1:0:3:3:0 21933:1:1:2:2:3:3 15746:1:0:2:3:0:2 4805:0:1:2:3:0:1 33471:2:0:0:2:1:3 50647:3:0:2:1:0:3 55058:1:2:2:1:2:1 34281:1:0:2:1:0:2 59756:2:1:2:1:1:2 27781:2:2:2:2:0:0 48315:0:1:1:0:3:2 47879:1:3:2:0:0:2 1980:2:3:1:0:1:0 56260:1:0:0:1:1:2 50207:1:1:2:0:2:2 8155:1:3:3:1:1:3 61136:0:0:0:0:0:0 53310:1:3:1:3:3:1 16110:3:1:2:0:2:0 21099:1:0:1:0:2:3 27449:3:1:0:2:0:2 14674:1:0:0:1:3:2 39642:3:2:0:1:1:0 55872:2:3:2:3:2:3 46883:3:1:1:3:1:3 16538:1:2:1:2:1:2 9108:1:1:1:1:0:0 11769:1:0:3:2:0:1 38071:0:3:1:2:0:3 63956:1:1:3:3:2:2 54317:3:2:2:3:3:2 61577:2:0:1:1:3:1 35193:0:2:1:3:2:0 765:3:2:1:0:0:1 31216:3:3:0:0:3:3 65023:0:0:3:3:3:3 62068:1:1:0:0:1:1 65282:2:3:0:1:0:1 29830:0:3:2:1:3:0 34546:0:2:0:2:3:1 28003:3:0:1:2:3:0 25358:0:2:2:0:1:3 3693:2:3:3:3:1:2 49559:1:2:0:3:0:3 38742:0:0:1:1:1:1 22209:0:1:0:1:2:3 52123:0:2:3:1:0:2 39760:0:3:3:0:2:1 20683:0:3:0:3:1:2 63417:2:3:3:2:3:2 47438:3:3:3:3:0:0 20215:2:1:3:0:2:0 30331:2:2:0:0:2:2 31501:0:3:0:1:1:1 3446:2:1:3:0:0:3 42179:3:2:3:2:2:3 50023:3:1:3:1:3:1 26532:3:1:3:0:1:0

[CA_388_3_518_4.txt]
p=2 s=2 m=9 order=maps
S = 0:0:0:0:0:0:0 207695:1:2:3:1:2:0 112021:0:3:3:0:2:1 223798:0:3:0:0:0:3 171738:3:3:1:1:2:2 198581:1:1:1:2:2:0 104815:2:3:1:0:3:2 28035:2:1:2:1:1:2 214732:1:3:2:0:0:2 188323:1:2:3:0:3:0 152466:1:3:2:3:1:0 96041:2:1:1:2:2:1 3277:3:1:1:3:1:3 206011:3:0:0:1:2:3 103942:1:0:2:3:1:0 222294:2:1:3:0:0:3 105163:2:1:0:3:3:0 248242:2:3:0:0:0:3 44516:1:2:2:1:2:1 242548:2:0:2:0:3:1 89049:3:1:3:1:3:1 129324:1:0:3:3:0:3 190637:3:3:2:1:0:1 237820:3:1:0:2:1:1 40634:0:0:2:3:2:3 154064:0:2:0:2:3:1 125519:1:0:1:0:2:3 95477:0:1:1:0:3:2 221527:2:2:1:0:0:1 118704:3:1:0:2:0:2 175847:3:2:0:1:1:0 194916:2:2:0:0:2:2 12668:0:2:2:0:1:3 182296:3:2:0:1:2:2 191388:0:1:2:3:0:1 119669:2:3:0:1:0:1 23931:0:2:1:3:1:1 211177:3:3:3:3:0:0 174638:1:1:2:0:3:1 17607:0:3:0:3:1:2 194389:0:3:1:2:0:3 117282:3:3:2:2:1:1 102117:3:2:2:3:3:2 248826:0:1:0:1:2:3 16357:0:3:2:1:3:0 209794:3:2:1:0:0:2 259103:0:1:3:2:1:0 14233:0:2:3:3:3:3 136557:2:0:0:2:1:3 197659:2:2:2:3:1:0 53002:2:0:3:1:2:0 186983:1:2:0:3:0:3 240952:2:3:2:3:2:3 122326:2:2:1:1:3:3 108057:3:2:3:2:2:3 159982:3:0:1:2:3:0 103635:1:1:1:1:0:0 144086:3:1:1:1:3:3 13002:3:2:1:0:0:1 237337:3:3:3:3:1:1 110031:0:0:2:2:2:2 186829:2:2:3:3:1:1 82796:2:3:1:0:1:0 216756:3:0:0:3:2:1 236193:1:3:0:0:3:3 141223:0:0:3:3:3:3 27398:3:1:3:1:2:1 92435:1:3:3:1:1:3 157237:2:2:1:3:2:0 134451:2:3:3:2:3:3 229822:1:0:0:1:3:2 64960:1:1:3:3:2:2 21731:3:1:2:0:2:0 228478:2:1:2:0:3:2 102954:2:3:3:0:2:3 192084:1:1:0:0:1:1 116425:1:1:2:2:3:3 149367:0:2:3:1:0:2 43299:0:2:1:3:2:0 231711:0:0:1:1:1:1 112580:1:0:2:0:2:2 146544:1:0:3:2:0:1 147163:2:2:2:2:0:0 187678:3:0:2:1:0:3 58309:1:2:1:2:1:2 57710:3:3:0:0:3:3 223345:1:3:0:2:2:0 232372:2:3:1:2:3:1 190864:0:2:2:2:1:1 117108:1:1:0:3:3:1 245200:2:1:3:2:2:0 205028:2:3:3:2:3:2 7646:3:1:3:0:1:2 212433:1:3:1:3:3:1 237582:2:0:1:3:0:2 40862:2:3:2:3:0:2 238159:3:0:3:0:1:2

[CA_408_3_528_4.txt]
quad CA_240_3_132_4.txt CA_40_2_171_4.txt 132

[CA_478_3_1024_4.txt]
quad CA_292_3_262_4.txt power CA_24_2_16_4.txt 256

[CA_784_3_16_8.txt]
p=2 s=3 m=4 order=maps
S = 3789 2651 1977 3094 1386 935 2548 2298 3704 1771 2931 1580 435 3205 3806 3915 750 2817 92 2000 4086 3532 2575 233 2912 828 1252 2962 3467 2127 712 2593 329 757 3729 3289 3882 398 2101 1080 1218 2738 3551 3871 1470 3191 1546 147 3472 2991 2428 1741 2643 1849 1174 3554 3230 3434 943 2420 1613 723 4017 2556 3661 731 3889 1054 1506 2983 1796 38 288 277 1317 359 853 2184 2056 136 2048 8 128 2176 1605 595 1841 1046 1378 807 372 4077 2894 668 3441 1599 1187 2514

[CA_896_3_17_8.txt]
p=2 s=3 m=4 order=maps
S = 2189:5 320:5 3329:5 2516:5 1228:5 1429:5 25:5 2440:2 3421:2 69:2 284:2 1168:2 3076:2 1481:2 1357:6 3484:6 4010:6 433:6 219:6 1636:6 3776:6 1806:6 2175:6 3806:2 115:2 831:2 2464:2 2051:2 1589:2 785:2 2494:3 3966:3 3445:3 1307:3 1900:3 1693:3 1610:3 3471:0 3745:0 2780:0 671:0 1190:0 3623:0 2297:0 3545:7 3200:7 2316:7 408:7 2133:7 1044:7 193:7 4088:4 3920:4 2571:4 3435:4 614:4 3116:4 151:4 1161:6 0:4 2257:1 2987:1 109:1 1090:1 736:1 3593:1 3975:1 1535:1 2248:0 92:0 2449:0 1488:0 261:0 3101:0 3396:0 3269:3 2064:3 1288:3 1105:3 477:3 2377:3 132:3 3286:7 2861:7 584:7 2898:7 2279:7 2802:7 1505:7 2949:5 1811:5 3122:5 2026:5 1208:5 2394:5 953:5 3160:6 2676:1 1988:1 966:1 298:1 1715:1 308:1 462:1 2509:4 3137:4 1237:4 3352:4 345:4 1420:4 2196:4 2325:6

[CA_1008_3_32_8.txt]
p=2 s=3 m=5 order=maps
S = 15719 5213 10554 23435 26348 20438 29361 2062 12384 929 3042 13939 16499 17965 11372 2911 10035 23643 28727 22276 31592 12776 5005 8805 19792 31928 24285 28469 14385 16353 2000 31214 16863 17935 32318 7520 13737 348 6053 3898 23554 27912 4480 9539 919 19621 27673 29949 25365 6354 646 6740 18438 20692 19072 21074 7239 11520 765 21516 20297 29572 23419 4363 13502 9653 3593 7938 15031 11196 8672 54 9528 25623 25904 31446 32543 7556 12010 13166 17545 22797 27235 30695 362 15488 4241 14357 6110 26810 27146 1535 15311 15920 17857 16446 32270 31729 8419 5851 13880 21890 30049 17241 25530 3215 1366 2521 26853 25706 28083 24892 3296 8621 12315 715 10873 22204 25432 1412 12012 11112 23631 22987 29347 30503

[CA_1089_3_12_9.txt]
p=3 s=2 m=4 order=maps points=9,10,12,18,24,20,36,50,47,72,70,64
S = 0 2519 683 2889 4436 5026 382 4725 2218 698 4116 5411 5269 394 5721 4177 3734 196 2812 4755 4618 140 4814 2868 2675 4439 5284 1612 5940 2233 3737 929 3132 5934 1762 4994 4331 3093 1247 2659 5500 3462 4923 5127 2019 6105 2475 3657 1014 1369 5964 4162 2534 1901 3144 5408 5038 178 1318 1803 1702 104 1880 1392 1217 3841 2776 1821 3223 5243 4796 1455 6365 3190 2522 941 4128 6380 5041 1609 5709 5281 1354 4737 3205 3749 1898 2913 6383 3823 1336 3297 4681 5207 1943 6513 2720 441 2993 6316 6406 639 5875 3524 3326 5299 2794 3261 1747 3785 4859 6495 1280 2054 2429 6546 5360 1189 4495 3291 4156

[ingredient CA_24_2_16_4.txt]
rows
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

[start CA(180; 3, 64, 4)]
p=2 s=2 m=6 order=maps
S = 925 1794 162 1259 2062 2807 639 893 2026 1598 3669 3236 1371 1436 3091 4052 2464 2728 801 1012 2372 3271 2669 3899 485 312 2910 3788 2158 3369 551 207 1715 1660 402 657 1286 1738 2251 2595 2496 3055 1097 1183 761

[start CA(240; 3, 129, 4)]
p=2 s=2 m=7 order=maps
S = 5210:0 7824:3 4022:1 1404:2 9089:3 12981:1 12671:2 3476:3 10985:1 13095:2 14743:3 6136:1 3620:2 16089:3 12925:1 10543:2 5651:3 1743:1 14446:2 5574:3 10801:1 16375:2 13329:0 5025:3 5903:1 4340:2 6741:3 13645:1 1962:2 4874:3 10207:1 5278:2 8810:3 14942:1 12422:2 1885:3 1157:1 8059:2 15308:0 3181:0 11010:0 4418:3 7498:1 2504:2 9600:0 1419:0 64:0 14632:0 11634:0 5422:3 2785:1 876:2 12753:0 7213:3 13939:1 15876:2 9516:0 2651:0 3900:0 8267:0

[start CA(40; 2, 129, 4)]
p=2 s=2 m=7 order=maps
S = 1847:0 16:1 7387:2 4307:3 132:0 1641:1 12555:2 15603:3 6272:0 6501:1

[start CA(42; 3, 128, 2)]
p=2 s=1 m=7 order=maps
S = 31 118 2 86 63 119 69 102 65 124 4 26 22 66 56 79 19 48 62 87 33

[start CA(448; 2, 64, 16)]
p=2 s=4 m=6 order=maps
S = 0 13544731 12868423 718428 3295136 1158546 2353714 9528108 15429544 5891766 7998596 10691724 14231560 16433722 7053590 11700510 266274 9318401 9052195 4722913 8533009 498010 13247728 9201508 10275234 9174590 12092225 2378467

[start CA(925; 2, 125, 25)]
p=5 s=2 m=3 order=maps
S = 3375 12875 4342 15188 7434 12096 4948 14582 43 112 6578 9802 0 7909 11621 6304 9451 5292 14238 5601 13904 56 99 3354 13026 9241 10289 6750 9500 3152 12603 7327 12178 5489 14041 7098 12432
```
