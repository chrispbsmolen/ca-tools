# Four covering arrays of strength 2 with all 15,625 columns, by Josh Means

Construction: additive maps over GF(5), developed over the symbols, and symbol fusion.

These arrays are part of Josh Means's second batch (submission means-2026-12-batch2, received 2026-12-28). Its HOW.md describes them with 15,625 columns. They are 59 to 62 MB as text, above the limit of 50 MiB for one file, so that submission held only the first 13,200, 13,400 and 13,600 columns of the first three, and the fourth was not sent. Here are all the columns. They were rebuilt from the map list and the fusion rule in that HOW.md. The first 13,200, 13,400 and 13,600 columns have the SHA-256 of the files he sent.

| array | size in the table before |
|---|---|
| CA(1525; 2, 15625, 25) | 1748 |
| CA(1523; 2, 15625, 24) | 1742 |
| CA(1521; 2, 15625, 23) | 1632 |
| CA(1519; 2, 15625, 22) | 1538 |

Built from: none. The maps were found by Josh Means's own program. The construction is Giovanni Arangio's (submission arangio-additive-maps-2026-12), and taking the maps as orbits of a group is Piyush Kumar's idea (submission kumar-2026-12-t3).

AI tools used: yes, in the search, as stated in means-2026-12-batch2.

## The construction

The columns are the 15,625 points x of F_5^6. Column j is the point whose coordinates are the base-5 digits of j, least significant first. For each of 61 linear maps L from F_5^6 to F_5^2 and each of the 25 vectors c there is the row L(x) + c, which gives 61 x 25 = 1525 rows. Two columns x and y are covered if L(y - x) takes every value as L runs over the 61 maps, and the maps have this property for every difference.

Removing a symbol and two rows is Lemma 3.1 of Colbourn, Keri, Rivas Soriano and Schlage-Puchta, Discrete Appl. Math. 158 (2010) 1158-1180. Doing this one, two and three times gives the arrays with 24, 23 and 22 symbols.

## Files

The arrays are at https://zenodo.org/records/25857713, one zip for each. `external.csv` lists them with their SHA-256.

Program: the Python 3 program below writes the four files. It needs nothing else.

```python
S = "0 223156250 112750000 4883 82000000 10269 211713943 192406250 14522 136138549 9136 93461837 169037231 126525188 64247284 115467407 178647467 82147841 76297050 240925371 187755248 160453525 221074814 226906825 142750350 186756928 216426904 221373542 108261952 116741846 77541606 78591976 83802238 161827068 188433934 227634174 143348712 151780571 198977788 90171597 104567084 172038986 238903568 57369867 212972933 120428674 131105544 66269087 184743981 156943154 226135702 73173784 138466351 158893217 10757350 69273803 231985746 29833675 146266313 40512150 21435825"

def digits(a, p, n):                  # n base-p digits, least significant first
    return [a // p**i % p for i in range(n)]

rows = []
points = [digits(x, 5, 6) for x in range(5**6)]
for a in map(int, S.split()):
    L = [digits(g, 5, 6) for g in digits(a, 5**6, 2)]
    y = [[sum(u * w for u, w in zip(g, x)) % 5 for g in L] for x in points]
    for c in range(25):
        rows.append([(y0 + c % 5) % 5 + 5 * ((y1 + c // 5) % 5) for y0, y1 in y])

def fuse(A, u):                       # symbol u removed, two rows fewer
    a = A[0]
    B = [[-1 if x == z else z if x == u else x for x, z in zip(r, a)] for r in A[1:]]
    b = [max(x, 0) for x in B[0]]
    return [[z if x < 0 else x for x, z in zip(r, b)] for r in B[1:]]

for v in (25, 24, 23, 22):
    if v < 25:
        rows = fuse(rows, v)
    with open("CA_%d_2_15625_%d.txt" % (len(rows), v), "w", newline="\n") as f:
        f.writelines(" ".join(map(str, r)) + "\n" for r in rows)
```
