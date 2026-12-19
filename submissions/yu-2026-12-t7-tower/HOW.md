# CA(256; 7, 16, 2), a checked array at a size already proven optimal

Construction: tower of covering arrays (Torres-Jimenez, Izquierdo-Marquez, Kacker and Kuhn 2015), one step. Let A be CA(128; 6, 15, 2). The rows of the new array are (r, 0) for every row r of A, followed by (complement of r, 1) for every row r of A.

The size 256 is not new. It equals the CITED row of the table, and it meets the proven lower bound 2 x CAN(6, 15, 2) = 256. What this adds is an array that can be checked. Coverage was checked exhaustively on all 11440 sets of 7 columns.

Built from: table/arrays/CA_128_6_15_2.txt (Christopher Smolen, submission smolen-2026-11-t6-k15).

Program: from the root of the ca-tools repository, in Python 3:

```python
A = [list(map(int, l.split())) for l in open("table/arrays/CA_128_6_15_2.txt")]
B = [r + [0] for r in A] + [[1 - x for x in r] + [1] for r in A]
open("CA_256_7_16_2.txt", "w").write("".join(" ".join(map(str, r)) + "\n" for r in B))
```

AI tools used: yes
