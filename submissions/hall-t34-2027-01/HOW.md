# Three shorter covering arrays

## Construction

We removed rows and repaired gaps by changing individual cells. A worker picked an uncovered combination and looked for a row one change away from supplying it. Focused tabu search discouraged undoing recent changes. Some workers gave extra weight to combinations that remained uncovered. Others used simulated annealing. Workers shared promising arrays, and the repair could alter any cell. The reference identifiers in `claims.csv` credit row post-optimization, tabu search, annealing and the methods inherited from the starting arrays. The weights were inspired by [additive clause weighting](https://ocs.aaai.org/Library/AAAI/2004/aaai04-031.php). No new general construction is claimed.

AI tools used: yes

Richard Hall contributed the three reductions with AI assistance. AI agents developed and ran the searches, prepared these records and checked the results. No independent human check is claimed.

## Built from

The three starts come from [Christopher Smolen, *ca-tools*](https://doi.org/10.5281/zenodo.24168008), [commit dbba48bd6d383c7a4d3e6371d88f298f996c63c3](https://github.com/chrispbsmolen/ca-tools/tree/dbba48bd6d383c7a4d3e6371d88f298f996c63c3). The project identifies them as S7 contributions under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The edit record below documents the changes.

* **A** starts with `CA_78_3_30_3.txt` by Giovanni Arangio ([#336](https://github.com/chrispbsmolen/ca-tools/pull/336)). This extended the 76-row, 29-column array of Bai XunDi ([#214](https://github.com/chrispbsmolen/ca-tools/pull/214)). Earlier 29-column versions had 77 rows by Anders Houlberg ([#151](https://github.com/chrispbsmolen/ca-tools/pull/151)) and 78 by Oleksii Kukuiev ([#122](https://github.com/chrispbsmolen/ca-tools/pull/122)). Kukuiev extended Christopher Smolen’s 75 rows on 28 columns. Smolen extended the 72 rows on 27 columns derived by Bai ([#34](https://github.com/chrispbsmolen/ca-tools/pull/34), [deposit](https://doi.org/10.5281/zenodo.23787055)) from the [Shokri–Moura construction](https://doi.org/10.1002/jcd.21963) on 26 columns.
* **L** starts with `CA_1612_4_6_6.txt` by Li Haoqian ([#225](https://github.com/chrispbsmolen/ca-tools/pull/225)). Li reduced Scott Swingle’s 1,615 rows ([#169](https://github.com/chrispbsmolen/ca-tools/pull/169)), which started from the 1,620 rows of Ferruh Ozbudak and Vladimir N. Potapov ([#102](https://github.com/chrispbsmolen/ca-tools/pull/102), array 7).
* **S** starts with `CA_2496_4_9_6.txt` by Li Haoqian ([#225](https://github.com/chrispbsmolen/ca-tools/pull/225)). Li reduced the 2,518 rows of T. N. Sitjar ([#20](https://github.com/chrispbsmolen/ca-tools/pull/20), [v1.5](https://doi.org/10.5281/zenodo.23864483)), itself a reduction of Sitjar’s 2,520-row orbit construction.

## Program

The Python 3 recipe and edit record reproduce the exact arrays from the three table files. The recipe never reads the proposed arrays. It applies differences between saved checkpoints, extracted after the searches. It does not replay the timing or sequence of random moves.

Run these commands in a POSIX shell at the root of the indicated checkout with this submission folder added. The three starting files must be present in `table/arrays/`. Each stage is checked against the SHA-256 of its space-separated rows with one LF per row. The last loop compares the rebuilt files with this submission.

```sh
set -eu
sub=submissions/hall-t34-2027-01
tmp=$(mktemp -d)
awk '/^```python$/ {on=1;next} /^```$/ {on=0} on' "$sub/HOW.md" > "$tmp/build.py"
python3 -IB "$tmp/build.py" "$sub/HOW.md" "$tmp/arrays"
for file in "$tmp"/arrays/CA_*.txt
do
    cmp "$file" "$sub/${file##*/}"
done
```

### Search history

| Rows | Stages | What happened |
|---:|---|---|
| 77 | A → A77a → A77b → final | CPU to three missing triples. GPU from A77a and A to one. CPU from A77b to full coverage. |
| 1599 | L → L1611 → … → L1600 → final | Twelve consecutive one-row reductions on GPU. CPU finished the thirteenth from L1600. |
| 2490 | S → S2495 → … → S2491 → final | Six consecutive reductions on GPU. Removing row 1959 from S2492 already gives S2491. |

The CPU program used C++20 workers with focused tabu search, a weighted version and cyclic annealing. The GPU program ran on an RTX 5090, with adaptive weights on some workers and occasional perturbations. The settings below give the time cap per target size in seconds. Blocks and steps per launch are for the GPU. CPU finishes used 12 threads. The first CPU run for A77a has incomplete launch records. The deterministic reconstruction below includes that checkpoint.

| Inputs | First target | Device | Blocks | Steps | Seconds | Random seed |
|---|---:|---|---:|---:|---:|---:|
| A77a and A | 77 | GPU | 224 | 5000 | 85 | 50505 |
| A77b | 77 | CPU | — | — | 90 | 60201 |
| L | 1611 | GPU | 256 | 6000 | 55 | 80801 |
| L1600 | 1599 | CPU | — | — | 15 | 60301 |
| S | 2495 | GPU | 128 | 3500 | 60 | 80804 |

### How to read the record

A header beginning with `@` gives a stage name, input, column count, row to delete (0 for none) and output hash. Start from the indicated table file or a copy of an earlier stage. Apply the deletion first. Row numbers start at 1 and refer to the remaining rows. The letters a to z mean columns 1 to 26 and A to D mean columns 27 to 30. Each letter is followed by the new value. For example, `5=f2A1` sets columns 6 and 27 of row 5 to 2 and 1. Row alignment minimizes the number of cell edits while keeping row order. If several deletions tie, the record uses the first. The actual search may have deleted a different row.

```python
from pathlib import Path
from hashlib import sha256
from string import ascii_letters
import sys

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

how, output = map(Path, sys.argv[1:])
output.mkdir(exist_ok=False)
starts = {"CA_78_3_30_3.txt",
          "CA_1612_4_6_6.txt", "CA_2496_4_9_6.txt"}
targets = {"CA_77_3_30_3.txt",
           "CA_1599_4_6_6.txt", "CA_2490_4_9_6.txt"}
book = {}
records = how.read_text(encoding="utf-8").split("```text\n@ ")[-1].split("\n```")[0]
for block in records.split("\n@ "):
    line, *changes = block.splitlines()
    tag, base, k, drop, expected = line.split()
    k, drop = int(k), int(drop)
    require(tag not in book, "duplicate stage")
    if base in book:
        rows = [r.copy() for r in book[base]]
    else:
        require(base in starts, base)
        data = (Path("table/arrays") / base).read_text(encoding="ascii")
        rows = [list(map(int, s.split())) for s in data.splitlines()]
        starts.remove(base)
    require(0 <= drop <= len(rows), tag)
    if drop:
        del rows[drop - 1]
    for edit in " ".join(changes).split():
        number, assignments = edit.split("=")
        require(1 <= int(number) <= len(rows), edit)
        require(len(assignments) > 0 and len(assignments) % 2 == 0, edit)
        for i in range(0, len(assignments), 2):
            c = ascii_letters.index(assignments[i])
            rows[int(number) - 1][c] = int(assignments[i+1])
    require(all(len(r) == k for r in rows), tag)
    raw = "".join(" ".join(map(str, r)) + "\n" for r in rows).encode("ascii")
    require(sha256(raw).hexdigest() == expected, tag)
    book[tag] = rows
    if tag.endswith(".txt"):
        require(tag in targets, tag)
        (output / tag).write_bytes(raw)
        targets.remove(tag)
    print(tag, len(rows), k, expected[:12])
require(len(book) == 25 and not starts and not targets, "incomplete record")
```

### Edit record

```text
@ A CA_78_3_30_3.txt 30 0 1a8c0586713a6e9be6eb9a0b76494491985910a09d3ab08e82e9ba89a96fa6f4
@ A77a A 30 77 b612aa07653e6f76570e186a387e29b263bde66e984f59742b772c3c5afff267
6=B2 9=A1D2 11=B2 12=A1 14=D2 15=B1 20=A2 26=A0 30=C0 35=C1 38=s0B1 47=D0 55=e0h1i1r2u0y0z0 56=c1f1s0
57=b0g0h1j2l1m2t2w1z1A1 58=a0g1i1q0r1s2t0v0z0 59=a2b2c2d2e2g2j2m1o1q1w1z0 60=a1m2n0u0
61=b1c1d0e1g2i1l2n2o0p0q2y1A0B2 62=b1g2k1t1x0 63=d2e1f2j0k1l0p2q0r0s1w2x2y2z2B0 64=b0d0g1i1l2n0o2q2t1v0y1
65=a2m0n1o1z2 66=d2e2g1i2m0t0u0v1D1 67=c0 68=a2h2i0j2l1m1n0o1p0q0u1v2w1x1z0A2 69=f2g1i0j2k0v2w1z1
70=e1f0m2r0s2z1 72=e0f1g2r2s0 73=i1v0w0 74=b1h0u2C1 75=b0f0g0h2j1o2r0s2u1v2 76=e0k0m0r2u2x2z2 77=d1k2v1x1
@ A77b A77a 30 0 79464b1967fb109db00490b18015fda0537cf245dc5f8ff7296ea44b6962bf93
9=A2 11=B1D0 12=A0 13=C2 15=B2 20=A1 21=C1 23=A1 24=D1 27=B2 30=C1 55=b2e1f2h2j0n1o1r0s1u1w2y1B0C0
56=b0f0j1l2o0p0r1s2w0y1A0 57=a2b2e2g2h0i1k2l2m1o1q2r1t1u2v0x1y1z2A2C2
58=a2b1d2g2k0l1m0o0q1r0s0t1v2x2y0z1A0 59=b0g0i2j0m0o2v1w2z2 60=a0b1f0g1h2j2l2m0n2o0s2t0y1z2
61=c2e0f1h0i0j0k1m2n0o1p2s0u2x0z1B1 62=a0b0d1f0h1i1k0l0m0n2o2q0s2u0v0x2y2z2A1C1D2
63=a2e2f1j1l2m2n1p1q1r1s0t0w0x0y1B2C0D0 64=l1t0y0D1 65=a1d1g1m2n0o0q0t0z1
66=a1b1c0d1e0f1h0k1n0o0p0q0r2s0t2u1v0w2y0z2A2B0C0D0 67=a1c1d0e1j2l0q1r2w1y2z0
68=a0c1d2f2g2m0n2o2q1r2s1t1y0z2 69=b2f1h2o1t0u1 70=e2h1m1r1u1z0 71=g0t2
72=a1c2f0g0i2j2k0m2n0p1s2t2v1w1z1B2C0 73=d2j0l2u0w2y1 74=b0c0g2k0p1u1y0D2 75=a2b2f2h1m0n1o1t1u0D2
76=d0e1g2h2j2k1l0m1q2r0t1u1w1x0y2z0A0 77=c0d0g0i2j1k1p2q2t2w0x0
@ CA_77_3_30_3.txt A77b 30 0 91ba24ecf27b86d99c57a45c41bc60dc228becaecc7985fcead2b1ed07198862
11=B2 12=A1 15=B1 55=l1n2y0 56=b1 57=b0o2z0 58=i2l0v1z0 59=a1n0 60=b2o1u1w1 61=e1f2g1n1o0p1s1u0v0 63=m0p0
64=e0 66=y1z1 67=e2m2n1r1z1 68=b1e2h1j1k0o1r1s2u2w0x0D2 70=e0h2r0z1 73=f1g2m0y0z2 74=c1e0h2k2p0r2t1x1y1D1
75=f1s0 77=i1
@ L CA_1612_4_6_6.txt 6 0 a70290405985d8f5cdf872ababc50f78cedbb9f988c14908fadd7ae2b70fab7d
@ L1611 L 6 1552 8dfdeadd1724f01d18b34e22906da9a69b96634b5b1a1dfd1cd8ea61bda5a55c
1=a5b4c1d4e3f5 2=b3c3d5e4f5 3=a4b3d1e5f0 4=b4f2 5=a4c4d5e2 6=a2b0c0e0f0 7=b1c1d0e2f5 8=a5b3c2d5e4f3
9=a2c3d5e2f5 10=a0b5c2d2e3f3 11=a2b5e5 12=a3b4c1d1e5 13=a5b4c2d1e3f5 14=a0b5c5d2e1f4 15=a0b2c4d1e5f4
16=b3c4f5 17=a3b4c4d0e3f5 18=a3b3e3f3 19=a3b1c3e2f5 20=a1c5d3 21=b2c0e2 22=a0b4c5d2e5f4 23=a2c0d1e2
24=a4b2d4 25=b4c4e3 26=b5c0d1e5 27=a2b3c0d2f5 43=a4b5c5d4e3f1 45=a4b0c3e4f0 54=a0b3c1d3f4 56=a5b2c4d2f2
57=a0b4c2d0e5f5 59=c4 60=a1b2c3d2e2f5 61=a2b1c0d4f1 62=a4b0c0e2f0 63=a4b3c0d2e5f1 64=d3 66=a0c5d1f5
67=b5c4e3f0 68=b4c5d4f2 69=a1b2d1e1f3 71=a2c0d2f1 72=a3c3d3e0 73=b2c1e1f5 74=a4b1c3d0e1f2 75=a3b0c2d5e1f1
76=a0b0c2d1e3f4 77=a4b5c2d3e3f4 78=a1b3d1e4 79=a3e2f4 80=a1b3c2e5f5 81=a3b0c5d1e2f2 82=b1d3e5f2 83=d4
84=b0d0e4f2 85=a2b0c0d0e1f2 86=a4b4c3d2e4f5 87=a5b2c1e2 89=b3c2e5 90=a2b0d5e5 92=a1b5c2d3e2f0 93=a3b1d2e2
94=a1b2c1d0e2f1 95=a1b4d0e3f1 96=a0b0c0d2e3 97=a0b5c5d0f3 98=a4b1c4d0e5f2 99=a5d5e3f2 100=a2b2d1e3f1
101=a2b2c4 102=a3b2c1d1e4f0 103=c0d0e0f1 104=b4c2d3e5f4 105=a2b3c2d5e4 106=b2c4d1f3 107=a0b5c1d3e0f4
114=a2c5d4e2f4 116=c4d5e5f3 121=a3b4d0e2f1 124=a3b1d5 125=a5b3c4d4e5 126=b4c3d2e3f3 129=a1b4c2e0f4
132=a3b3c5d0e5f5 134=a1c5d0e2f4 135=e1 136=c0d0e2f5 137=b2c5d2f0 138=a5b5c4d1e4 139=a0b3c3d1e3f3
140=a4b5c0d5e1f1 141=d3f1 142=a5b0c4d4e5f1 143=a5b3c3d3e5f1 144=a5b1c4d4e1f5 145=a0b2d1e0 146=b3c0d1e1f2
148=a1b3c4d0e0f5 149=b3c3d1e3f4 150=a5c5e2 151=a2c5d2e0f5 152=a0b3c3d2e2 153=a3c3d2e4f0 154=a0c4d2e3
155=a2c4d1e0f5 156=a2b2c0e4f0 157=a1b4c3d4e5 158=a0b4c0d2e2f4 159=a3b4c1d0e4 160=a0b3d0e1 162=b3d2e5f5
164=b4c3d2e4f4 165=a4c2d1e4f1 166=a5c5d1e3 167=a1d1e5f4 168=a4b4c1d0e0f2 169=a3b4c0e3f3 170=a3b3c2d1e4f2
171=a3b3c2d2e2f5 172=b5c3d1e1f5 173=a3b5c0d5e4f3 174=a2b5c1d0e3 176=a5b3d5e5 177=c0d5e1f1
178=a0b1c0d0e4f4 179=a5b4c1d1e4 180=b2d1e2f4 181=a1b4c1d3e3 182=a4b1c3d2e5f1 183=a1b4c4e5f1
184=a1b3c0d5f4 185=a1b5e3f0 186=a5b5d4e2f5 187=a3b5c1d3 188=a3b0c1d4e1f0 201=a5b5d4e4f3 216=a1e4f2
217=a4c2d5f5 218=a3b4d1e5f3 219=a5b5c5 221=a5b1c2e1 222=a3b1d4e2f3 224=a4b2c4d1e1f4 225=a2b1c4d5e3f5
226=a3c1e5f3 227=a0c0d3e1f3 228=a4c2d1e0 229=b2d2e1f4 230=a3b3c4d4e3f0 232=a4b3c0e2 233=a5b1d2e2f2
234=a5c0e0 235=a1c1d0e1f5 236=b2c1d4e4f4 237=a1b5c1d1e4f3 238=a4c1e0f1 239=b2c4d0f4 260=a0d4e0f5
266=a3b5c4d3f5 270=a5c1d0e3 271=a4b5c3d0e3f3 272=a5b4c0d4e5f5 274=b2c3d5e0 275=a2b2c4e4f3 276=b4c5e5f0
277=a1b0c4d5f1 278=a4c5e3 279=a5b4c3d4e3f2 280=a2c2d0e0f5 281=a3b2c1d3e4f3 282=b1c1d5f1 283=a4b5d5e3f5
284=a2c3d4e3f1 285=a0b0c4d4e3f5 286=b0c4d2e0f4 287=a3c0f5 288=a3b5c2d2f0 289=a0b2c5d4f5 290=b5c4d3e1
291=a0b2c3d1e4f2 292=a3b5c2d4e4 293=b1c3d0f5 294=a3c3d5f4 295=a0b3c0d4e4f2 296=c4 297=a4b5c2d4e1f0
298=a5b4e3f1 299=a1b1c0d2e3f4 300=a5b2c1d1e1f5 302=a1b1c3d2e1 303=a1c3d5e1f4 304=a5b0c5d5e2f5
305=a4c3e3f4 306=a5b0c1d2e0f3 307=a0b1d5e4 308=a0b4c0d0e4 309=a2b2c0d0e2f4 310=a4b2c5d2e1f5 313=a2c0d0e3
315=a1c0d4e0 316=a0b2d4e1f5 317=a1c0e4f4 318=a2b4c1e1f4 320=c3d1e5 321=a1b1c1d1e5f3 323=c2d0e4
324=a5b4c0d2f2 325=a3b1c0e4f5 326=b0d2e1 327=a5b2c1d3f1 328=a2b3c3d4e1 329=a2b3c1d5e3f2 330=a4b4c5d3e5f0
331=a4b0c2d5e2f2 332=b3c2d0f4 333=a2b4c0d2e1f3 334=a5b3c2e3f1 335=a5b5c2d4e2f1 336=b5d3e3f2 337=b0c3d4f0
338=a4c2d3e2f4 339=a2b0c5d3f0 340=a0b0c3d3e3 341=a0b3c1d5e4f3 342=a0b4c2d3e2f4 343=a5b2c3d4e1f5
344=a0b3c0d1f4 345=a0b3c0d2e0f0 346=b3c2d3e5f2 347=a4b3c0d5e4f5 348=a0b1c1d0e5 349=b1c0e0f3
353=a2b4c4d2e4f1 358=a1b5c3d0e2f3 360=a2b1c4d0e2 364=b2c5d5e2f1 377=a4b1c4d4e0f4 381=a0d1e0f5
382=a2b1c2d1e4 386=a2b4c0e4f2 389=a2b1c0d2e4f5 394=a4c4d5e5f2 399=c2d0f1 402=a3b3c1d0e4f1 404=a4c5d5f1
405=a4b2c3d1e2f0 406=b1c1e5 407=a1b4c3d2f5 408=a1b4c5d3f2 409=a3b5c0d5e0f0 410=d5e0f0 411=a3b0c3d1f2
412=b5c0 413=a2b3c2d1e0 414=a5b2c3d1e0f1 415=a3b1c5d5e2f4 416=a4b3c2e4 417=a4c4d0e4 418=a3c3d0e0f1
419=a4b0c5d4e2f5 420=a5c5d4f1 421=c5d2e3f3 422=a5d3e0f1 423=a0 424=a5b3c4d2e4f3 425=a4b3c1d4e2f0
426=a0b2c5d2e5f5 427=a1b4c1d5e0f4 428=a3b4c2e4f3 429=a0b5c4e0 430=a5b5c0d5e3f5 431=a1b2c2d5e3f4
432=a2c5d5e5f2 433=a5b4c1d0e1f0 434=a2b3c1d3e0f3 435=b3d3e3f5 436=a4b2c1d1e0f4 437=a4b2c1d3e1f0
438=a2b3c0d4f4 439=a4c1d2e4 440=a3b1c5d3e1f5 441=b2c3e1f3 442=a2b1c0d3e4f3 443=a2b1c5d2e1f4 444=a1b0c5
445=a5b0c4e5f2 446=a3b3c3d3e3f2 447=a5b2c3d5f2 448=a2b4c1d1e2f3 449=a0b4c1d3e5f1 450=a0b4d1e4f4
451=a1b0c1d0e4f4 452=a2c4d5e3f2 453=a2b2c2d2e2f3 454=a2b2c0d1e5f4 455=a3c5d2f4 456=a3b0c5d4e2f3
457=a0b4c3d4e4f2 458=a4d1e4f3 459=a2b5c5d0e2 460=b5c1d2e5 461=a5c3d2e5f3 462=a4c5d1f4 463=a1b5d2
464=a5b1c5d3e3f0 465=a5b0c4d5e2f3 466=a1d5e4f1 467=b2d0e1f3 468=a0b2c5d5e1 469=b4c0e3f1 470=b0c5d5e4f4
471=a5b2c5d0e0f0 472=a5b0c1d4e0f2 473=c2e5f2 474=a2b2c4d2f2 475=a2b2d1e0f0 476=c4d2 477=a4b4c2d1
478=a3b2c4d2e1f0 479=a4b0c4e1f3 480=a1b3c0d1e2 481=a0b2d2e0f4 482=a0b0c5d3e2f1 483=a3b2c2d4e0f0
484=a5b0c5d5e5f2 485=a3c0d1f3 486=a1b5d1e2f4 487=a5b1c0d0e5f4 488=b4c5d1e4f3 489=a2b5c3d0e0f4
490=a2c1d1e3 491=a4b1d3 492=a5b1d1e2f1 493=a5b1c3 494=a0b2d0e5f3 495=b4c3d0e1f5 496=a2b5c3d4f0
497=a2b0c4e5f4 498=a4b0c1d4e2f1 499=a0c2d2e4f3 500=a3b3c0e3 501=a5b5c2d4e3f4 502=a3d3e2f5 503=b5c5d2
504=c5d0e1f3 505=b1d3e3f3 506=a4b3c1d2e2f1 507=a1b0c1d2e5 508=b0c3d4f1 509=a5b4c1e5f3 510=a0b0d0e1f4
511=a5d2e4f2 518=a1b4c4d1e1f3 525=c0d4e0f1 539=b5d5e5f0 540=b1c5d3e4 541=a4b2c0e0f3 542=c4d3f1
543=a4b5c5d4f4 544=a5d3f4 545=a3b3c2d5f0 546=a1d4e2f0 547=a3c3d4e2f3 548=b1c5d2f3 549=a3b1c0d4e2f0
550=a5b3c3d5e1 551=b0c2d0e5f3 552=a4b0c3d2e0f1 553=a5b5c3d5e4f0 554=b1c2d2e5f4 555=a2c0d5f2
556=a5b1c2d1e1 557=a4b2c2d5e4 558=a5b5c2e2f2 559=a4c1d2e2f5 560=a5b4c2d5e3 561=a5b5d3 562=a3c3d4e1f3
563=a0b4c0d5e5f0 564=a3b3c1d5f3 565=a4b0d3e1 566=c3d0f0 567=a3b0c4d3e1f3 568=a1b5c4d2e1f3 569=a4b2d5e1f2
570=a5b2c3e4f0 571=a4b1c5f0 572=a1c5e1f4 573=a4b1d3 574=a3b1c5e0f0 575=a5b4c2d3e1f0 576=b4c2f3
577=a5b0c3d2e1f2 578=a4b1c2e0 579=a5b2c4d3e4f0 580=a0b2c3e4f5 581=a3b4c2d3e3f5 582=c0d0f5 583=a4b3c1d3f3
584=b0c5d1e0f4 585=b4c5d3f0 586=a3b5c4d3e5f2 587=a0b2c2d1e0f5 588=a4c2d3e0f2 589=a0b3c0d4 590=a1b3d4f0
591=b4c2d4e4f1 592=a5b2c0d0e1f4 593=a1b1c5d1e1f4 594=a2b4c5e4f2 595=d5e3f0 596=a1b0c1d4e3 597=a3c3d2e3f4
598=a4c4 599=a3b0c1d2f4 600=a2b1c2e3f0 601=a3c2e3f1 602=a4c5d0e3f3 603=a5b0c5d1e1f1 604=a3b0c2d0e1f5
605=a0b5c0d1e5 606=b1c5d4f0 608=a2b1c2d3e4f4 609=a2b0c2d0e3 610=a2b4c4e4 611=c2d1e2f1 612=a1b1c3d5f1
613=b2f2 614=a0b3c0d2e1f4 615=c0d4e1 616=a1b0c2d1e4 617=a5b4c4d2e1f5 618=a5b0c2d5f0 619=a4b3d5e4f2
620=a3b3 623=a5e1 624=a3b0d1e3f5 626=a1b4c3d2e3f3 627=a3b0c5d0e3 628=a1b3c0e5f3 630=a3c5d5e0f3
631=a4b3c0d1f0 632=a4d0e2f1 633=a5c3d4e3 634=a2b3e3f3 635=a5b3d1e0 636=d4e3f3 637=b2c3d0e3f2 638=b2c5d0f4
640=b4d2 641=a0b2c5d1f4 643=b2c3e0 644=b5c1d3f3 645=a2b1c5d4f1 646=a4b4c0d0e3f2 647=a2b2c4d2e2f5
648=a2b5c2d4e2f4 649=a3b4c1d5e2f0 650=a2b2c5d5e0f2 651=a3b5c3d5e5f1 652=a2b3c0d1e0f3 653=b3c4d3e1f0
654=a2b3c0d5e0f5 655=a1b5c1d3e1 656=a0b5c0d3e3f1 657=a0b2c1d1e2 658=a4b5c1d3e5f5 659=b2c4f1
660=a2b4c5d5e3f5 661=a4b0d3e3 662=b1c1d2e1f0 663=a4b4c1d5e4 664=a5b3c1d2e5f5 665=a4c0e2f4 666=c0
667=a3c0d3e1f2 668=a4b2c5d3e0f3 669=a1d5e5f4 670=a0c3d5e0f0 671=a4d4e0f4 673=a1b3c2d5f3 674=b4d2e4f4
675=a5b4d5e5f4 676=a0b0c3d4e2f2 677=a2b3c1e0f4 678=a0b3c0d2e3f3 679=a5b5c5d2e4f3 680=b0c3d5e1f5
682=a1b2e1f5 683=a1b4c4e3f4 684=a3b4c0d0e5 685=a1c3d2e0f4 686=a1b2c1e4f4 687=a1b1d2e3f5 688=a2b2c5d0e2f3
690=a0b4c4d0e5f3 692=a4c2d5e2 693=a4b4c2d3e4f3 694=a3c0d3e5f5 695=d0e4f0 696=a1b2c5d1e0f1 697=b0c4d3f4
699=b0c3d3f3 700=a1b0c4d4e4f3 701=a0b4c2d5e2f3 702=a2b5c0d1e4f4 703=a5b4d1e5f5 704=a4b5c0d5e5f4
705=a1c2d1e3f3 706=a0b3c3d3e3f1 707=a0b4e0f4 708=a0b3d0e2f4 709=a0c0d3f4 710=a5b3c1d2e0f2
711=a2b2c2d0e5f3 712=b4c2d5e5f5 713=b4c0d3f3 714=a5b3c1d2e1f0 715=a2b0c3e1f4 716=a0b0c0d3e1f1
717=a0b5c1f5 718=b1c4f3 719=b1c1d5e1f0 720=b3c0e3 723=a0b4c0d4e2f5 724=a3e4f2 725=a2b3c1d1f5 726=a4e3f0
727=a4b3c2d0e2 728=a2b3c5d1e1 729=a4b4d4e5f4 731=a0b5d5e0f3 746=b1c4d5e0 747=a1b2c2e2f2 748=a4b4c1d0f3
755=a2b3c4d0e1f3 756=a5c2d0e0f4 757=a0b1c2d1e5f3 758=a1b2c4d0e2f3 759=a4b3c3d3 760=b5d4e5f0
761=a2b5c2d0e4f3 764=a1b2c2d0f5 765=b2c5d0e2f2 766=a2b4c3d0e2f3 767=a5b3c1d3f4 768=b3c1d4e3f4 769=a0b5d4
770=b0c4d4e4f0 771=a0b5c1d4 772=a3b3c4d2e5f4 773=a2b2c1d1e2f5 774=a3b1d0e4 775=d4e1f5 776=a4c4d1e1f0
777=a1b3d4e4f0 778=a2c3d4f4 779=a2b1c0d0e3f3 780=a3b5c2e5f3 781=a2c1d2e5f5 782=b4d2e3 783=a0b1c4d0e0f5
784=a4d5e5f4 785=a1b3d5f0 786=c5e1 787=a3b4c2d3e2f1 788=b3c2e0f2 789=b0c0d5e2 790=a1b2c3d0e3f4
791=a0b4d5e4f0 792=a3b0c0d0f4 795=a0b2c0d0e0f5 796=a5b0c3d5e0f4 797=b4c1d1e3f0 798=a2b1c4e2f0
799=a2b4c2d3e1f3 800=a3b2c2d2e2f4 801=a0b2c2d1e1f1 802=a1b2c0d1e4f3 803=a4b1c2d1e0f4 804=a3c2d5e3f2
805=a4c1d3e1f2 806=a3b0c5d4e1f4 807=a1b2c3d2e0f2 810=a0b2c1d4e5 814=b0c4e3f0 836=a4b0c3f5 853=a1b2c1d1e1
857=b0c5d4 859=a5c1d5e3f3 864=a2b5c0d0e5f3 868=a4b3c2e4f4 872=a4b4c0d4e0 876=b2c3d5e3f1 883=a3b3c0d1e3f5
891=a1d5e4 896=a2c2e0f2 911=a1c5e3f5 916=a5b3e0f5 917=a1b3c0f1 918=c3d3e3f1 919=a4c5d5e0f5 920=a1c2d3e4f3
921=b5c1d5e5f5 922=a4b0c2e2f3 923=a2b0c1d2e3 924=a1b3c1d3e2f5 925=a1b1c1d0e0f3 926=a5b1c3d3e1f4
927=a4b3c3d5e5 928=a5b4c2e4f2 929=a5b4d4e4 930=a2c4e1f3 931=a0b4c1e2f5 932=a5b3c2f3 933=a1b0c3d3e4
934=a0b4c1d0e2f3 935=a0b3c1e1f5 936=a2c2d1e5f3 937=a2b4c5e2f5 938=a1b5c2e3f5 939=b2d3f4 940=a3b3c5d1e5f1
941=a3e5f2 942=a3b0c3f0 943=a3b1c2d0e3f4 946=a4b0c3d4e3f3 948=a2b3c4d4e0f4 952=a2c3f0 954=b1c0d4e0
961=b1c3d5 962=a1c2d1e1 963=b1c5f5 966=a0b3c5d1e2f5 970=a2b4c5e4f3 971=a2b4c2d2e3f4 972=a0d5e3f3
973=a5b0c4e1f0 974=a2b2c1d4e2f0 975=a4b4c0d4e4f4 976=b3c1d0e3f3 977=b4c2d5e4f4 978=a1b1c4f3
979=a2b3c2e3f5 980=a1b4c2d3f5 981=a2b3c3d2e3f4 982=a0c1d5e2f0 983=a1c3d0e0f4 984=a3b5c3d4e0f3
985=a5b1c0d2e1f3 986=a2b4c5d1e3f3 987=a1c4d2e5f3 988=a1c5d1e2f3 989=a2b2c3e4f5 990=a2b3c1d0e2f0
991=a2b0d3e5f3 992=a2b3c0d2f2 993=a4c4d5e5f1 994=a3c5d0e1 995=b0c2e5f5 996=c1d5f4 997=a2b4c1d5f5
999=a1b2c0d3e3f5 1000=a1b1c4d1e0f5 1001=c2d1f2 1002=a0b0c5d0f4 1003=c4d1e5f3 1004=a5b3c2d4e5f5
1005=c1d3e4f4 1006=a3c1d2e3f0 1007=a3b5d2e3 1008=a1b5c0d3e4f2 1009=a0b3c2d1e1f5 1010=b0c3d3e4f2
1011=a1b0c4d0e2f5 1012=d1e4f0 1013=a5d2e5 1014=c4d1e3f5 1015=b4c4d0e3f4 1017=a1b5c1d2e3f4 1018=a0b1e2f2
1019=a2b2c2d4e2f1 1020=a0b2c5d5 1021=a4b1c5d2e1f1 1022=a1b4c1d1e5f5 1023=a0b1c3d2e0f4 1028=a1c2e0f2
1032=a0b4d4e5 1039=a2b1c1d0f3 1058=a0c4d3e0f4 1065=a2b3c0d3e5f0 1073=a3b2c5e4f3 1091=a2b2c5d2
1105=a0c1d4f5 1106=a5b5c2d0e5 1107=b4e5f5 1108=a0c5d3f1 1109=a0b1c0d4e3f3 1110=a1c4f4 1111=a0d0e1f5
1112=a2c0d5e2f5 1113=a1b4c1d0e3f3 1114=c1d2f4 1116=a3b4c4f1 1117=a0b2c1d3e0 1118=c0d2f5 1119=a3c3d4e4
1120=a5b4c1e1 1121=a2b3d0e5f1 1122=a3b2c3d5e5f0 1123=a2b4c2d5e2f0 1124=a4d2e3f5 1125=a1b0c0d2e4f3
1126=a4b0d5e2f3 1127=a2c3d0e4f4 1128=b5c1d1e2 1129=a2b3c0d4e3f1 1130=a1b4c0d2e0f5 1131=a0b4d2e0f3
1132=a5b0d1e0f5 1133=b4c2d1e2f4 1134=b2c3d2e1f4 1135=a2b0d1e3f5 1136=a3b1c0e0f3 1137=b2e0 1138=a3b0c5d5f0
1139=b1d1e4f4 1140=a3b4d2e5 1141=b1c5d3f5 1142=a3b1c4e4f0 1143=c4d2e4f5 1144=a3b1c5d3e4 1145=a5b2c5d2e2f3
1146=b5e1f3 1147=b4c2d4e3f0 1148=a3b1c2d1e2f3 1149=a0b3c5e0f4 1150=b4c2d1e1f5 1151=a3b2d3e0
1152=a5c5d0e4f4 1153=a3d3f5 1154=a5c2d1e1f1 1155=a5b3c1f5 1156=a5b0c3 1157=a4c4d1e3f4 1158=a4b1c0d0e0f5
1161=b2c4e1f2 1186=a1b4d0e5f4 1189=a4c2f0 1193=a0d2e3f3 1197=b4d2e3f1 1203=a5b3d0e0f0 1211=b1d0e1
1213=a1b2c1d3e1f2 1214=a4c0d3f3 1215=a2b0c1e5 1216=a3b3c5d5e3f1 1217=a2b5c2d5e5f3 1218=a2c1d2e3f5
1219=b1c5d1e0f3 1220=a3b2c3d2e3f5 1221=a5b4c1d0e3f0 1222=a3c0d2f0 1223=a5c0d5e5f3 1224=a2b2e3f0
1225=a3b5c2d4e0f2 1226=a4b2d3e3f2 1227=a4b1c1d5e0f2 1228=b4c1e0f4 1229=a0b2c0f5 1230=a3b0c4d0e2f1
1231=b0d2e0 1232=a5c2d3e3f0 1234=a3b1c1d1 1235=a1b1c0f5 1236=a5b2c2d2e1f3 1237=a5b1c4e3f0
1238=a1b0c3d2e2f4 1239=a5b2c4d1f1 1240=b5c2d0e4f2 1248=a4d2e3f1 1249=b5c0f5 1251=b1c3d4e5f0
1257=a5b5c0e2f2 1258=a0b3c5d0e3f5 1291=a1c3d3e2f2 1296=b0c3d1e2f5 1310=b0c2d4f5 1319=a0b4c0d0f1
1321=b1c3d4e4 1322=a1b2c4d3e1f5 1323=a2b4c1d3e4f0 1324=a1b1e5f5 1325=a2b3c3e5f5 1326=a2b5e5
1327=a3b0c5d3e0f5 1328=c4d1e1f3 1329=a3b1c4d1e0f2 1330=a0b0c4e2 1331=b0d1e5 1332=a2b5c1d2 1333=a4b0c4d3e2
1334=a3b0c4d4e3f2 1335=a5b5c4d3e4f1 1336=b5c1e5f4 1337=a4c3d5f2 1338=b4c4e5 1339=a1c5d0e4f3
1341=a4b0c3d4e1f4 1342=a4c1d0e5f2 1343=a3b1c2d3e2f2 1344=a1b3c5d1e0f3 1345=a0b4c4d0f0 1346=b0c4d0e0f3
1347=a0b0c1d2f4 1348=a1c1d5e5f1 1349=a3b4c1d5e3f4 1353=a5b3c0d3e4f4 1362=a5b1c3e2f0 1370=a4b0d0e0f2
1371=a1b0c0d1e5f4 1375=a0b1c3d0e2f3 1376=a1b5c0d1e3 1377=a0b1c4d1e2f4 1378=a5b2c2d4e2f2 1379=a5b0c3d1e5f1
1380=a5b0c4d4e2f4 1381=a0b0c0d1e4f3 1382=a4b3c3d4f0 1383=a3c5e0f4 1384=a0b5c3e0f4 1385=b2c2d4f0
1386=a5b2c3e2f4 1387=a5b4d3e3 1388=b3c4d4e3f2 1389=a4b0c5e0f0 1390=a3c3 1391=a0b1c5d2e2f5 1392=a5b3d0e5f3
1393=a1b1c3d4e5f3 1394=a0b3c2d5e4f4 1395=a1d5f1 1396=a4b2c5d4e3f0 1397=a4b5d1e1f0 1398=a3b5c0e3f2
1399=b0c1d4e2f0 1400=c2d0e3 1401=a3c3d0e5f1 1402=b4c5d3e4f2 1403=b4c5d0e2 1404=b4c1d4e4f3
1405=a5b0c4d3e0f5 1406=a4b0c5d5e1f4 1407=a4b1c3d4e2f4 1408=a4b0c3d5e0 1409=a2b2c3d2e0 1410=a2b0c4d5e1f2
1411=a0c2d0e3 1412=a5b5d5f4 1413=a3b4c0d2e2f0 1414=b0c4e4f1 1415=a3b2c0d5e0f1 1416=b1c5d3e2f3
1417=a3c5d2e2f1 1418=a2b1c2d3e1f0 1419=d4e5f3 1420=a4b2c4d2e2f1 1421=a1b5c0d5e1f4 1422=a0b4d2e4f5
1423=a3b0c4d5e0f4 1424=a1b0c3d1e0f3 1425=b5c4d5e5f4 1426=a0b3c4d1f1 1427=a2b4c4e2f4 1428=a0b4e1f0
1435=a3b5d0e5f5 1440=b2d4e1f3 1445=a5b3c0d1f4 1453=a0b1c5d4e0f2 1454=a0c0e1 1455=a5b5c1d3 1491=a4c4d3e0f3
1495=a0b5c2e3f0 1514=a5c4d1e5f0 1515=a4c3d4e5f1 1530=a3b1c3d4e4f2 1532=a0b2c3d3f1 1534=a1b5c1e4f0
1537=a3b4c4e5f4 1538=a1b2c5d0e1f5 1539=a0b4c4d1 1540=a2c1d4f1 1541=a5b0d0e5f3 1542=a2b4c2d0e5f1
1543=a0b3c2d3e4f1 1545=a3b1d3e5f0 1547=a1b3c2d4e2f3 1548=a2c4d2e1f5 1549=b2c4d1e2 1550=a2b5c0d3e5f0
1551=a3b5c0e5 1552=a5c4d5e1f3 1553=b0c5d4e0f3 1554=a1b3c1d4 1555=a2b5c3d1e2 1556=a3b2c3d1e1f2
1557=a2b2c4d4e0f1 1558=a1b0c5d0e0f5 1559=a2b1c3d2e2f3 1560=a0b1c0d2f3 1561=a1b5c5d2e2 1562=a5b5c3e4
1586=a4c0d2e0 1588=a5b4c0d4e1 1591=a1d2e2 1599=a0b5c2d0e5f4
@ L1610 L1611 6 660 b11e2c7758eb1be597583c32f85f6d5ede1d53d0ab2ccb30daaf1b77cb51edfa
600=f5 978=c5 1220=b3 1231=a2
@ L1609 L1610 6 126 ad5871e5929c2a07e8b546cc19bf52472d256f1d7368779ac17d033b4f411f35
950=f4 979=b4f3 1380=a2
@ L1608 L1609 6 1219 d07b5253665f0155bcdd8b8d70a4438833a3582efc7b41f41e0eddb22f2e704b
27=d3e5 105=e0 238=d5 269=b4 348=b2c4 416=c0e0 430=b1 432=b3e3 486=a2 508=a0f4 540=d2 556=a2 586=a4
597=d0e4 599=f0 653=b1d2 656=b4 673=f3 685=d0 712=b4d0 756=e5 932=b3 941=b3 974=d2 977=b4c1 985=d1e2
1004=e1 1013=a1e0 1063=c3 1119=e3f4 1156=b3d2e2 1216=b3c5 1225=b3 1229=a0 1232=a4 1335=a5 1379=c1 1406=d0
1408=a1d2f5 1537=c4
@ L1607 L1608 6 1342 765dbfbabd0fa89115113c3ad2ebc73aae8cc9742dfb89a405eccf7e070721ae
234=a2 269=b3 486=a5 609=d1 723=a1 783=a0 789=c4 1013=a5e3 1119=b4f5 1225=b4 1335=a1 1535=d0
@ L1606 L1607 6 17 7fa0e4c59f2c5be2c4d04630bfd911f973d4581c3587f80bce6c95bb99c75782
7=a1b3e1 13=c5e5 15=b4c5 16=a1b2d3 17=b2e0f0 21=b3c0e1 26=a5b1d2e1f3 56=a1c3d2 59=a2c4 86=b3e3 113=a1d1
115=a1b4d0e3f4 120=a5e3f0 124=a0e3 132=b4d1e3f5 147=e2 160=a2b1c0d0e4f3 162=a3e3 165=a0b2c4
178=a1b1c5e5f5 214=c0 216=a0b1e4 225=e3 227=c3d5e3 233=b0e5 234=a0b3c2d3 237=b3c2d4e0 264=b0 268=a4d4
272=a3b4c5d1e3 279=b1d1e2 281=a1b3d4e4f4 292=b0c4e0 293=a2 306=e3 314=b4c1d0e5 315=a2b2c3d4 316=b1e0
319=a5b5d5 326=a0c2 327=a0d4 331=d4f4 340=a3d5e4 344=a1c1f4 379=b3c2e5 380=d2 384=a0 387=a5b3c4d4e5f2
405=b3e4f2 411=a3b2d2e2 414=a5d4e5 415=a1b4c1d1e5 431=b4e1 432=d0e4 436=c3d1 440=b2 446=e3 448=a2c2d0
460=a2c2d2e3f5 463=b5 466=a1c1d4e3 471=b3e4f5 481=b5c3f3 485=b4c4 486=a4b2c2e0f5 488=c4d0 492=c2d5
504=a2c2d3e5f2 507=a1b3c5d2 539=d0 548=b0 552=f2 555=a4b5c4e1 563=a1b2d4 571=b3c0 578=a3b1c1d0e2
585=a1c3e2 595=b5d5e2 596=b0d3e0 598=f4 606=c1d1 608=d0 612=a3b1c2d1e2f3 613=b3e3 626=a0b4c4d5 628=a5d4
632=c1e0 634=a2b3e5f4 636=a0 639=c3 645=a1d1e3 652=b4d5e4 655=d5 660=a2b5d2 670=a0c1f0 672=f4 675=a2b4e1
680=a2b1c5f5 682=a5c1f2 684=f3 687=b2c3d5e0 698=b3c0e1 700=c2e3 706=b1 707=c2d5 711=a2f4 722=a0b2c4d3e1
724=b4c4e4f3 755=a0b4c2d1e2 764=b2 765=a3c2f3 776=b4c3 782=b4c4 785=a4d0e2 788=b3c3d1f5 797=a0b4e5 856=a4
888=a4c2d0f5 908=a2b1c2e4 922=b4 928=a3f1 929=a1d4e2 931=b4c4e4 945=b2f1 949=f5 967=d1 968=d1 971=d3
973=a1c3e0f4 974=a4c1f5 976=b3d5f2 978=b3c2d3 981=a1b3c5d1 982=a0e5 983=a0b2c3d0e5 984=d0e5
1001=a0b4c1d0e2 1006=a2b2c5d4e2f4 1011=c5d0e1 1012=b3c1 1019=e4 1036=b4c0d2 1055=a1d2e1 1062=c0
1102=a4b1d0e0f3 1110=a3b2e2 1118=a3 1121=a1b1c1 1124=a0d2 1130=d3 1131=c4d3e0 1136=b4 1145=b3e1 1155=a2
1211=a5b5c1 1212=a4b3d2e2f1 1214=f2 1215=a3c1f3 1224=a4c5d1e4 1228=a2 1230=a1f4 1318=a0c3d2e5 1323=b5
1328=b1c0e0 1334=a2c3d2e3 1340=d5e4f1 1377=c3d5 1383=c2d5f3 1389=d1e2 1404=d5 1406=a4c4 1418=a2b2d1
1435=a0 1450=e2 1486=c5e1 1533=a0c4d5e4 1534=d1e0 1535=c0d2e0f3 1542=b2c4d1 1548=a3d5 1549=a2d5e3f5
1552=b3e5 1555=a1b3d4
@ L1605 L1606 6 488 957e461e23e494d66430196afc402ff3f3055a5f9eaa5e1b8da98f12bb36d42d
21=b4e2 26=e0 53=c0 59=a1c1 86=d0 104=e5 120=e1 147=e3 156=a2b3f5 162=a2f3 178=f4 214=f3 225=d2e5 227=e1
301=a0 306=e1 314=c2 316=b0 319=e4 339=d0 344=a0d0e1 379=e0 405=d3 429=b2 431=a2b2c4d2e3f5 432=b1
436=a0c2d2f5 459=b1 460=a5c3d0f3 486=a0b4c1e4 491=a5 503=a1 506=c1d5 551=f4 575=b2 584=e0 599=e2 638=a1e2
670=c3e3 671=f3 674=b1 684=e3 697=c2 705=b2 721=d2 763=b3 775=b1c4f4 787=b4d2f4 912=e4 920=c3 977=a0c0d0
981=f4 1011=b4 1018=e5 1120=b4 1123=a3c0 1154=d5e0 1230=a1 1231=b1 1327=a4 1333=e1 1382=a2d3 1403=d2
1405=e2 1434=d2 1534=a5e1f4
@ L1604 L1605 6 319 4c11221f992817d1cd07e74a4e98044c215e4019fc15dd366959cdcaa6b932b8
316=b1 338=d5 431=b3
@ L1603 L1604 6 1598 eb1665f085460e727fcff7bf40a4fe2e4c8f7a20b320b241c8de665b9ff8b7c0
1=b5c0e4f3 2=a2b0c2d1e5f3 3=a3b5c1d0e1f3 4=a2b3c2e1 5=a5b5c2d3e4 6=a5b3 7=a3b4c0d3e3 8=a2d3e3f0
9=a3d0e5f1 10=a1b3c4d4e1f4 11=a5b0c2d2f5 12=a2b1c5d0e0f1 13=a3b1c4d0e4f1 14=a5b0c4d4e2 15=a3b5c3d3e1f0
16=b1c3d4e5f3 17=a5b3d1e3f1 18=b3c2d1e4f2 19=a4b4c1d0e5f3 20=a2b5c2d0e4f3 21=b2d3f3 22=a0c3d2f3
23=b1c4d1f0 24=a1c0d2e2f4 25=b3c1d4e0 26=b3c5d3e1f2 27=a1b4c0f3 28=a3c3d2e2 29=b3c0d4e4f2 30=a4b5c0d3e0f5
31=a3b2c5e0f4 32=a2b0c4d2f5 33=a2b1c4d1e1f3 34=a5b3c3d5e3f4 35=a3b3c1f4 36=a3b2c1d1e4 37=a3b2d4e4f5
38=b5c1d4e4f0 39=a3c0d4e3f3 40=b2c2d5e0f3 41=a2b2c1e0f2 42=a3b3c3d0e1f4 43=a4b4d4e3f5 44=a5b4c2e1f1
45=b3d2e1f4 46=a5b3c0d2e3 47=a0b1c1d0e5f5 48=a1b4c4d2e5f1 49=a5b4c0d1e2f3 50=b3c1d4e1f4 51=a5b3c5d5e5
52=a0b0c5e2f4 53=a5b1c1d5f0 54=a0b3c2d3e4f1 55=a4b4c3d3e3f4 56=a4b2c5d3e0f3 57=a0b3d4e3f2 58=a5b2c1d4e5f0
59=a5b3c5d1e5 60=a3b0c5d5e0f3 61=a5b3c1d0e3 62=a1b1c1d5e4f5 63=a2b1c2e5f4 64=a4b1d1e2f2 65=a3b1c0d2e2f4
66=a2b4c2d2e0f2 67=a3b3c1d3e3f5 68=a3f2 69=a1d4e2f0 70=a3b1c3e4f0 71=b4c5d5e5f5 72=a2b0d2e3f3
73=a3b0c5d2e4f5 74=a1b3c3d2e0f5 75=a5b4c0d0e4f0 76=a2b2c4d2f2 77=b4c5d4f5 78=a5b4c2e5f3 79=a3b2c5d5e4f3
80=a0c2d5f3 81=a1b4c4d5e2f5 82=a2b3c2d0e3f3 83=a3b2c1d5e1f5 84=a4b3c4e3f1 85=a2b2c2d4e2f1 86=a2b4d4e2f2
87=a1b3c2d1e5 88=a0b4e0f1 89=a3c3d4 90=a1c4e4f3 91=a2b0c5d1e4f1 92=b5c5d5e1f2 93=a5b0c5d5f5
94=a2b0c3d2e4f2 95=a5b3c4d4e5f2 96=b2c1d2e3 97=a3b2c0d5e0f1 98=a2d1e2f4 99=a3b3c2d2e2f5 100=a5c2d2e1
101=a1b5d0e5 102=a2b2c5e3f0 103=a4b2c4e3f2 104=b2d4e3 105=c0d3e3f0 106=b2c4d5e5f3 107=a3b4c1d2e0f5
108=b3c3d2e1f5 109=a5d1f0 110=a5b2d0e2f4 111=a2c2e3f4 112=a1b3c5d1f4 113=b5c4d2e1f3 114=a1b5c0d5f4
115=a0b0c2d5e5 116=a3b5d4e5f4 117=a3b2c4d0e3f3 118=a5b1c4d0e3 119=b2c4d3e3f5 120=a0b1c2e0
121=a2b5c4d4e3f3 122=a2b3d1e5f4 123=c4e1f4 124=a1b2c5d5e2f1 125=b1d5f2 126=a0b2e0f4 127=a0b0c1d2e4
128=b5c5d4e4 129=b3c5d3e4f5 130=a0b4d2e0f3 131=a3b3c0d1e1 132=a4b2e4 133=a4b3c2d5e3f5 134=a5b1c3d5e5
135=a4b1c2d3e0 136=c2d4e3f4 137=a1b4c5d3e2 138=a0b1c1d1e4f4 139=a0b1c5d5e5 140=a1b2c2d0e4f5 141=b4c2e1f0
142=a2b4c3e0 143=a5b0c2d0f4 144=a5b4c5e0 145=b1c4d0e5f2 146=a5b5c2e5f0 147=a3b2c4d3e5f1 148=a3c0d1e3f2
149=b0c0d3f0 150=a1c5d5e1f5 151=c5d4e3f5 152=a5b1c5e2f2 153=a4b3c2d0e2f2 154=a0b4d5e5 155=a0b5c2d3e1f2
156=a3c3d4f1 157=b1d2f3 158=a5c1d4e4f5 159=a0c1e1f2 160=a5b2c1d3e2f1 161=a4d0e0f2 162=a3b2c0d0e4f2
163=a2b2c3e3 164=a1b0c1d4f4 165=a1b5c0d3e4f2 166=a5b0d5e5f3 167=a0b0c2d1f4 168=a2b1c4d0e2f3
169=a4b0d3e4f3 170=b4c2d3e3f3 171=a0b0d0e2f0 172=b1c3d2e1f5 173=a2b4c5d1e3f3 174=a3b5d2e2f1
175=a2b5c1d0e3 176=a4b4c2d1e0f0 177=a4b1c5d5e0f5 178=a4b4c0d0e3f2 179=a5b0c0d4e5f5 180=a1b4c0d3e0f5
181=a0b3c5d1e2f4 182=a0b4c3d1e3f3 183=a2b1d2e1f4 184=a4b4c0d1e1 185=a0b0c3d0f2 186=d3e2f3 187=c4d5e5f3
188=a4b5c3d2e1f4 189=a1b2c1d0e2 190=a5d5e4f1 191=a5c2f5 192=a2b4e3f5 193=a2c3d0e0f3 194=a4b1c0d5e3f0
195=a4b0c0d4e5f2 196=a5b2c1d1e3f2 197=a3b5c5d2e5f4 198=a1b2c1f4 199=b4c3e2f5 200=a0b5c2d5e3f0
201=a1d1e3f4 202=a5b4c5d4e2f0 203=a5b5c4d0e2f3 204=c5e2f2 205=a1b4c2 206=a0b4c5d3e1f5 207=a2c3d5e3
208=b5c1f5 209=a0b3c5d2e4f2 210=a3b5c0e1f5 211=a3b0c3d5e2f4 212=a3b5c4d3e5f2 213=a1c0f3 214=a5b5e3f4
215=a3b0c4d2f0 216=a2b4c0d4e3f4 217=b4c4d5e3f0 218=a4b5c0d3e5f3 219=a4b4d4e2f3 220=a2c1d5e5
221=a4b3c5e1f3 222=a2b3c5d0e5 223=a1b4c3d4e5f0 224=a2b1c0f5 225=a5b2d1e1f0 226=b1c1d2e5f4 227=a5c5d2e4f2
228=a0b0c1d0f3 229=b3d0e5 230=a5b0c2d4e1f3 231=a1b5c2d0e3f5 232=a3b5c2d0e3f1 233=a4b3c2d5e2f1
234=b1c4d0e0 235=a2b1c3d0e5f0 236=a2b0c3d1e1f4 237=a5b1c3d2e3f2 238=a0b2c5e1f0 239=a1b2c2d4e5f4
240=b0c4d3e3 241=b5d4e1f0 242=a3b2c4d5f4 243=a1b2c0d1e4f3 244=a5b1e2f5 245=a5b5e1f4 246=a5c0f5
247=a5c5d1e2f4 248=a5b4c4d3f4 249=a4b0c1d0f1 250=a2b1c1d3f5 251=a5b5c4d1e1f2 252=a2b1c0d3e3f2 253=a2c1e4
254=b3c0d0e3f0 255=a2b5c3d2e5f1 256=a2c2d5e5f2 257=a3c5d0e4f0 258=a1c4d3f3 259=a4c1d4e2 260=a1b2d5e3f0
261=b2c4d5e4f5 262=b2c3d5f5 263=a3b1c3d3f5 264=a5b3c2d5e4f3 265=a5b2c2d5e5f1 266=a1b0c0d4e1f5
267=a0b3d4e2f0 268=b4c5d5f3 269=a0b1c4d5e4 270=a1b0c2d5e2f1 271=a1c5d5f0 272=a5c1d2e2f4 273=a5b3c5d2e0f5
274=a5b3c3d4e1 275=a4b1c3d1e3f5 276=a5b0c1d5f1 277=a0b0c0e0f4 278=b5d2e5 279=b4e5f2 280=a4b3c4f0
281=a3b4c2d0e0f3 282=a4c0d5e2f4 283=a4b3c5d0e1f0 284=a5b5c0d5e3f5 285=a1b4d1e4f1 286=a2c0e3
287=a1b3c4d2e5f4 288=a0b3c1d2e3f3 289=a1b4c4d2e3f0 290=a5c3d1e3f0 291=a0e2f4 292=a0b5c5d1e3f1 293=a0d0e5
294=a0b2c5d0e4f1 295=a2b3c3d3e2f4 296=a4b1c1d0e0f3 297=a5b4c2d1f5 298=a2d3e2f0 299=a3b4c2d4e1f5
300=a4b4c0e5 301=a2c0d0e2 302=a0b2d3e3f2 303=a0b0c1d5e0f5 304=a2b2d1e2f5 305=a3b0c0d1e1 306=d2e5
307=a0b3c1e0f1 308=b0c2d4e0 309=a1b2c5d3e4f0 310=a1c0f2 311=a0b1c3d1e1f0 312=b3c5d4e5f5 313=d3e1f0
314=a4b1c5d4e4f3 315=a3b0c1e1f0 316=a1b0c2d1e4f5 317=a0c2d4e1 318=a0b5c5d4e2 319=a0b3c2d0e1f3
320=a5b1c3d4e0 321=a1c5d3e5 322=a0b4d4 323=b1c0d5f5 324=a3c2d1e5f5 325=a2b1c3d0f3 326=a1b5c5d0e1f4
327=a0b1c3d5e0 328=b3c1d2f1 329=a2b1f2 330=a3b2c5d3e2f5 331=a4b2d0e0 332=b4c3d0e5f2 333=a2b3c5d5e2f3
334=a5b3d3e5f1 335=a1b4c0d5e3f1 336=a4b4d2e4 337=a2b1c4e2f0 338=a1b1c4e5f4 339=a1b1c3e1f1
340=a1b1c5d5e3f2 341=b5c4d5e0f2 342=a1b5c4d3e3f2 343=a4b4c2 344=a2c3d3e5f0 345=b4c3e0 346=a4b5c0d5e1f1
347=a2b5d1e4f4 348=a4b5c4d5e4 349=a2b4e2f0 350=a1b0e0f4 351=a3b4c3e0f2 352=b3c0d1e4f3 353=b1d4e3f3
354=a3b5c5d4e5f0 355=a0b4c1d1e1f2 356=a3b4c1d5e2f0 357=a4b5c5d4e3f1 358=a3b2c4d1e5f2 359=b3c2d1f5
360=a2d0f4 361=a4c4d1e1f4 362=a4b4c3d4e1f4 363=a2b0d4e0f1 364=b3e0f1 365=a3b3e1f1 366=a0b5c4f4
367=a5c4d1e3 368=a4b2c5d0e1 369=a3b3c4d0e3f5 370=a4b2c0d1e0f2 371=a1b1c2d1e1 372=b5d2e1f2
373=a3b0c0d1e5f0 374=a1b2d1e3f5 375=a0b2c1f5 376=b5c3d2e0f3 377=a0b0c1d1e2f1 378=b1c4 379=a4b0c1d4e2f1
380=b1c5d1e4f2 381=a2b4c3e5f4 382=a4b0c3d4 383=c2d1e5f5 384=a0b1d2e1f1 385=a2b2c0d1f4 386=a1c0d1e2f5
387=a3b1c3d5f3 388=a2b1c4d4e4f2 389=c1d3e1f2 390=a1b1c2d4e2f5 391=b3c2d3e1f5 392=a2b5d0e0 393=a2c3d1e5
394=a3b2c4d2e1f0 395=a3c2d1f3 396=c3d3e3f2 397=a1b0c0d1e5 398=a3c4d5e0f4 399=a0b2c4d4e1f2
400=a3b0c4d0e2f1 401=a3b5c4d0e0f4 402=a2b5c2d3e0f1 403=a5b0d0e2f2 404=a0b5c1d0 405=a4b0c2d0e3f0
406=a4b4c5d4e1f2 407=a3b5c1d2e3 408=a4d0e5f4 409=a4b4c4d3e1f1 410=a4b3d4e4 411=b5c0d2f4 412=a5b5c3d0e1f1
413=a4b5c1d1e1f0 414=a2b1c4d2e0f0 415=a4e1f2 416=a1b4c4d1e1f3 417=a1b1c0d0e5f4 418=b3d5e4f1
419=a1b5c5d1e4f2 420=a2b3e0 421=a3c3d1e0f0 422=a0b4c4d3e3f3 423=a5b4c4d4e4f3 424=a0c2d3e4 425=a1b0c1d0f4
426=a3b0c5d4e1f4 427=b0d2e2f1 428=a3b0d2f3 429=a1b5c4d4f5 430=a3b3d3e4f3 431=b2c5d1e1f2 432=a5b4c4d2e1
433=a0c3e4f2 434=a0b1d2e0f2 435=b1c1d5f4 436=a5b1d4e2f3 437=a2c0d1e2f0 438=a1b1c5d2e0 439=a3b3c3d5f5
440=a5b3d0e2f1 441=a0c3e2f5 442=a2b5d1e0f5 443=a4b4c0d4e0f0 444=a1b1c0d4e0f0 445=a4b3c0d0e0f4
446=a5b3c0e4f4 447=a0b1c3d3e5f2 448=c4d3e5f0 449=a4b1c0d2e0f5 450=a0c1d0 451=c2d5e1 452=b3c1d4f3
453=a4b5c0e3f5 454=a4b2d1e2f0 455=a0c1d3e1f4 456=a4b0c0d5e0f3 457=a4b1c4d3e4f5 458=a1b5d3f4
459=a0b0c4d1e0f0 460=a2b2d1e0f0 461=a1b0c0f3 462=a3b1c5d0e5 463=a5b3d0e0f0 464=a3b4c2d1e2f2
465=a3b0d0e0f0 466=b3c1d0e1f2 467=a0c3d4e2f2 468=a1c0d5e1f1 469=a4c4d5e3f4 470=a3b4c1d0 471=a5c1d5e0f4
472=a5b0c0d3f1 473=a4c1d1e0f5 474=a0b1c0e0f1 475=a0c0f2 476=a5b4c5d5e4f4 477=a4b5d5e5f4 478=a5b0c4d4e5f1
479=a5b4c3d4e3f2 480=a0b4c1f0 481=a1b5c3d2e4f0 482=a1b3c1d4e2 483=a0c0e5f5 484=a3b0c1d1e3f5
485=a3b1c5d2e0f0 486=a5b2d5e4f2 487=a1b5c1d2e3f4 488=a0b0c3d3e3f4 489=a0b0d2e5f0 490=a0b5c3d3e4
491=a4c5d4e0f4 492=a0b0c4d3e4f2 493=a1d1e1f1 494=a0b1c4d1f5 495=a5b2c4d1f1 496=a4b4c1d4e4 497=a3b4d2e5f0
498=a2b3c2d2e4f0 499=a3c4d4e1f1 500=a1d1e3f0 501=a1b5c2d0e0f2 502=a4c3d5f3 503=a3b2c3e3 504=a4b3c1d0e5f2
505=a2b1c5e4f0 506=a4b5c3e3f3 507=a1b1c0e3f5 508=a5c1d4e0f2 509=a4b3c5d2e2 510=a4b5c3d4 511=b0c5d0e3f1
512=a1b5c1e0f1 513=a2b2c0d3e1f5 514=a5c0d4f1 515=b4c2d5f4 516=a2b1c4e5f1 517=a0b4c1 518=a2b3c0d0e4f1
519=c2d5e2f2 520=a2b4c5d2e2 521=a3b5c1e2f5 522=b3c2e4f3 523=a0b3d3e3f1 524=b5c1d3e5f5 525=a3b0c3d3e0f4
526=a3c5d3e5f4 527=a1b5c2d3e2f0 528=a2b1c1e2f1 529=a0b2c0d4e5f1 530=b2c0d5e2f0 531=a2d3e3f3
532=a2b4c5d1e3f5 533=a2b4c2d1e4f4 534=a1c4e2 535=a3b4c1d3e1f4 536=a2b4e3f0 537=a2b1c3d5e2f2 538=b3d1e4
539=a1b3c0d0e5f5 540=a4b2c3d5e3f1 541=a0b4c1d1e2f3 542=a0c2e4f3 543=a5b3d1f2 544=b0c2d0e5
545=a5b5c5d3e5f5 546=a2b4d3f2 547=b1c3e0f5 548=b2c4e2 549=a0b2c5d0e0f4 550=a4b0c5d4e2f5 551=a1b1c4d1e4f0
552=a1b5c3d0e2f3 553=a0c1d2 554=a4b0c4e4f1 555=a5d3e1 556=a4b1c3d3e0 557=a4d4e1f0 558=a4b4c4d1e4f2
559=a2b1c3d3e4f1 560=b2c2e3f2 561=b4c3d2e5f5 562=a4c1d4e3f4 563=a0c1d4e5 564=a3b0c1d4e4 565=a0b3c1e4f0
566=b0c1d1e5f4 567=a5b2c3d3e3f3 568=a0b4d1e4f3 569=a1b0c3d2e2f4 570=a4b0c3d1e4 571=a0b3c4d0e4f5
572=a4b2c4d0e4f4 573=a1b3c1e2f3 574=a3b3c0d4 575=b1c2d2e0f1 576=b2c5d2e5f0 577=a2b0c5d2e2f0 578=b4c2d3e5
579=a1b1c2 580=a5b3e2f5 581=a4b2c4d5e0f5 582=a5b0c1d2e0f3 583=a3b4c2d3e2f1 584=a1c3d2e1f3
585=a4b5c5d5e2f0 586=a0c1e2f5 587=a5b5c4d2e3 588=a2b3c5d2e3f1 589=b5c0e0f0 590=a5b0c1d2f0 591=a1b1d1e1f4
592=a2b3c4e2f5 593=a2b2c5d4 594=a0b3c5d5f4 595=b5c0d3e2 596=a1b2c1e4 597=a2b1c0d4e1 598=a5b0d4e0
599=a1b5c0d2e5f2 600=a2b2c0d4e4f0 601=a5b0d4e3f0 602=a4b0c2d2e4f4 603=b3d3e3 604=a0b3c0d3e1f3
605=b1c0d5e0 606=a0b1d4e5f0 607=a0b5c5d4e5f2 608=c0d1f2 609=a1b0c4d0e2f5 610=a4d0e5f5 611=a0c3d2e0
612=a4d3e5f1 613=a0b1d3e0f1 614=b4c5d0e4f4 615=a0b4c0d0e1f1 616=a5c4d2e2f0 617=a5b1c5e5f4 618=a1b1e5
619=a1b4c2d0e4f0 620=a0c5d5f3 621=a4b5c4d1e0 622=a0c0d1f0 623=a0b5c1d4f2 624=b0c5d3e2f1 625=b4c3d0e1f5
626=a1b4c0d2f1 627=a3b0c3d5e1f5 628=a1b2c4d5e4f2 629=a2b0c0d1f5 630=a0b1c5e4f4 631=b2c1e1f5
632=b2c5d5e0f2 633=a0b4c5e5f0 634=d4f5 635=a4b2c3f4 636=a0b5c1e5f3 637=a4b3c0d4e1f3 638=a4b3c2d1e5f0
639=a1b3c4d0f5 640=a3b2c3e4f4 641=a4b2e3f0 642=c1d1f0 643=c3d2e0f2 644=a5b4c4d5f3 645=a2b1c0d2e4f3
646=a5c2d4e2 647=a2b4c4e0f3 648=a5d4e2f4 650=a0b2d0e0 651=a3b1c5d5e2f4 652=a4b4c4e0f3 653=a5b2c5d0e0f0
654=a3b4c3d1e2 655=a2b0c1d5e2f4 656=a5b1c1e4f2 657=b3c4d3e2f1 658=a4b1c5d0e3f4 659=b5c0d5e2f2
660=a2b3d2e0f5 661=b2c4d5f0 662=a4b3c5e0f1 663=a0b3d0e3f5 664=a5b3c2d4f5 665=a4b3c5e4f2 666=a2b5c4d2e2
667=a4b0c3d3 668=a1b1c4d4e3f1 669=b0c5d1e2f2 670=b1c4e0 671=a3b2c2e0f0 672=a1b2c3d4e3f3 673=a0b0c4d0f4
674=a1b2c4e1f4 675=a5b5c4d4e0f0 676=a0b3c2d2e2f4 677=a3b3c5d0e0f2 678=b2c2d3e4f2 679=a1b0c3d5f2
680=a1b0c5d3 681=a4b5c2d0f2 682=b2c0d5f4 683=a5c1d2e1f1 684=a0b1c2d2e4f5 685=a3b0c2d1f1 686=a0b2d0e3f4
687=a0b4c1d3e5 688=a2b3c0d2e2f2 689=a2b2c1d5e4f1 690=a2b2c3f5 691=a4c3d2e4f3 692=a3b2c2d0e2f0
693=a2b0c5e1f3 694=a0b1c1e1 695=a3b2c1e3f1 696=a5b2c4d3e4f0 697=a3d5e0f0 698=d2e4f2 699=c3d0e0f0
700=a2b0c3d4e1f1 701=a4b0c5d0e2f3 702=a2d1e4f0 703=b4c3d1e5f1 704=a2b0c2d2e1f1 705=a2d1e2f1
706=a3c3d1e0f5 707=a1b2c4d0e0f0 708=b0d1e3f1 709=a1b5c2d5e4f1 710=a5b4c1d4e5f5 711=a4b5c1d0e2f4
712=a3b1c0d2f1 713=a3b0c5d5f0 714=a0b5d3e0f4 715=a0b4c2d1e2f4 716=a4d5e1f4 717=a4b0c1d1e4f3
718=a5b0c5d1e1f1 719=b4c3d2e3f4 720=b3c2e5f1 721=a1b4d0f4 722=b0c5d5f1 723=a0b0c2d0e4f5 724=a0b3c3d3e0f5
725=a0b4c3d3e2f0 726=a2c2d0e1f0 727=b4c3d4f0 728=b0c3d1e3f2 729=a1b5c3d4e1f2 730=a5c5d5e3f5
731=a5b3c3d0e0f3 732=b5c1d4e5f4 733=a3b1c4d5f0 734=b5c5d1e1f3 735=a2b5c2d4e2f4 736=a5c4d5e3f2
737=a3b2c5e1f1 738=a5b1c2d5e2 739=b1d4e1 740=a0b5d0e2f1 741=a1b5c1d3e1f5 742=a4b4c3d5e1f0
743=a2b2c4d4e0f1 744=a1b3c1d3e0f0 745=a2b4c5d3e0f4 746=a3b5d4e0f2 747=a0b5d3e3f1 748=a0c4d5e3f1
749=a3b3c3e3f3 750=a4b4c2d2e3f1 751=a0b4c3d5e3f5 752=a4c5d3f2 753=a3b3c0d5e3f4 754=a5b5d0f4
755=b3c0d0e2f3 756=a5b3c1d3e5f4 757=c0d1e2 758=b5c1d3e4f4 759=b3c1d1e3f1 760=a0b4c1d5e4f3 761=a4d1e0
762=a4b1c2d1e4f1 763=a2b2c5d3e4 764=a4b1d3e2f3 765=a1b5c1d1f3 766=a1b4c4e0 767=a1b0c1d4e2f0 768=a5b5d3f0
769=a4b3c3e2f5 770=a4b4c4d0e2f0 771=a5b2d2e2f5 772=a0b0c3d5f1 773=a5b0c2d0e4f1 774=a1b2d2e5f1
775=a1b0c0d0e0f1 776=a3b1c2e1f2 777=a3b3c4e0f1 778=a3c2d1e3f0 779=a2b4c2d1e1f5 780=a2b5c1d1e5f4
781=a3b2c2d2e4f1 782=a0b1c4d1e3f2 783=a0b1d3f1 784=a0b5c1e1f1 785=a3b5d4 786=a4b3c1d3f3 787=a1c2d2e0f0
788=a5b5c2d5e1f5 789=a1b1c5d3e5f5 790=a1b4e2f2 791=a2b3c2d0e5f3 792=a1b5c4e2f4 793=a0b0c0e1f1
794=a5b2e0f5 795=a3b1c0d4e2f0 796=a5b0c5d2e3f4 797=a0b1c1d4f1 798=a3c1d0e2f5 799=a5b5c5d2e4f3
800=a2b4c5d4e5f3 801=a0c0d2e3f5 802=a4b1c2d4e3 803=a5b4c4d1e5f0 804=a5b4c3d3e4f5 805=a2b0c0d2f4
806=a5b5c2f3 807=a5c3d1e1f4 808=a5b5c1d3e3 809=b1d3f4 810=b2c0d4f4 811=a1b2c5d0e5f2 812=b2c5d5e5
813=a3b5f2 814=a5b0c3e1f2 815=a0b0c2d3e0f3 816=a1d3e3f2 817=a0b5c5d3e0f0 818=c5e3f5 819=a5b4c4d3f2
820=a3b0c0d2e0f2 821=a4b0c1d2e2 822=a0b2c3d4e5f5 823=b2c0d4e0f3 824=b2c3d4e1f5 825=b5c4d5e5
826=a2c1d2e5f0 827=a4b4c5d0f5 828=b3d2f2 829=a1c4d0e4f1 830=a4d2e3f0 831=a2b1c0d0e3 832=a3d0e5f5
833=a1b3c5d2e5 834=a5b5c2 835=a1b1d4e1f0 836=a1c5d2e2f5 837=a1b0c1d2e5f5 838=a3b0c1d2e5f1 839=a0b1d4e4f5
840=b0c0d2e4f3 841=a2b0c3d2e0f5 842=a2b3c1d0e2f0 843=a0b3d0e2f4 844=a0c4d2e5f2 845=a5b1d3f4
846=a2b2d1e4f3 847=a2b2d1e0f5 848=b4c2d4e3f0 849=a5c5e2f4 850=a3d1e5f1 851=a1b3c0e4f0 852=a5c2d3e5f4
853=b1c3d1e0f2 854=a0b2c3d2e2f1 855=b4c1d1e0 856=a1b2c3 857=a1b1c1e5f2 858=a1b2c0d3e0f4 859=a3b3c4d5e2f2
860=b1c1d1e1f1 861=a1b1c0d4e4f4 862=a0b5c3d1f4 863=a1c4d1e5f2 864=b1c2d0e4f4 865=a1d4e0f4
866=a1b0c0d5e4f0 867=a2b3c4d3f2 868=a1b2d2e3f3 869=a3c0d1e0f4 870=a1c3d1e3f2 871=b4d4e5 872=a5e0f2
873=a1b0d0e3 874=a3b2c1d3e0f2 875=a1b4c0e5f3 876=a0d4e0f3 877=b2c0e5 878=a0 879=a2b0c0d4f3
880=a2b3c4d5e4f4 881=a3b1c2d1e2f3 882=a3c2d3e3f5 883=a1b3c2d0e2f4 884=b5c1d3e0f1 885=a1b0d5e0f1
886=a5c4d3e3 887=b5e5f5 888=a4b5f4 889=a2b3c0d4f1 890=a2b4c5d0f2 891=a4c5d2e5f3 892=a5b1c2d5e3f3
893=a5c4d5e1f1 894=a1c0d2e1 895=a2b0c2d5e0 896=b2c0d2e3f4 897=a2b5c2e3 898=a0b5c4d3e5f1 899=a2b3c2d0e0f5
900=a5b1c2d4e4 901=a1c0d4e2 902=a4b0c4d4e1f3 903=a0b5c2d4e0f5 904=a2b0c4e2f2 905=a1c4d3e4f4
906=a1b3c1d5e5f1 907=a3d4e2f3 908=a4b2d0f2 909=a4b2c1e0f0 910=a2b0c0e1 911=a0b4c0d0e2 912=a5b4c1d5f2
913=a4b5d1e5f2 914=a3b4d1e1f0 915=b2e3f1 916=a5b1c5d0e4 917=a0b3c4d5e5f5 918=a1b3c3d4f5 919=a4b4d5e0
920=a4b2c3d1e1 921=a4b5c4d2e5f0 922=a0b4c1d2e3f1 923=b1c3d1f3 924=b1d1e2f1 925=a1b4c1d2e4f2
926=a5b2c5d1e5f3 927=a2b5c5d0f5 928=a5b3c0d5e5f3 929=a2b5c5d5e3f4 930=a5c2d5e0f2 931=a0d4e3f1
932=a3b0d3e0 933=a5b3c1d5e2 934=a1b1c1d5e0f1 935=a2b4c0d2e1f3 936=a2c0d5e3f3 937=a2b4c0d1e5f2
938=a5b5c5f2 939=a4b1c3d4e2f4 940=a5b4d0e2f5 941=a5d3e5f0 942=a4d3e2f5 943=a5b0c0d1e4f2 944=a1c5d3e1f1
945=b2d3e0f1 946=a2b4c5d5e1 947=a5b4c0d3e5f4 948=a2b5c0d1f1 949=a3b5c4d1e5f3 950=a0b5c3d2e3
951=a0c2d0e3f2 952=a3b3d0e1 953=a3b2c1d2e2f2 954=a2b0c0d5e5 955=a2b3c3d2e2f3 956=a4b2c2d1e3f3
957=a2c4d2e5f3 958=a0b4c3d4e1f3 959=a1b2c1d3e1f2 960=a4b1c5e5f0 961=a2b0c3d0f1 962=a4b2d3e4
963=a1c0d1e3f3 964=a3d2e0 965=a4b1c3d2e5f1 966=a3b0c3d3f1 967=a3b3c1d4e1f2 968=a1b3c2d1 969=a0c0d1e3f5
970=a3c4d0e1f2 971=a3b1c2d4e5f1 972=b5c0d2e2f3 973=a5b4e0f1 974=a0b5c4d2e0f5 975=a2b2c1d2e5
976=a5b1c2d3e1f1 977=b4c5d3e4f1 978=a3b0c4d3e1f3 979=a5d4e3 980=a1b5c1d5e2f2 981=a3b1c1d3f0
982=b5c2d2e4f4 983=a4b3c4d4e4f1 984=a0e1f4 985=a3b1c0d3e0f3 987=a4d3 988=a5b5c1d1e2 989=a2b1c3d4e3f4
990=a3d5e1f1 991=a4b1d0e4f0 992=a1c2e0f4 993=a0b5c0d2e4f1 994=a4b3c5d1f2 995=a3b3c2d5e5f4
996=a2b3c4d0e1f3 997=a2b3c1d1e4f2 998=a0b4c5d5e2f2 999=a3c3d3e5f3 1000=a2b4c0e2f1 1001=a0b2c0d5e0
1002=a2c3d4e2 1003=a4c2d4e5f3 1004=a5b1d1e3f1 1005=a3b5c0d5f3 1006=a0b5c5d5e4 1007=b0c1d2e3f2
1008=a0c4d0e3f0 1009=b5c3d5e3f1 1010=a2b5c0d3e5f0 1011=b5e3f5 1012=b3c3d5e2f0 1013=a1b0c2d3e1f4
1014=a3b3d5e1f0 1015=b3e3 1016=a0b5c0d0e3f4 1017=a5b5c5d5e0f1 1018=b4c4d1f5 1019=a2b1c5d2e5f2
1020=a1c3d1e0f3 1021=a0b3c1d1e5 1022=a2c1d4e3f0 1023=a5b2c0d2e4f5 1024=b3c4d1e1f5 1025=a2c5d2e4f4
1026=a4b0c0d3e2f0 1027=a1b2c3d5e1f4 1028=a5b2c4d2e0 1029=a0b1c5d2e2f5 1030=a1b4c5d2e1f4 1031=a2c2f1
1032=a1b3c4d5f3 1033=a2b2c3d3e0f0 1034=a4b1d4e0f1 1035=a1b1c5d0e2f0 1036=a3b4c5d0e2f4 1037=a0b5c3d5e2f4
1038=a4b5d4e0f3 1039=c3e2f3 1040=a4b2c4d1e3f0 1041=a4c3d4e5f0 1042=a0b5c0d1e2f2 1043=a1c5d1e3f5
1044=a2b4c4d2e4f1 1045=a0b5c5d0e0f3 1046=b1c3d0e0f1 1047=a5b2c2d1e4f4 1048=a0b5c0d5e0f3 1049=a1d3e5
1050=a4b0c0d2e1f0 1051=a4b3c4d3e5f4 1052=a2b0c5d3e1f0 1053=a3b3e3 1054=a0b1c0d0f3 1055=a2c5d4f2
1056=a3b3c3e5 1057=a0b1c5d1e0f3 1058=a3b4c1d0e2f1 1059=a1b3c3d3e1f3 1060=a3c5d4e4f4 1061=a1b4c2d5e1f2
1062=a5b1c5d5e1f3 1063=a1b3d3 1064=b5c4f5 1065=b5c3d5e1f3 1066=a0b5e5f4 1067=a0c5d0e1f2 1068=a4c2d4e1f1
1069=a1b3c1d3e2f5 1070=b0d5e1f4 1071=a3b5c5d3f3 1072=a1e1f5 1073=a4b2c2d3e2 1074=a2b2c0d2e0f1
1075=a2b0c1d1e1f0 1076=a1b2d0f4 1077=c0e2f4 1078=a3b1c4d1e0f2 1079=a2e3f5 1080=a4b1c2d5e5f5 1081=a4c0d1f0
1082=a0b5c5d2e1f4 1083=a4b1c3e4f4 1084=a2c4d4e5f1 1085=a0b2c4d3e1f5 1086=a4b5d3 1087=a0b1c3d0e3f1
1088=a4c2d5e0 1089=a2b2c1d3e3f4 1090=a2b3c3d0e3f2 1091=a5b0c4d0e1f0 1092=a4b2d4e5f3 1093=a4b1c4d5e5f1
1094=a0b2c2d3f0 1095=a4b0c2d1e1f2 1096=a1c4d0 1097=a4c4d4e2f2 1098=a3b4d3e2f5 1099=a0b1c2d1e5f3
1100=a2b3d5e3f2 1101=a1b1c3d3e3 1102=a5b3c4d2e4f3 1103=a3b1c0d5e5f2 1104=b3c2d5e1 1105=a2b2c2d0e5f3
1106=b3e4f0 1107=a5b2c4d4e3f4 1108=a5b4c5d2e5f1 1109=a1b4c2d1e0f5 1110=a1b0c5d1e2f3 1111=a2b5d0e5f2
1112=a5b0c3d5f4 1113=a5b2c3d1e2f4 1114=a1b3c0d2e1f4 1115=a3b1c2e0f5 1116=a0b1c5d2f0 1117=a1b4d4e2f4
1118=a1b1c4d1e0f3 1119=a4b5c2d1e2 1120=a2c1d0e5f5 1121=a1b3d3e4f2 1122=a2b3c5d5e5f2 1123=a0b3c0d0e4f4
1124=a0b4c4d5e4f0 1125=a0b2c3d3e1f1 1126=a4b3d1e4f4 1127=a0b1c5d4f2 1128=a2c1d2e0 1129=a2c5e5f1
1130=a0b5c4e1f3 1131=a4b0d0e4f5 1132=a2c3d2e1f0 1133=a4c0d1e2f4 1134=a2b5c5d3e2f2 1135=a0b0c1d3e3
1136=b3d0e4f3 1137=a0c0d3 1138=a0c2d1e0f2 1139=a5c0d4e1f2 1140=a3b4e3f2 1141=b1d2e5 1142=b2c0d2e2
1143=a0b1d5e4f2 1144=a4b5c1d2e4f1 1145=a1b5c5d4e3f0 1146=a4b3c3d1e1f1 1147=a0b1c0d2e5 1148=b1c1d0e3f2
1149=b0c0e0f5 1150=b5c3d5f0 1151=a0c2d2e2f2 1152=a2b3c1d3e1f1 1153=a1c5d4e2f2 1154=a4b3d2f5
1155=a1b1c2d0e1f1 1156=a2b5c0d5e2f5 1157=a1b0c2d0e2f3 1158=a4c0d0e2f1 1159=a5b3d1e4f0 1160=a2b5c5e1f5
1161=a1b1c5d2e4 1162=a1b1c2e0 1163=a4b4c0f1 1164=a3b2c3d5 1165=b3c1d2e4f4 1166=a5b0c4d5e4f5
1167=a3b5d2e4f2 1168=a5c4d4e1f5 1169=a2b4c5d0e3f3 1170=b5e1f0 1171=c1d4e0f5 1172=a3b3c5d2e1f3
1173=a4b2c2d2e5f2 1174=a1e5f1 1175=a3b3c4d4e3f0 1176=a5c0d2e1f3 1177=a5c3d0e2 1178=b0c2d5e4f3
1179=a5c3d1e0f1 1180=a3b4c1d5e3f4 1181=a2b1c2d1e4f5 1182=a0b2c5e5f4 1183=a4b3c3e0f2 1184=c0d1e5f3
1185=b4c0e2f2 1186=a5b2c5d2e2f3 1187=a1b3e5f0 1188=a2b4d5e1f5 1189=a2b1d4e0 1190=a5b4c1d0e1f0
1191=a2b1c4d5e3f5 1192=a3b3c5d1e0f3 1193=a1b2c5d4f3 1194=a1b0c2d5e3 1195=a1b3c3d1e4f4 1196=a2c4d3f3
1197=a5c4d0e5f5 1198=a1b1c3e4f2 1199=c4d3e0f5 1200=b5c0d0e2f0 1201=a0b3c5d3e5 1202=a3c3d4e4f2
1203=a0b5c4d3f5 1204=a1b2c3d0f5 1205=a3c2d5e4f4 1206=a4b0d5e5f0 1207=a3b1c1d4f4 1208=b3c4d4e4f0
1209=a1c0d0e4f5 1210=a3b1c3d4e1f3 1211=a1b5e5f3 1212=a0b1d3e3f5 1213=a2b5e4f5 1214=a5b3c0f1
1215=a0b0c5d1e5f2 1216=a0b4c2f3 1217=a1d2e0 1218=a5b3c4e5f4 1219=a4b3c4d1e2f3 1220=a2b3c3d5e0f1
1221=c0d2e4 1222=a3c3d2e1f1 1223=a4c1e0f4 1224=a5b2d5e1f3 1225=a4b1c1d3e3f1 1226=b0c1d4e4f5
1227=a0c0d2e0f0 1228=a3b0c3d0e4f3 1229=a2b4c4d1e2f4 1230=a3b5c5d1e0f5 1231=a2c2d3e1 1232=c1d5e1f3
1233=a0b0d5e2f0 1234=a1b2c1d3e5f3 1235=a2b4c3d2e3 1236=b4e4f2 1237=a4b0c5d3f5 1238=a4b3c3e4f0
1239=a5b0c2d5e0f0 1240=a4b1c1d5e0f2 1241=a4b0c5d1e0f0 1242=b0c0d4e4f4 1243=a2c5d2e0f3 1244=a3d1e4
1245=a3b5d1e4f1 1246=a0b2c1d1e0f3 1247=a3b2c3d4e2f3 1248=b3c0d5f5 1249=a1b1d1e2f1 1250=a3b4c0d2e4f4
1251=a3b3d2e4f0 1252=b4c3d2e4f4 1253=a1b5c2d4e1f3 1254=b2e1f4 1255=a1b4c1d1e2f0 1256=a4b4c3d0e4f1
1257=a0b4c0d3e0f2 1258=a0b4d4e4f2 1259=a2b3c0d3e0f3 1260=a4b5c3d3e2f1 1261=a5b4d2e1 1262=a1b1c4d0e1f5
1263=a5b3d2e1f4 1264=a5b4c5e3f1 1265=a2b4c2d0e5 1266=a4b5c1e3f3 1267=a5b1c4d2e4f4 1268=a4d3e1f0
1269=d5e2f5 1270=a0c4d0e5f1 1271=a0c5d4f0 1272=c1d1e0 1273=a3b2d0e0f5 1274=c4d2e2 1275=a5b3c3d2e4f1
1276=a5b3c3d2e5f3 1277=a4b3c0d3f3 1278=a2b5c4e1f4 1279=a5b2c2d0e1f2 1280=a5b4d0e3f4 1281=a3b4c4f4
1282=a0b5c1d2e2f0 1283=a5c0d0e0f2 1284=a4b0c5d0e4f2 1285=a3b5c2d5f3 1286=a0b3d3e2f2 1287=a5b1d1e5
1288=a5c4d0e4f2 1289=b4c2e5f2 1290=a5b4d2e0f0 1291=a2b3c4d0e3f4 1292=b5c2d2e3f3 1293=a1b5c2d1e5f1
1294=a3e5f1 1295=a2b2c3d4e5f2 1296=b2c1f4 1297=a0b2c5d1e2f0 1298=a4b1d2e3f3 1299=a2b0c2d4e5f0
1300=a0b5c1d1e3f5 1301=a3b0c2d0e5f2 1302=a3b0c2d0e1f5 1303=a2e1f3 1304=a1b4c4d2e4 1305=a4b4c4d2
1306=a4b0d2e0f1 1307=c1d0e1 1308=a0b2c4d1e5f4 1309=a4b0c4d3e2f4 1310=b3c5d1e1f4 1311=a5b0c2e3f2
1312=a1b2c2d1e2f2 1313=a5b5c1d5e4f4 1314=b0c4d5f2 1315=a2b4c4e1f0 1316=a3b0c0d5e2 1317=a0b0c0d5e3f2
1318=a3b5c3d4e0f3 1319=d4e4f3 1320=a0b0c5d1e1 1321=a2d1e5f0 1322=a3b1c2d3e2f2 1323=a1b4c1d4e1f1
1324=a5b3c0d0e1f5 1325=a0b2c4d2e4f0 1326=a2b5c1d4e5f1 1327=a5b5c5d4e4f2 1328=a0b5c3d0e1f5
1329=a4b2c0d5e1f2 1330=a0b3c3d5e1f2 1331=a3b4c1d4f3 1332=a5b2c0d0e3f1 1333=a3b1c3d1e5f4 1334=b4c3d5e2
1335=a3b3c1d2f0 1336=a5b1e1f4 1337=b4c0d0e5f1 1338=a2b2c4d1e0f4 1339=a3b3c2d4e3 1340=a4b4c3e2f2
1341=a3c2d3e0f4 1342=a2b0c2d0 1343=a4b0c4d5e1f5 1344=a4b0d5e2f3 1345=b0c0d1e4f3 1346=a0b0e5f5
1347=a5b3c1d1e1f3 1348=a4b4c0d3e4f3 1349=a5b1c1d2f5 1350=a5b4c1d1e4 1351=b0c0d3e2 1352=a5b5c4d3e4f1
1353=a2b0c1d3e5 1354=a3c0d5e1f3 1355=a0b4c4d5e1f4 1356=a2b4c0d3f5 1357=a3c3e2f2 1358=a5b1d3e3f0
1359=a5b5c1d2e5 1360=c1d2e5f5 1361=a4b2c3d3e5f5 1362=a0b0c4d2e2f3 1363=a3b3c1d5f3 1364=a0b2c2e1f1
1365=a0b3c0d5e2 1366=b2c1d4e1f3 1367=a4b4c2f4 1368=a5b5d2f5 1369=a4b3c2d2e0 1370=b2c0d5e4
1371=a1b0c1d3e4f1 1372=a4b4c1d5e0 1373=a2b5c3d1f3 1374=a2b2c4d0e1f1 1375=a5d1e4f5 1376=a1b4c3d5e4f3
1377=a5b2d0e4f0 1378=a0b5d1e4 1379=a4b0d3e1f5 1380=a3b0d4e4f1 1381=a0b1d4e1f4 1382=a2b4c4d0e5f5
1383=b4c0d2e2f0 1384=a5b5e1f0 1385=a3b1c1d5e2f1 1386=b2e4f1 1387=a3b0c1d2e1 1388=a3b5d3e5f3
1389=a1b0d2e1f2 1390=c3d5e3f2 1391=a2c4d3e4f0 1392=a3b3c5d3 1393=a2b1c5d1e2f5 1394=b5c1d5f5 1395=a2c0d5
1396=a5b3c4d1e0 1397=c3d0e3f0 1398=b4c5d0e1f3 1399=a1b1c1d2f0 1400=b0c1d3e0 1401=b4c1d2e1f3
1402=a3b4c4d1e3f1 1403=a0b4c2d2f0 1404=a2b0d0e4f0 1405=a2b2c2d2e2f3 1406=a5b5d3e1f3 1407=a2c0d3f4
1408=b4c4e4 1409=a1b4c1d5e5f4 1410=b0c1d5e4f2 1411=a5b4c5d4f5 1412=a1b4c5d0e3f1 1413=a3b4d3e0f0
1414=a3b3c4d0e5f0 1415=a3b5c0d0e0f1 1416=a0b4c1e4f5 1417=b1c0d5e2 1418=a4b1c2d2e2f0 1419=a4c3e3f4
1420=a4b2c0d0e3f3 1421=a5b3d3e2f3 1422=a3b5c2d1e1f4 1423=b2d3e0f4 1424=a1b1c1d3e2f4 1425=a4c4d4e0f4
1426=a3b0c0d0f4 1427=a5c0e5 1428=a4c0e1f2 1429=a5b0c3d1e5f1 1430=b3c3d1e2f3 1431=a2b1c5d4e2
1432=a3c2d4e2f4 1433=a4c1d4e4f2 1434=a5b5c0d1e5f1 1435=a5c2d0e3f3 1436=a4b3c0e5 1437=a4b5c2d3e3f4
1438=a3b1c4d4e2f3 1439=a0b3d4e1f1 1440=a3b2c5d1e3f4 1441=b4c2d3e1f3 1442=e0f4 1443=a0b0c4d4e3f5
1444=a4b2c2d2e0f5 1445=a3b0c4d4e3 1446=a4b5d2 1447=a2b4c4d3e5f5 1448=a4b1c0e1f4 1449=a4b5c2d2e1f1
1450=b4c4d4e2f1 1451=a2b3d5f5 1452=a2b4c1d0e4f3 1453=a2d1e3 1454=a5b0c4d2e5f2 1455=b4d2f5
1456=a5b0c5d5e5f2 1457=a1b1c3d2e0f4 1458=a3b5c2e4 1459=b2c5d1e0f1 1460=b5c3d1f5 1461=a0b0c3d2e1
1462=a4b2c0d0e5f0 1463=a4b4d3e0f2 1464=a0c3d4e3f0 1465=c0d5e5 1466=a3b1c4d2e5f5 1467=a1b3c1d0e0f4
1468=b4c3d4e3f1 1469=a4b3c4d2e1f2 1470=a5b0c5d0e5f0 1471=a3b3c5d5e3f1 1472=a0b2c5d2e5f5 1473=a4b5c5d0e5f1
1474=a0b1c0e2f2 1475=a4b4c1d0e0f2 1476=b0c0d3e1f2 1477=a5b0c3d0e3f5 1478=a0c3d4e5f4 1479=a5b2c5d4e4
1480=b2c0d2e5f3 1481=a5b2c2d2e3 1482=a4b1c2d1e0f4 1483=b3c1d0e4f1 1484=a3b4c4d2e2 1485=b2c1d0e3f5
1486=a3b1c5d3e4f1 1487=a5b0c0e5f3 1488=b3c0d1e1f4 1489=a3b5d1 1490=a3c2d2e5f4 1491=a1b2c2d4e1
1492=a1b0c5d0f5 1493=a2b2c3d4e4f4 1494=a4c1d5e1f4 1495=b1c5d3e0f4 1496=a2b5c1d5e0f0 1497=a1b1c1d0e3f3
1498=a4b2c1d5e2f3 1499=a3b2c4d2f3 1500=a0b0c2d5f0 1501=a3b1c0e4f5 1502=a0b2c3d0e5f3 1503=a4b0c4f3
1504=a1b2c3e5f0 1505=a5b2c1d0e4 1506=a2b0c4d0e0f3 1507=a2b5c0d0f3 1508=a2c0d0e0f0 1509=a4c4d0e1f5
1510=a4b2c0d4e2f5 1511=b3c0d3e5 1512=a2b0c4d4e5f4 1513=a5b1d3e5 1514=a0b5c3d4e0f1 1515=a1b5d5f5
1516=b2c1d1e5f1 1517=a2c3e2f3 1518=b1c4d5e2f5 1519=a0b2c3d5e0f3 1520=b2d2e3f1 1521=a4b1c5d2e1f1
1522=a0b4d0e4f3 1523=a0b3c4d2e3f4 1524=a2c2d4e4f1 1525=a4c2d5e4f0 1526=a1b0c3d3e4f5 1527=a5b0c3f4
1528=a2b2c0d5f2 1529=b4c3e5f3 1530=a1b1c1d1f5 1531=a4b5c1 1532=a4c2d5e4 1533=a2c2d4e0 1534=a2b5d4e0f2
1535=a1b3d5e2f4 1536=a2b5c3d5f2 1537=a1b4c5d1e5f4 1538=a1b4c3e0f1 1539=a4b0c4d1e5 1540=a0b5c3d5e5f0
1541=a0b2c1d5e5f2 1542=a3c2d3e1f3 1543=a5b1c1d0f1 1544=a1b4c1e0f3 1545=a0b3c2d1e3f4 1546=a5b5c3d4e5
1547=a5b0c5d3e4f3 1548=a4b4c4d5e5f2 1549=b4c0d3e4f5 1550=a0b2c1d0e1f0 1551=b1c4d3e1f2 1552=a4c2d5e1
1553=a2b5c1d3e2 1554=a3b1c0d0e1f0 1555=a0b1c1d5e2f0 1556=a1b0c2d4e4 1557=b4c5d4e3f4 1558=a5b4d4e0f4
1559=a1b0c3d4e0 1560=a3b2d1e5f3 1561=a2b3c4d1f0 1562=a4b2c5e1f5 1563=a1b2c0d4e3 1564=a3b0d3
1565=a5b1c1d1e0 1566=a4b4c5d3e5f0 1567=a2c5d4e0f0 1568=a4b3c4d2e3f5 1569=a4b3c0d1e2f0 1570=b0c5d5f4
1571=a0b2c2d4e0 1572=a3b0c4d4e0f5 1573=a5b4c1d3e0f3 1574=a0b2c4e2f2 1575=a1c2d2e3 1576=a0b2c5d0e1f3
1577=a3b5c4d5e3f5 1578=c4d5e3f2 1579=a1b2c5e2f4 1580=b3d1e0f3 1581=a3b2c5e5f2 1582=a4b0c4d4e4f0
1583=a2d5e1f0 1584=b0c3d0e1f0 1585=a2b4c1d1e3 1586=a5b1d1e3f4 1587=a1b0c3d2e3f1 1588=a0b0c5d2e0f1
1589=b2c1d0e5 1590=a5b2c3d2e5f4 1591=b4c5d4e0f1 1592=a5b1c3d4e3f1 1593=a5b4c0d2e3f3 1594=a2b4c0d0f4
1595=a2b0c5e5f5 1596=a3b1c5e1 1597=a5b5d2f2 1598=a2b3d5e3f5 1599=c4d3e3f0 1600=a2b0c2d3f5 1601=a1b4d0e3
1602=a4b4c5d1f1 1603=a2b5c4e2f1
@ L1602 L1603 6 218 4346a5272849c1a1b3f25d63654aeaf088085f2e50cddaf9082ad32a7cac3350
16=a2b3c4d2 24=b3c1f3 25=c5e1f5 27=b2d5e3f4 31=a4b3c4e4f5 33=a3b3d0e3f5 39=a2b4d5e4f5 45=a1b1c2d1f3 48=d5
50=a3c0d5e3 53=a3b3c4d2e3f5 56=a2b4c1d0e4 59=a0b2d4e1f3 67=a4b2c5d2e1 74=a2c0d5 80=b4d1f4 82=a3b0c3d5e1f5
87=b4c5d0e3f1 98=b3c1d4e1 100=a2e2 106=b5c0e0 108=a2b2c1d1e2 110=a2c5d4e0f5 112=a3b5c1d3e4 119=b4c1d5e5f4
122=b4d4e3 126=a3c5 131=a5e0f1 147=a1b3c1d0f3 148=a2b3c4d3e1f3 152=d3e0f4 153=a1b4d3e3f3 165=b2d1f3
166=a0b3c2e2 168=c3e1 169=b2 170=a4b3c5d0 173=b2c3d5e0 177=c4e2 179=b5 180=a3c5d4e2f3 181=a1b1d4e1f3
182=a1b2c4d3e2 183=a0b2c4d3e2 191=a1b4c1d0e3 192=a4b2c4d1f0 193=a3b0c2d5e1f1 197=a4b0c3e0f1 198=a4b3c3e3
199=b0c5d1e1f1 204=c3e3 211=a5e0 212=a4c1f5 214=a1b3c4d0e0f5 216=b3c5d1e1 217=a2b1d3e2 220=b4c4e0
226=c3d5 232=a2c5e5f2 241=a2b3c5d1e3f5 242=d5e1f1 247=a2b3c0e5 255=b4c1e1f5 260=a5b4c0d3e5f4
261=a5b3c5d0e4f4 273=a2b1c2d1e4f5 286=a2b4c0e1f3 287=a4b5e4f1 303=a1b0c0e5f4 305=a2c5d3e2f4
315=a4b3c0d3e2f2 316=b2c3d0e5f3 318=c4d2e3f4 321=a2c2d2e3 324=a5b4d5 327=a0b4c0d0f5 334=b3d2e0f3
336=b2d1e4f3 344=b2c2d2 351=a1c4d4f0 353=a2d1 355=b5d3e0f1 357=b5d3 358=b0 364=b5c2d4e4f5 367=a2c4d2e2
368=a4b4c0d2e0f1 370=a2b2c3d0e4f5 373=a2c5d2e4f4 377=b2c0d0 378=a1b1c4d1e0f5 382=a3b3d0e1f1 385=a5b2d0f4
388=a1b2 392=a1b1d0e0 394=a0b1c5e0 396=a4d3f3 397=a5b0c2f0 398=b4c2f5 406=a5b3d4e0f1 409=c4f1 417=b5c2
419=a1c3d1f4 437=a3c2d1e2 448=a0b4c5d3e4f1 449=a2b0e5f5 453=a5c4f5 454=a1d2e4 462=b2c1d1e1f5
463=b1c5d3e4f1 467=c3f4 469=a0c4d1e0 481=b1c3e5 485=a2b4c5d4f4 490=b0c0e4 493=a3b3d2e5f4 501=b4d2e4f5
503=a2b2c0d3e4f3 516=a3e2f1 521=a1b1c4d3e0f5 522=a1b4c0d2e0f5 523=e1f2 531=b3c0d2e2f2 532=a5b2c3e2
533=a3c1 538=c3d2 540=d0 546=c4e5f3 548=a2b4c2d1e1f5 549=c1f1 552=b3 560=a2b3e1 563=a2b3d3e0
567=a5c3d4e2f5 572=a4b2c3d1e1 575=a0b4c2e4f3 579=a1c0d2e1f4 583=b1c4d0f5 585=a4b1c0d2e0 590=d4f0 592=c3e4
603=a1c3d1e4f2 610=b2c2d0e3 613=a3c4d5e0 625=a0b3c5d1e2f5 626=a5b2c2d3e5f4 630=a3b5c0d5e4f3
633=a2b1c4d0e2f3 638=a5b1c2d1e1 643=e3f0 646=a3b0c0d4e3 649=c4d2f3 651=a2b0c3e5 659=a5c1f2 662=d5f0
663=b0c1e3 664=a2b2c4d3e0f4 673=a0c5d0e0 675=a4b5c5d3e1f3 681=b4d0e0f3 685=b3 687=a5d1e5f4 689=a1b4c0e5
700=b2f2 708=a0b2c3e5f3 714=a3f2 717=a4d4e2f5 718=a5c0f3 731=a2f1 744=a0c3d0 745=a0b2c4e1 748=a0d3f1
752=a1b4e2 757=c2d5 762=a5b4c4d5e2 770=a4b4c5d1e4f4 778=a3b2d2e2f4 790=a3b4c3d2e3f4 821=b4c0e4
826=a3b3c0d3e5 827=a0c2d1e5f5 831=a0c3d2e0f3 834=d1f4 838=a1b4d1f4 842=a1b4c2d2e5 845=a0b4c0d2e5
846=a4b1d5 848=a2b4e0 850=a3b5c4d1e5f3 851=a2b4d4e0 862=a0d0e2f4 867=b5c2d4e1 877=c5d0 880=a4b3c1d0e5f2
883=a0b1c4d1e2f5 890=a0b1e2f5 891=a4b2d2e0f5 906=a0b1e0f5 907=a2b4c5d1e4f3 910=b3c3d2f1 911=b1f0 918=c5d0
919=b3c0d3e3 931=a0b1c3d4e4 934=b1c5f4 944=a3c4e5 946=b0e3 948=c1d2e3f0 951=c0d3 954=a4b5c1d4e5f4
956=a5e4 958=a4b3c4d0e4f3 976=a2b3c4d0e3f4 982=a2e5 985=a3b4d4e0 986=a0b4c1e5f4 989=b3c3d2e5f2
991=a4b3c1d2e2f1 994=a2b4d3e1f3 995=a5b4e5f4 1004=b0d3f5 1010=a3b4d0e4 1014=a2c1d0e1f5 1017=a1b3c5f3
1024=a1c4e1 1026=a0b4c5d1e5 1028=a5f2 1029=a2b3c2d1e4 1039=a1f5 1042=a2c3d5e2 1047=b3d1e3f5 1052=b5c5e5
1055=c5d1e3f3 1056=b4c3d2e5f5 1057=d5f0 1064=b4c1f2 1068=a0b2c3d4e5 1076=a2b3d2f5 1079=b3c4e1
1083=a1b4c3d2e1f3 1084=a4b3c0d1e2f0 1092=a3b4c0d0 1095=a4b2c0e1 1097=a0b3c1d4 1101=a4b2c1d5f5
1103=a3b4d1e4 1111=a4b3c2d4e4 1112=a4f0 1113=b2c5d4e2 1117=a0b3c3e2 1119=b4d5e3 1120=c4d1e5
1121=a1b4d1e3f5 1122=a5c2d4e5f5 1125=a5b0c2d5e3f3 1126=a4b3c2d5e2f1 1127=b3 1135=a0b2c1d3e0f1
1143=a5b2c2e1f3 1153=a0c5d1f3 1156=a4 1162=b0c5d2f3 1164=a3b5c0d1e3f2 1168=a5b3c4d3e1f4 1179=b5e5f5
1180=a4b3c0f3 1181=c4d1 1185=a0b3c1e3 1187=a0b2c5d2e5 1191=a1b1d2 1192=b3d5e4f1 1194=a4b2c1e0
1195=a0b4c0d2f4 1203=b3c2e4 1204=b3c3e2 1207=a0c1d0e1f4 1213=a1d3e4f2 1215=a2c4d5e0 1216=a2c1e5f5
1217=a4b4c2d3e0f2 1222=a1e1 1226=d5e1f3 1234=a3b3c5d0e5f5 1238=a3b5c1d4e4f3 1241=a0b4d0 1251=b3
1252=b3c1e0 1258=a3c2d5e5f4 1261=a5b4c5d1e5 1272=a4b3c5d5e4f2 1275=a3b0c1d5e3f4 1276=a5b5c5e2f4
1279=a3c4d3e2f5 1290=a3b2c0e0f5 1303=b3 1305=c2d5e5f5 1306=b4c0e3f3 1307=a5b3c2d0f3 1309=a1c0e2f5
1317=a2b2c5d0e2 1320=a3d4 1325=a4b3c5e0f4 1334=a2b4c3e2f4 1336=a5c1e3f4 1337=a3d5e2 1342=a0b4c1d1e4
1355=a1c1d1e5f3 1357=a1b2c0f5 1359=c3d1 1374=a2b1c4e1f3 1381=e4 1392=a1b3c1d3 1393=b3d3e3 1404=a5c5
1408=c0e3f1 1410=b5c1d5e5f3 1411=b2c3e2f5 1415=a3b2c4e5f2 1418=a2c4d0e1f3 1419=a1b3c2d4e2
1422=a2b3c2d5e5f5 1429=a2d2e3 1440=a0b2c4f5 1443=a5b3c3e5f3 1450=a4d0e2f2 1451=a1b2c5d2e3 1454=c4d0e5f3
1457=e0f2 1462=a0b2d4 1466=b4 1471=a5e4f2 1485=b4e0f5 1489=a1b3d5e0 1492=a1b3c5d1e5 1494=e3f0 1498=d1
1501=a5b3c2e0f0 1502=a3b3c0d1f2 1510=a5c3d1e4 1517=e5f1 1518=a4b5f5 1521=a4b2c5d3e0 1522=b2c3d0e0f3
1528=a0b3c2d0e1 1530=b3c3e5f3 1532=a0c0d2f0 1534=a2b4c0d0e1 1536=a0b3c0d3e1 1543=a3b3c3d1e5
1544=a3c1d2e1f0 1548=a1b5f2 1559=a0b4c3e3 1561=a2b1d1e2 1567=a1b2c5d0e1 1568=a5c3d4e1 1570=b1c5
1575=a2b1c4d1e2f4 1578=a3e5f0 1592=a1b3c5d0e4 1593=a1c5d2 1597=c2d1f3 1600=a2b5c2d5e5f2
@ L1601 L1602 6 906 37b7a332bcf184af19f026eb58aa03a5934679a4be1a752c906b5dd30e2b28a5
22=a1c5e0 25=b4 27=b3e2 31=e3 33=a1e0 39=b3e0 45=b3c3d2f2 53=b5c2d3 56=b3c0d3e0 59=a1b1 67=d0 74=b4c1d0e1
85=a4e1 98=c2d5f5 110=a0 130=c2e4 147=c0d2e1f4 148=a0c0e2f4 153=d1 166=a2d1e5 169=a2b4e3 170=a2c2d4e0f4
173=d0 181=a0b2 183=a2b1d0f3 191=b3 214=c2d1e4 216=c0d2f5 220=b5 247=a4b0f3 255=b0d0e5 257=b3c0f5
300=b4e1 305=b3c1d2e5f5 318=b4 321=a4f1 324=b0 334=a0c5d1e4 368=a1f3 378=a0c5f3 392=c4e1 394=a4b3e4f4
396=b1c5f2 398=a2d2e3 449=a3b3c5 454=a4c4f3 462=a2b4c2f3 485=b3c1e1 493=e3 503=a3b0c4e1 521=a0b4c0d2e2
522=b2c2 531=b2d5 532=a3b5d5 546=b3 548=a5b1c4d4 560=a1b4f3 563=b4e4 575=b3c3d1e2 579=a0b2c3d0 583=a2b3f3
603=d3 625=a2b4c0d5e4 626=b0 633=a1d1e0 646=b5 659=a0b1c3e2f3 675=a2b3c1d0e0 685=a5e5f5 687=a2b2c4d3e1f3
708=e0 737=a1c5d1e1 749=c0e0 751=b2c2e4f3 752=e3 757=b0 770=a0b3c0d2e2f3 790=a0b3e2 827=d4e1 831=c2d1e3f4
834=a2e2f5 845=d5 851=a1d1f5 862=c5d1f5 881=b4c5e0 883=f4 891=e1 909=a2d1e1f5 945=b5 955=c1e0f2 957=b4
976=c0f2 982=b4c1d3 985=b3d0 990=c2d5 993=a4c5 1003=b2d0e0 1013=a0c3d2e4f4 1016=b4c2d2e1f5 1028=c0e5
1046=b2c4d3e5f4 1054=c3e5 1055=e0 1066=a2e2 1070=a2c5d5e0 1075=f2 1078=b4 1082=b1e0f4 1107=a0e5
1116=a5b1c2d5f4 1124=b5 1125=d0e4 1152=a2e1f4 1166=a0d1e0 1174=b3c4e5 1179=a3b0d3f5 1190=a2c4d1e1
1194=c5e0f3 1202=a4e2f2 1203=b4d2e3 1206=a1d2e4 1212=b5c4e0f3 1215=b4c2d1e4f4 1233=c2e3 1237=b0
1250=a2b2c5d4e2 1260=a0b3c0e3 1274=b2 1275=b4 1278=b3 1289=b4c4e3 1304=b5 1306=a2b4c3d1f5 1324=b4
1333=a1b3c2d5e0 1356=c4 1358=a5c5 1373=b2c0d0e2f4 1391=b4 1409=b2 1410=b1e0 1417=a5b1c0d2 1421=b1c4d1e2f4
1442=b4 1449=a1c3d2e0f3 1455=a4b3c1e2f1 1474=b3d1 1484=a5b2c1d1e1 1488=a2b4c3d2e2 1501=a1e4f3 1517=b0
1521=b3c4d2e5f4 1526=a1c3d0f5 1533=a5b2c3d1e2 1535=a4c5d0e3f3 1542=a0c2d5e2 1560=a1b3e0f3 1566=d2
1574=a0b3d0 1596=a3c5
@ L1600 L1601 6 192 8695ba0c8234dc205571f630cc1680196c1cb6cb0fda3b82da0f04c8e6bd7494
45=f0 53=a1b2c4 67=a1 110=b3 367=f5 489=b5 521=b3c3 559=e5 645=b0 684=a3e3f1 769=e0 882=f3 890=e0 939=a1
952=b0 1015=b2 1037=a4f0 1069=d4 1124=f2 1201=a3 1232=b5d3 1236=b5 1249=b3 1355=d1 1390=a4 1441=e2
1448=a5c2d0f0 1499=e5f2 1565=a4
@ CA_1599_4_6_6.txt L1600 6 45 8a8dcaf46338b4d279308b42f9c648918eff7c90e66fabcd177a622f3cfbf99d
39=c2e5 55=e1 97=c1d2e5 146=a2c3d5f5 165=a5d0 212=d0 214=b4c2d1 218=b4 303=c0e2 316=b3 366=f3 380=e3
382=d0e2 452=a0c0e2 460=b3 491=c1f0 513=e1f3 519=f4 536=b4 558=a0e0f5 561=b3e0 623=b3e0 673=b4e4 683=a0e1
685=e4 749=b5 768=a1e1f4 907=b4c0d5e4 955=b3 1053=a1b3e1f3 1123=a1d1e5f5 1172=a4e4 1182=d0 1188=e5f1
1200=a4 1304=b3 1371=d1e5 1440=e5 1498=c4d2f3 1519=a3 1525=b4 1541=a2
@ S CA_2496_4_9_6.txt 9 0 5dfce767e1ec075fd06cba1f0eab61f15501e485a76cfee2713b9cd928518d84
@ S2495 S 9 216 e8044417e975330beae783e3aa60246d97860075fc19ab08ea28eae97c5bfd83
1=a5b4d0f2i3 2=a0c2f0i2 4=a3d2f1g2 7=c2e2f0i0 8=b2c2d0e0f0h2i2 18=a2b2c0d0e4f3g3h0i4 19=a2b2e4i4
20=d1g3h5i0 21=a5b5e4i4 22=b4e1f3g0h3i2 23=a2d0f0g4 24=b1c4f2h5 26=c0e0i2 27=b2c0d2e0f2h0i0
28=a5b2c4d3e0g1i2 29=a2c0h2 30=a4b4e0f1g1i0 31=a1b4g3h5 32=c3d4e2f0i0 35=b5d5g4i0 39=a4c0d4e0g1i1
42=b2c3d2e4f2h4 43=a2b3c0d4e4f2i0 44=b2c1d4e2f3g0h4i3 45=e2f1g1i2 47=a5c1d2e4i3 51=a4b2d3e0g5i0
54=a3b2c1d5e5g0h2 55=a1b4d3h1i3 56=a5b5e2i2 57=c0f3g0h1i3 58=a4c0g1h4i5 61=a3b1c0f1 62=b2c0e4f3i5
63=b2g0h3 66=a1b2d3e4f5g0h1i2 67=c1d1e5h1i5 68=a2b5d1e4f0i3 69=a4b2f3h0i1 71=a5b3c2e0f1g0h1i5
74=a0b2c1e5f2g3i0 75=b5c3d4e0 76=b0d0h5i5 77=a5d1g0i2 78=a2d1e1f0i2 80=a5b0c5d2f2 83=f0g5h4i5
84=a5b0c4e3f5g2h0i4 85=c1 87=a4b3c1d3g1h5 89=a2b5d2e4f4h1i0 90=a4b3d1e5g3i2 91=a5d0f5g2h1i3 92=d4e2h3i2
93=a3b5e2g0 94=a0b4c0d2f1 95=b0d4e3f5g2 97=a0b2e3g3 99=a4b5e1f5g0 101=a5b2f3h1i0 102=a5d5e0f0g4i2
103=a3b4c0d5e5f3g1h4i0 104=b2c4e3f4g5h0i2 106=a0d0e4f4i1 108=a3e4f2g5h5i4 109=a3e4f0g4i5 111=a5d2f1g4
112=b0d3f4g1h0 114=a2c5d0e4i1 115=c0d2f0i4 116=c4f1h2i0 117=a5b0e4h1 120=a4c3d5e4f3 121=a0d2e4f2i1
124=a3b3c5f1g5h2i1 125=d0e1h3i1 126=b4c2d1e1g1 127=c2d4e5f0i4 129=e2f4g5i3 130=d3g4h5i5
131=a2b1d5f5g4h4i3 133=f4g0i5 134=c0d3e3f4g2 136=c3e5f3h0i1 139=a2b0c2e2f0g0 140=b0c2d2e0f2g2h2i0
142=b2f3i2 143=a2c2h0 144=a5b3h1i5 146=c3f5h4i4 147=a1c2e4f0g4h0i1 148=b0c3e1f5 150=a3b2c3d5e4g4h0i0
151=b4c0e2i3 152=a5c4d1e2h5i3 153=a2d3e0f4g1h0i4 155=e1f2g5i0 156=a1c4d3e1f4 158=d5e3f0g5i2 159=e0f1g2i5
161=a4b1c2f4 162=b0c0f5g0 163=a4b0c1d0h3i3 164=b1d5f4g0 166=a1d4f5h2 167=b0c0e2g2h0i2 168=a2c0e0f0h2i0
169=d4e3f1g1i4 170=a1b3d0f4 172=c1d1e2f1g5h0i3 173=b5c0d3e4 174=a3d0h5i1 175=a2c0d5e1f4i4
177=a4b1c4e0f5g0 178=c3e0f2h2i1 179=a1b1d3e5g2 180=a1b1c5e3g5h3i0 181=b1c2e4f4i5 182=c2e2f2g2i2
183=b0c4f5h1 184=a1b4c3d2i4 185=b1c2d0f5g0h3i1 186=a3d4f1g2h5i0 187=c5d2h0i0 189=a5b5c3g0h3i1
191=a1b4c3d4e2g5i1 192=b0g4h2 193=a2e3f0g4i0 194=b4c1d3g3 195=a0e1g4i4 196=b0d5e4f1g1 197=b5c0f2g0
198=a3d1e0f5i2 199=a3b1c4d5e3g1 200=a0b4c4d3e1f2g2i3 201=a4d2e3f2 204=a3b4c0d5g3i5 209=a4b1h5i4
210=a4d4f1h2 215=d2 216=a4b5d3e3g2h4i5 217=e5f0g3i4 219=a1d5g4h2i2 220=a1b4e4f2g0h3 221=d3g2h4i0
222=b3c5e0f2g5 226=b4c3d4e1g2h1i0 232=a1d3g4i2 234=a2c3f4g3h0i0 237=b2c5d1g1 239=c0d5f3i0 241=a1b2e5f1g4
242=a0b0c3d5f2g3h4 244=a2b4c5d5f3g4h1i0 245=d1e1f5h4i0 246=a4c5d1e2f4g1i3 249=d5e2f2h3 250=a1c1e4i3
251=d4f4h3i1 252=a4c0d3e4f0i5 254=a2d3e1f3 256=d1g3h4i4 258=a4b0c3f4g1 259=d2e2f1h1 260=a2b4d4e0f4h0i2
262=b2c2d3e4f5h0 263=b4e5f5g1h3 265=d2g3h1i1 266=b1c3e3g0h5i2 270=a2b1c1d4f3g3 271=c3d2e5f1h0i4
274=a2d4e5g1i5 277=a5b1h2i5 278=a4b5e2g3 279=a4b1c5d0h2 284=b3c0d4e1g1h5i5 285=b2c5d3e0 288=e4f5h2i5
290=c4d0g3i3 292=a4c4d0e5f3g5h1i1 293=c1d0f3i1 294=a3b2c5d4e5 296=a3b2c4d1e5g1i2 297=a5d3e3f2h5
299=b2d4g5i3 300=a3d1e3f2h4i0 301=a1d5e1i3 303=a3d4e0f4g5h0i3 304=a4d2e1f0h2 306=a0c2e3h5i0 308=a4b5g2h1
311=a4b3c4g2i5 312=b2d2e4h4i1 313=a0d4e1f3h4i1 317=e5f0g2i3 319=a4b0c1f1h0i3 320=d0e1f1h5 322=a3c1d5i4
323=a4d0e3f1h4i0 325=b0c5d1e0f2g3h1 328=a5b3c1d2e2f4h4i5 331=d5 335=b5c4g5i1 336=a2f3g1h0i5
337=a0b5c2e3g4h1 338=a1b3d4f0g1h4 339=a4b0c0f1g2h3 346=a5b3e5f0 348=b0c2d2g3 349=b3c5d3e1f3g2h1
352=a4b2c4d1f1g0i3 353=a0e4g3h4i0 354=a3b4e5g5h1 356=b5c0e2f0h5 359=a2d5e3f5 360=c5d0e5f4g3i3
362=c1d2f3g2h3 363=b5c1d4e4h0 364=a0b2c1d3g4i2 365=a3d0e3i4 366=a2b3c2d0f1 368=a2b2c1g4i5 369=b2e2f3i5
371=b2c5d2f3g5h1i1 372=d2 373=a2c0e3f2i5 374=a4d5e4i0 377=a4c2e5i0 378=a5b2c4d1e1f5g3i4 380=a4b3d5f2
381=b3c2e1f3i0 382=a3c1d1f0h4 384=b4c2d5e1g5h3i4 385=b2d2g3i4 386=a1d1f4h5 387=a4c5d3e0f5h4i1
388=a4c0d2e5i1 389=d4f3g5h2i0 391=a2b3c3e3g0h1i0 396=a1b2g5i0 398=b5c3e2h1 399=a4b0c3d0g5h1
402=b2d5f3g0h3i5 403=a2c3g5h2i1 404=b5c4d1e3g5i2 405=a2b4d0f1 406=d1f0g1i4 407=a5b4g2i0 408=a5b2g1i0
413=b2e3f3i0 414=b1c3d2e0f4 416=a5b3c5g0h2 418=b3f0i3 420=a4e0g5i5 421=b3c4e5f2h3 426=a1d1f4h2
427=a1c1e2i3 428=d4e5h2i2 430=a0c4f2h4 431=a5b3g0h4 434=a1b4c2e3f2h1i4 435=a1d2f3h5i4 437=a4c5f1g4i1
438=b5c0d5f3g0i2 439=b5d4e5f3 440=d1e4f4h3 442=f0g1i2 444=a0c1e2g1h2i3 445=a4b1d3f4g3i1 446=c2e4g5h4
447=a2e2g4h4i5 448=c1d4e0f3i2 449=a5c0d2e2f1g2h1i5 453=c4d3g3i1 454=a4e0f0i3 456=a4b1d0f3i1 457=a0b5e3g3
458=a1c1e4f2i5 459=a4b5c1d2f4h0 461=b0d4e1f1h2i3 462=a3b1c5e1f4g3h0i4 463=a1c5e2f3g5 464=b3d0e5f1h2i3
465=b2d2g4i5 466=a4d2e4i1 468=a3d0f0g1h5i3 469=c3d4g1h5i4 470=a1b3d4e5f2g0h1i3 471=a3b3c4d4h4
473=a0b4e1f0g3h4 474=b3c3d0g5 478=a0b3d0e3f1g4h2i4 482=a4b2c1d3e1f0i3 483=e4f2g2i4 484=a5b5e3i3
490=c3d0e4g3h4 497=a1b4c1e2f3g2h5i5 498=a2b4e3f0g1h1i3 499=b2c2 500=b2c2 507=b4d1f3g0h5i2 509=a5d0e5g4i4
510=b4d3e1g0i4 511=b5d4e4i3 512=b5c3d2e1f0h4i5 513=b0c4d5f0g1i1 514=b1c0d4f3g4i1 515=b5d5g3i1
517=a2b2f3g3 518=b3c1d2e0f4g0h5 523=a0b4c4d1e3h0i1 525=b3d2f4g4h1i2 533=a1b0d0e3g4h2i2 536=a1b1f2g2
537=b3d3g5i1 542=a2c4d3e5f1g2h3 543=a4c2f3h0i2 544=a0b0c4d4e3f1g1h4i3 546=a4b0c2d0e3f1g2i5 547=e4f3g3i4
548=b1c0d1e5g0h4 549=b0d1e0f2g5h4i5 550=d5e3g0h0i1 551=a0b4c2d5f2h0i4 556=a1b4c3e5g5h0 559=a0b2f1g4i5
565=b1 566=b1c0d0g3 567=f2g5h1i5 568=b5c2f3h3 572=a1b0c0e2f3g3i4 574=a1b2d0e5h1i2 575=a4d4f5h3 577=c1
578=b1 579=b0c3d3e1g2h3i1 580=a4b0c5d5e2f2i3 584=a4b4f2g2 585=a0c5d5e4i3 586=c2d2e1h0i3 590=a5d4e5i1
592=a4c2g0h4 593=a4c1d1e0f0g2h5 594=b0d4e2f2i5 595=a0d1f0g4i2 599=a0d5e0i3 603=d1g0h3i4 604=a4b4e1f0g3
607=a0c0d3f3g4h4i1 610=f5g4h0i4 611=a5b1f2g3i0 612=d3e3f0h0 614=a5b2c4e0f0g3 618=a2c3d1e4g3i0
622=a0b0d1e4f2h1i4 623=b2d1f3g1h3i5 625=a4d5e4i1 630=f2g5i4 631=b5c3d0e2f3g5i1 634=b5c2d4e4f1g3i2
635=a2b3c1d2e4f4g5h0 637=b1c0d0e3f5g5i3 638=a5c0g1 639=a3b0d3e0f2g4h1i4 640=d4e2h0i0 642=a4c1d2e4f1
644=b1g2h3 646=a4b0g3i2 649=b1c1d4e1f5h0i3 650=a0b1g4i3 655=b2c1f4h4 656=a4b2e1f4g5h0i2 657=a4d4f0h2
659=b2c0d1f3g0h5i3 665=a5b4d5e4i0 666=b0c4f2g5 671=d0 672=a1c0g2i1 673=b0c1e5f2g1i2 674=a5b0f4g1i2
675=a5d4e1f2g3i0 676=a2b5d4e0f0h1i3 678=a2b3c5d0f5g1i3 679=a5b2d1e3f4h5 683=c3e2g1h2 684=a0c4d3e5f3g2h5
685=b3d4g4h1 687=d0 688=d5f0g2h1i4 690=c2d0g0i1 691=a0c2d3e0f2 692=b1c0e2h5 694=b2c4d5g1 696=a2b0e1g1
697=a5b1c3d4e2f5g4h0i1 699=a1e5g3h0 706=a4b2c5d1e4f5i3 707=a0b5c0d4f3 709=d3e0f3g2h2i0 712=b3c1d3e2h2
713=b5c2e1f0g2i4 714=a3f0g5h1i2 717=a2b3d3e5f3h5i2 722=a2g0h1i2 726=b4d4g0i3 728=a2d2e4f4i3
730=b3c2d0e5f1g2h5 731=f0g4i5 732=d3g5h0i0 733=b1c3d4f2i0 734=c5e0f5i4 736=a5c0g2 737=a4c0d0e5f5g1i3
738=c0d2e0f5g1h5i2 739=d4e4f2i5 740=c4d5e2f0g5h1i3 741=a4b2c1g4h3i5 746=b3d1f2h4i5 748=a2c4g5i1
754=b5c1f4h4 756=a2b4c5d0f3g2h3 757=d2g0h4i1 758=a2b1c0d5e2f0g1h1i3 760=a1b2c0d5e5f4g5i1
762=a3b5c5d3e5f0g2h1i2 765=a0b1c1e2g5h0i4 766=a2b0c1i2 767=a2c0g1i4 769=f4g3i2 770=b0c3d2e2g2
774=a1e2g5i3 775=a5b2h5 776=a5c4e0f2h0 777=b0c4d0f0g5h3i2 782=b0d1g2i4 783=b4c1e5i3 784=a4b3e1g2
785=d4f3g2h5i1 787=d4e5f5i3 788=b0d3e2f4 789=a2b0c3f1g2h5 790=a2b1c2d0e5f4h3i3 791=f1g2h5i2 792=a1d5e1i0
793=a3c5d2h4i5 794=a3c4d1g0 798=c2e3g3h4i1 804=b0c3e2g3i5 807=a0b5c3d4e5f1g0h4i1 809=a2b0c0f5g3h1i3
810=b4c5g4i0 813=a5c0d2e3g0i4 814=b5c2f1g2 817=a5d4e5i3 818=a0b1c5d0e3g2 819=a1b4c4d2e3g0 820=a2b3f0g4i5
825=e2f2 826=b2f0g0 827=a0b3f1g2i5 830=c2d4e5f1i0 831=b3c4d3e2h2 832=c2d0e0g2h0i0 833=a4c3d2e0f5g4i5
834=b2c4h4i3 835=a5c1e4f4i1 837=a1c3g2i1 838=a1d3g5i4 842=a1c2e3g5i2 844=b0c1d3e2f1h0i5 847=a3c2d1e1
848=a0b2c0d2e2h2 851=a0b2c0d0e2f0 852=e0f2i2 853=b0c0h2i1 856=b1c0d2e2f3g5h1i0 857=b1d0f3g4 859=b5e4g3i1
860=a3b2d1e4f0g0h3i1 861=d3e3f5h1i2 862=a1b2d4f5g2 863=a5b2c3f1g5h1i4 865=a4b3e3f1g0 867=b2c5e3g1i3
870=b2c0f1h1 871=a4b5e2g3 873=a1b4d5f2 874=a3b4c3d2g0i1 877=b5c5d1g4h2 879=a3f5g1h2i4 882=d4e3h2i3
886=b2c5d3f0g5h1i0 887=a5b4c1e0f3g0h3 888=a2b3c0d4f5g2h5 889=b0c5d2e1f5g0i3 890=c0d2g1i1
891=a5b3c4d2e1g2i3 892=a4e2g1h3 897=a0b0c3d3e4f5g5 898=a1c3e0f1g5 900=a5b0d1f3 901=d3g1h0i0
904=a0b2d4e5g3h3i5 905=e1f4g2h5i4 906=a5b0c2d3f0g1h2i1 908=b2 909=c2 911=a0b5d4e0f5g2h1i2 912=a2b2e3i3
913=a3d3f2h5 917=c5e2f5h1i3 919=b5d2e2f4i3 920=b2 922=b2c1 924=d3e5f5i0 928=a3b5e4g1 930=b1c5d3e0f3i0
931=a4b1d1f5h2i2 932=a4c2d5f0g5i4 933=a0d0f5h1 936=c0d3e4f2g3h5i1 940=a3b2c4d5e1f4h3 941=a5d2e5f4g1i3
942=b2g4h1 943=c3d4f3i0 946=c4e5g3h5 948=a2d2e3f3g4h5 952=a0b5c5d3e2f1g1i3 954=a4b2c0e1f0g5h4i2
955=a4b1c0d4e5g2h3i0 956=a3c0d0e1i5 959=e3f2g0i5 960=b4c3d1e1h4i3 964=b5c4e0f5i2 965=a5e1g3h4 966=b0d2h0
967=b5c5h2i0 968=a5b3c3e1h5i0 969=b0c2f3g4 970=b5g2h1 971=a3b0d3g2h1 972=c2d0f2g0h2i0 974=a5b4e5f2g4
975=a0d5e4f3i2 976=c5e4f1g5h4i1 977=a1b5c4d3e2h0i5 978=c2 979=a4b1c4d3e5f3g2h2i5 980=b1c4d0f2i4
981=a0b0c4e5h5i3 982=b1c2 984=b2c1d1h0 985=c5d2e0f3i2 987=a0e2f2h0i0 988=c0e0f2i2 989=b1c1 990=b1c1
991=b0d1g5i3 992=a3d4e1g5h3i4 994=a0c4e2f2h3i4 995=a1b1d1e1f1 996=c3e3h2 997=d2e2i3 1003=a1b3e3g2i2
1004=a3b3d3f2 1005=i2 1006=a1b1f5g5 1008=b3c2e3f3i2 1010=c5d1e3f4g5 1012=a3c5d2e4f1g1h3i2 1013=c1d1e0g3i0
1014=a4e3g3i0 1018=c3d3e4h3i4 1021=a0b0e2i2 1022=a0b1c1d5e3f2g2h0 1023=a5d2f1h0 1024=a3b2e2g0i0
1025=a4b1c2f1 1028=b0d0e3f4i1 1029=b0g2h4 1030=c3f1g3h0i1 1031=b1d5e5f3g5h3 1033=a3b5c1d2g5i0
1034=b1c2e3g3h4 1036=a4b1c1e3f5g5i2 1037=a4b2c0d5e0f1h1i5 1038=a5b0c3e5f3g0 1039=c4d3h2i0 1040=c5e0g4h0
1041=b0c1d5e4f2g5h3i0 1042=b3c0d0e1g2 1044=d2e5f5h4 1045=a4b0d3f5 1047=e2f1g3i4 1049=a5c0e5g4i3
1051=c4d5e3f0g2 1052=a5b1c2e4f3g4h3i5 1053=a1b0e3g3 1057=a5d4e1f0i3 1059=b2c5d5g0 1062=a1b3d1e0f0g5i4
1063=a3d3g2h2 1064=c3 1065=e2g2i3 1066=a5d4e5i2 1067=b1c4d0e2 1068=a0c4g3 1071=a2b1c0f5h3
1072=a3d3e3f2h3i3 1075=b0c1f4h4 1076=f0g1h5i1 1077=g3h2 1078=a3d2e2i2 1080=b1e5g5h4i2 1081=b1c0d4e4g4
1082=a1b4c0d0e5f5g4 1083=b4f3g3h2i1 1085=b2c1f5h5 1087=f2g3i0 1088=d4e3f4g0h1 1089=a5d0e5i2
1090=b2d4e1g0h4i1 1092=a5c2d1g3 1095=b5c2f1h1 1096=c4d5f4i1 1099=d4f4h3i0 1101=a5b1c0d4e1f3g5h4
1102=c0d1f0i2 1103=a5b3c2d1e1 1104=c4d2f0h3 1107=c3d3f3h2 1108=b3e5f2h5 1113=a0c3d1e2f0h5i4
1114=b1e0f2h5i1 1115=a0d1e0f2h5 1116=b3c1f0h0 1118=a3b4d1f2 1120=a2d1e0i1 1121=a4c1d5e5f4g2h0
1122=b4c0h0i2 1123=d3e4f3h4 1124=a1c4e0g5h4 1129=a0b1c3d2e2g4 1132=a2b4g1i5 1135=a3b0c1d4g0i2
1138=a1d5e0f3g1h5i3 1141=a4d3e1f3i0 1142=a0b3c4e3h1i2 1143=c5d0f5i3 1147=a1b5c3d5h4i1 1148=b4c2e0h3i3
1149=b3c4e0f5 1150=a4c3d5e0f5g2i4 1152=b2c0h0i1 1153=b0c0d5e1i5 1155=a5b3e2g2 1158=b2c1d0e3i5
1159=a0b3c5d3e4f3g1h4i0 1161=a0b4d3f1 1162=b2e4f4g0h5 1164=a5b4d5e4g1 1165=a0b5d1f2 1166=a3e1f5i4
1167=a0e3g3h1 1168=b4c0d1f0g3h2i4 1169=b1c0d4e4f5g3h1 1170=b0d4e4i5 1172=a0b2d1f0 1173=a5b4c1d2e0g2h3i4
1175=a3b5f1h2i4 1176=a3b1c2d0g0i3 1179=a1c5f2g3h0 1180=a2c4d2e1f1 1181=a0b2g1i4 1182=a5b0d5e0f1h4i3
1184=a1c2d3e0 1186=c5e2f3h5 1188=b3d4e4i2 1190=b4c1d5f2h0i0 1192=c2e0f3g1 1193=a3e0f1i5 1197=d1e1f4i2
1198=a0b1d3f5 1199=a0b4c2d3e3g1h4i2 1200=d5 1201=a3d3f5h0 1205=f4g0i1 1206=a3b0c3d5e1f5h4i1
1211=a4c0e3h1i2 1214=b3c5g3i0 1215=b0c4e1g5i4 1216=a0b2c4g3i2 1217=a4b5d1e0f4g1h3i5 1218=a5b5c0d0g4i1
1220=b1c0e5f2 1221=a5d5e4f4g2h0 1224=a4b3g2h1 1226=a0b1c0d4e3h2 1227=a3b5c1d4g4h2 1230=b2d4e0g1h4i0
1231=a0d0f1h3 1232=a3b4c3d2f5 1233=b3c2g2h4i5 1234=a3c1g0i5 1235=b4c3d4e0f4 1238=c2e5g0h5 1239=b0c4g3h5i4
1240=f4g1h0i1 1247=a1e0g4i4 1248=b3c4d1e5i0 1249=a2d2f4g5h3i5 1250=a5b3c5d1h0i0 1251=a0e4g3h2
1252=e5f2g1i0 1258=b3c1d0e4f2g1h4i2 1260=a4b2g1h0 1264=c5d1f5i4 1266=a4b1c4d0e3f2g3h5i5 1267=c4d4e0g2i0
1269=a0c3d4e2 1272=d3g4h5i2 1274=b1d4e5f2g5h0i0 1281=a1e5f5h4i3 1284=c0e5f4g0h3i3 1287=a2b5c3d3f1g5h4i0
1289=a4b4c3d0f1g3h2 1290=a0b4e0f3 1291=a3b2c3f0h4i4 1292=c2e1g4h1 1293=a2c2d4e5i1 1295=d5e1f3g5i0
1298=c2d4g4i3 1300=a2b4c1d2e0f0g3h5i1 1301=b3d4f5h4i1 1302=b4c0g4i2 1303=c1d0f5i1 1305=a2c4f5g2i5
1306=c3d5f2g1h4i4 1307=a4b2c5d0e3h4 1309=a5d3e4f3i1 1310=a1c2e0f5h3 1312=b1d0e0i5 1314=a0b3g4i1
1316=b0c3f5g4 1317=a2d2e5g0h3 1318=a0c2d0e4h5 1320=a1b0c3d5e5g4 1321=c1e5g2h5 1322=a4d5e2g5h3i1
1324=a1b5e4h3 1325=c4d3h1i1 1326=a0c1e4g1h2i2 1327=b2d4e0f0h3 1331=d2g1h3i4 1332=b1d4f4i1 1333=a2c4e3i0
1334=a4b0d0g1h2i4 1338=b3c4d4e2g0 1339=c3d2f5g2h5i0 1340=a3b1c0e4 1341=b3c3e3g1 1347=a4d0f2g1i3
1348=a3c5f0g0h5i1 1351=b2d3g2h2i4 1354=a4b2e5g1 1357=b1c3d5f4h2i2 1358=b3c0d0e2f1g1i2 1359=c2e0g4h0
1364=a5b0g1h3 1366=a5d1e0f2g4h3 1368=a3b0c2d2e1f1h4 1369=a5b4d2f3 1370=b3e5g1i3 1373=b0d4e2i0
1374=a0b5d4f3 1375=a4d0e3f5i0 1377=d4e4f0h0 1378=c5e2g4h2 1380=a1b2c3d4e0g5h1i2 1381=b4c3e5g0
1382=a2e1f1i0 1383=a4d5e3f4g5 1384=a1e4g0h3 1389=a3d1e3i5 1390=f0g2h5i2 1391=b4d0g0h2 1393=a1c3d4e1f3i5
1396=a3c5g1i3 1398=b3d2f1h2i4 1400=a3d3e0f0i5 1402=a1f5g2i4 1403=b2c2e2g1 1406=b3g1h2 1407=a1d3e5g0i5
1408=b3c2d2e1f4g4 1410=b3d3g1h0 1411=b3 1412=c3e2f2g2h3 1413=b4d4g5h1 1414=c2f0h5i5 1415=a4d4f1h0
1416=a3b1c2e4i2 1417=h2i2 1418=a4d1e0h4i1 1419=a5c1d3e4 1420=a1b1c5d5e2g0i2 1422=b1d1g0i2 1424=e3g3i2
1425=b3c2d2e3f2h2i3 1426=c2e2f3g3h3 1427=a4b4c5d2e1f3g5i3 1429=a5d4f0h0i5 1433=b4c2g5i5 1436=b5d3g0i2
1437=b3d5g4i2 1438=a2c0d3e3 1439=a1b0c2d3f2g0i4 1440=a0d1f5g1 1442=a4b5e4f3h5i0 1443=d1e4f3g5h2
1445=c0d4e3f4g2 1446=a5d0f1g4h3 1447=a0c4e3g1h3i0 1448=b4c0f5h5 1449=a5d5f2h4 1451=d2e1f4g5h0
1453=a4b5c1d3e3 1454=a4d2f1g5h3i3 1455=a0b3c3d4e5 1458=b3c0f5g0 1459=a2b2e3i3 1460=a4b4c1e5f0h1i5
1464=a3b0f1g2i4 1466=a0b1c4d3e0f4h1 1467=b4c0d2e2f0g5h3i4 1468=a0b0e3i3 1470=a2e4f0i5
1471=b5c4d3e1f5g2h4i2 1472=d1e0g4h1i0 1476=d5e4f3g5i2 1477=c5d5e4f2i4 1479=c3d0e4f1g0h5 1480=a5b5f3g3
1481=a2 1482=d1 1483=a4b4f3g3 1484=a2b2e3f2g3h3i3 1485=a2b2c3f3g2h3i2 1487=a0b1c2f2g1h1 1492=a2f3g3
1493=b2d3e2i3 1494=b2c2d2f3g2 1496=a2b3c0d4e2f0h3i5 1498=a3b2d0e5h3 1503=a0b4c5f2g3h1 1504=c1e4g0h1i4
1505=b1d1e2f5i0 1508=a0c2g3h3i1 1509=a0d5e2f1h5 1510=b1c2d5e0f3g5i1 1513=b1g3h5 1514=a4d1e5f1i3
1515=a0b2g4h5i4 1516=a4c2d0e0f2i3 1519=c4d2e0g4h0 1520=a2b2f4g4 1522=a2b2c4e0f5i5 1525=b4c0f2h2
1527=a2b4e1g1 1528=a2d2f3h5 1530=a3d3f1h0 1531=d0f2g4h5i1 1532=a0b4c5e2f5g1i4 1533=a4d0e5g2h0
1534=a1c3e4f4g5h0i2 1536=a5c3d2g4 1541=a0b3d1e5g5i2 1544=b2d0e4h3i2 1545=a0d0f5h3 1547=b3d4e0g1h5i2
1549=b3c4e2f5g4 1551=a5b0c4d4f1g0h2i3 1553=a2b0e5f1h4 1555=d0g2h1i1 1556=a3c4d5e5i0 1557=a0c0e5f2i1
1558=a3b5c1f2h0 1560=b1c4f3h0 1561=a0b4c1d3e3f1h0i4 1563=b3c5d5g1 1565=c4d5f0h3i5 1566=b4c1f2g1
1571=f0g2i1 1572=a2d2e4f5i1 1573=b3c0f4g2h5 1576=a3d3f0h2 1579=a1d2f3g4 1582=a0c3g5 1583=c5d2e1f0i2
1584=b2c0e3i4 1585=b3c2e5h4i3 1587=b5c3e0f1i4 1588=a4b1c3d5e3f2g4 1591=b0c2d3e3g3 1592=b3d0e1f4i4
1593=a5b1d3e0 1595=a4d5e1g3i1 1598=a5d5f2h3 1603=a0b1d3e2g5i2 1605=b0d1f3h5i0 1609=b4c2e1f3
1612=a5b2c5d3e4f3g1h1i4 1615=a0b3c3d2f5g5h0i2 1616=b1g4h2 1618=a4b3c4d0h2i2 1619=a2b3e4f0g5i4
1621=e0f3g1i2 1623=b2d0e3f5g0i2 1625=a5e1g1h2 1626=a4d0e4i1 1629=b2c5d0e0f1 1630=a2f3g4i1 1632=a4d3f0g5
1634=b1c5f4h4 1644=a0e1f3i4 1645=a2d3e2i0 1646=a2b3e0g1h5i3 1652=a5d5f0h3 1653=e1f4g4i1 1656=c4e2f4i5
1658=a1b0d2f5 1659=a5b1c3d0f3g1h1 1660=b5e0f0g4h2 1667=b2c2d5e2f0g1h4 1669=c4d0e2f0g3h2i1 1671=b1c3e2g0
1672=a3b0c5d1e1f3h0i5 1673=a2c4e0i5 1676=a1b3c0e4f4i5 1678=b0d1e5i3 1680=b1c2d3e0i5 1686=a1b4e3f5
1687=b1c0d1e2f3g0h5i5 1689=b5d1e1f2h4i5 1693=a2b5c3g1 1694=b3d4e1f4h2i3 1695=a3b0c4d2e4f5h5i2
1697=a1d1e0f0i2 1698=a3b4c5d4e0f2i1 1703=c5d1f0g2h3i5 1704=a2b2c1d5e4f3g1h4i3 1707=a3b1c5g2
1709=a2b4d2e4f1g3h0 1710=b1d3g3h4i5 1711=e3f1g0i4 1714=a3d3f5g4h2i4 1716=a2b0c3d5e2h0i4 1718=c3f0h2i5
1722=a1d2f2g4h0i1 1723=b3d2g2h0 1725=b1c0d2f3g2h3i4 1726=b0c2d4e2f3g5i4 1728=a1d0e3f0 1729=c3d5e4f2g1h3i1
1732=a5b4c3d5e0f0g1 1734=b5d1e1f2i4 1737=d1 1738=e2 1739=c3d0g0i4 1741=b5d4f3g1h2 1742=a0c5d4g2
1743=b1d3e3f0g3h0i2 1744=b4c0d5e5h3i2 1746=d0 1749=a0b0e4g1i5 1752=a0b5f2g3i1 1753=c4d0e1h2i4
1754=a5d1f4g3h0i4 1756=a5d0e2h5i0 1757=b4c4d0e1g5i0 1759=a3e5f2i1 1760=a2c5d3e2f5i4 1761=a5b3c5e4g0h0
1765=a0b3g2h1 1768=a1b0d4e3h1i0 1769=b5c4f3g0 1770=c0d4h3i3 1771=b4c3e5f2h5i2 1772=a3b2c0d4h3i2
1773=b5c2d0f3g1h4i4 1777=b2d2g3i5 1778=b3c1e0f2 1779=b5c1e3f0h2 1782=a1b0e5g2 1784=a1b5c1d4g0i3
1785=e3f5g1i4 1786=a2e5g0h5i2 1787=f0g5i2 1790=a4b5c1d2e2f1i5 1792=a3b2c4g2 1793=b3c2e1f4g0
1796=b3c0d3e2g5i4 1797=a0b4c0d1f1h3i2 1798=f2g4i1 1800=b5c3d5e1f5g4h1i2 1803=b5d1e5f3g0 1804=b4e3g1h0i3
1805=a0b1c0d5e4f2g4h3i3 1809=a5b5f4g4 1810=b0c2e3g1 1811=a0c5f4g1h2 1812=a5b3c2d3g2h4i4
1814=a5b0c5d4e3f2g3h1i1 1818=b4d2g5i1 1819=a2b0e3h4 1820=a3c0g4i3 1821=a1b1c5d5e3f4h5 1822=a2b5g0h1i0
1824=c3d0f3i5 1825=b3d5e1f2g5h4i3 1827=a2c4e3f3i4 1829=a5c3g1i2 1833=c5e1f1g3h4 1834=f0g4h5i4 1835=d5
1836=b1c3d5e1f0g4h5i0 1838=b4c5h5i3 1841=c0d3g3i4 1843=b3c4f1g5 1847=a4b1e2g2 1848=a3c3d2f4h1
1850=a0b4g0h5i2 1852=e2f4g4i2 1853=a3b1e0g2 1854=a0b5g1h4 1856=a2e4g5i5 1857=b4c5d5g3
1858=a3b0c4d1e1g1h2i3 1861=a0b5h1i0 1862=a2c4e5f1g5h1i2 1864=a3c4d2f2g5h1i3 1865=b4g5h2 1866=a4c4d5f0h3i3
1867=a4b5c2d2e1f1g5h0i3 1868=a0b5c2d3e3f2i5 1869=d4f3h1i5 1870=b3c2d1e1f5h5i4 1872=b5c0e4f1i2
1873=b2c1e5i4 1878=c3e1f2h5i0 1880=b0c5d1e2f5g3h4i0 1884=b1c5f0g2 1885=d5e5f2h2 1887=d4e4f3h5
1888=a3e2g5h1 1889=a0b2c4h3i3 1890=b2d5f3h5i1 1892=a5c2d5f4g0h1i2 1893=b4e5f0g2h5i0 1894=a1d2g5i0
1898=a5b2e4f1g1i0 1900=a0d2e5f5h1 1901=a5b1d3e4 1903=d3 1905=b3d4e1f1i5 1908=a1c3g4 1911=a3d5e2f0h5
1912=a1b1f0g0 1915=a1d1f4h0 1916=c0e4g3h4 1918=b4c1d1f5g5i0 1920=a1b5c4d1e3f3g2h0 1925=a5e2f1i4
1930=b5d1g0i4 1934=a1d4e1i2 1936=a2b1d5e4 1939=a1d5f2g3 1940=b0d1g1h3 1941=a0d0g1h2i1 1943=a2b5c0f4i1
1944=a0b1c3d1f2h5 1945=a5b5e4i4 1947=b2e1f1h3 1956=a4b1c5d2e2f4i5 1957=a3b4d3e5f5h0i1 1959=b3c0h0i5
1961=d1e0f3g1h2 1964=a5b0e4g4 1967=a3b3c1e5f4h5i4 1968=b2c5d1f4i5 1971=a1b1f4g4 1972=a0b3c4d0f5h1i4
1977=a1b1e0f3g3i0 1979=e5f1g1i5 1980=a1b2c0d4g2h2i3 1981=a2b2e5i5 1983=b5d0e0f3h4 1993=a1b2c5d0e1g2h2i4
1995=a0b0c5e2f4g5i4 2003=a3b1e4i2 2004=d4e2f1g0h3i3 2008=a1f3g4h2i5 2009=b0c2d1e4g0h0i5 2011=a4b1e1f2g5h3
2013=a1b2d5f0g4 2014=a5b2c2d5e2f4g3h0i3 2015=b1c3d1f1g5 2020=b2c1d4f1h5 2022=a3b1c2d1g2h5i5 2030=a1c2d5i0
2032=a3c3d1f1g5 2035=b3f4g0h5i4 2036=b2c1f5g1 2037=d4 2039=a3d3e4h0i2 2043=a2b5e5f0g3h4 2045=b3c4f2g0
2046=a5b0c4d5e1f1h3i4 2049=d4g0h2i2 2051=a3b0c4d2e0f1g3h2i1 2054=b1d5e4f0g5h2i1 2055=a1b0d5e2f1h4i0
2056=d1f1h0i4 2057=a5b3d1f2 2058=a5b2c1d1e3h4 2059=b3c1d2e1f5g4h5 2060=a1b4d0f3g3h1i0 2062=a2b3e0f4
2066=a2d5g4i0 2070=a5b4d2e0f2i0 2071=b2e5g4h3 2072=a3b2d0f3 2073=d1e2f3g3i1 2075=a1c2d4e0h3i3
2076=a2b0c1d5i0 2077=a0b1d4e3g4h5i1 2078=a1b5d2h1 2080=a2b0c0d4e3f5g5h2 2083=a1e0g2i2 2084=a1c3d0e4i5
2086=b5c3e4g0 2087=a3b2c5d5e0f0g2h1 2088=e3f1g0i5 2089=d4e1g3h0i2 2090=a3d3f4g1i1 2092=b3c5d0f4h4i1
2093=c2e1f4g2h3i3 2094=a3b3e5f2g2h1i5 2096=a4e3f1i0 2097=a2c5d4g0 2098=e2f5g3i1 2099=a4b3c1d3e5f3h5i4
2100=a2b5c3d3e1f3h2i5 2101=a0d0f4h5 2103=b2c4d2f2g3h0i5 2104=a5b4c2d4e3f0h1i1 2105=a2c1g5
2107=a1b5c1e3g2h2 2108=d3e5f1g0h2i2 2109=a4e1g0i0 2110=a1b5c1e2g2h4i4 2112=b2d5f1g4 2114=a2b4c5d3e1g3i4
2116=c1e4g3h4 2117=a2f0g3h1 2119=a0b5c0d2f4g1h3 2121=a2b1c1d2e1g5i5 2122=a1c2f2g3 2125=c5d0h2i2
2126=a3b4d4e2f4h2i3 2127=a0b4d2e0f4h5 2128=b3c4d1e1h0 2130=a3b4d0f1 2132=a1d2e1i5 2133=d5f2h0i4
2135=b2c3e1f1 2138=a2b4d3e5f0 2139=d5e5f1h1 2140=b5f5h5 2142=a2d5f0g3 2144=a0b3e0f5 2146=a5e2f0i1
2147=b3c0d2e2g2 2148=a3b1d0f5i2 2151=a1d0g4h0i2 2152=d4f2h1i0 2153=b1c1f2g3h4 2156=a4c4d3e1i0
2157=a4d3f5g4h5i3 2158=c2d3e2f0h0 2159=a4c5d2g1 2160=a0b2c3g4 2161=f4g2i5 2167=b5d1e2f0h1 2168=c2d1g5h0i0
2169=a5d5g2h4i2 2171=a2d2f5h4 2173=b0c1d1f4i2 2174=c0d4e0f2g5 2177=a3b4e0f2g1h3 2178=b2c0e0h4i3
2179=e1f4h3i4 2180=a3b1c0d2e0f4g3h4i2 2181=a3b2e2f4g5i5 2182=a4b5c4e3f0 2184=c5d4f5i0 2185=a0d2f3g1i5
2190=b0c1d2f5i4 2191=a2b0c4d3f2g3i0 2192=a4b0c5d0e1f3g5i2 2196=a2b3c1d4e5g4h0i3 2197=a3b4d2e2f0g2i3
2198=a1d1f0g5h3i5 2199=b2c1d2f2g4 2200=a3b2d4f4i0 2203=b2c3f4h4 2204=a0b1c4d5e2f4g3h0 2209=a5b2c1e3h0
2212=a1e0g0h3 2213=a5b0g3h2 2214=a4c1d5g3i5 2215=a1b0c5e4g5i3 2216=b4d1e3f0h2 2217=b5c0f1h1 2219=c0d4f1h5
2220=a5b3c3d2e4g0h5i2 2221=a2e4g1i3 2224=a3b0f5g2i2 2227=a5c4f3g4h1i1 2228=a3c0d1e2f4g0h2i4 2230=a1d0e1i3
2234=a4d3e4i0 2235=a2b0c5e1f5g4h2 2236=b2c5d1e1f4g1h4 2237=a2b1d5g0h2i5 2238=d2f1g4h0i3
2240=b0d1e2f5g3h2i5 2241=b5c3e2i0 2243=b3d2f2i3 2244=b5c1h1i3 2248=a5b3c0d2e2 2250=a5b5c4d4h4
2252=a0c2e5g1h5i0 2254=c3d1e2f5g0h1 2255=b1c5d0e0g0 2256=a5c3d2e2 2258=b3c1e0g2 2259=a1b4c1d3e0f5g0h2i2
2261=b5c2d2e4g0h2i4 2262=b3d5f0g4 2263=a0d1e0f3g2i4 2264=c1d0f1i3 2265=a4c4d3e1f3g0h0i1 2266=a2b3e0h5
2268=a0b4c0d5g2i1 2272=b1d0g0h2 2273=a3b0c5d5e4f4g0h2i1 2276=b0d2e2f3i5 2277=a0b3c5d3e1f2g5h4i4
2279=a5b4d1e2 2281=a4b3d4h2i1 2283=b3d2e1f0h4 2284=a2b3e1f4h0 2288=a0c2g5 2289=f2g4h3i4
2292=a1b4c4d1e4g2h0i2 2294=b2c0e4f4h3i0 2295=c4f0h2i2 2296=b3c0f1h1 2297=a3b2d5e5f0g5h0i3 2299=a0b4e3f0i4
2300=b0c5d5f2h5i3 2303=a5b4d4e2f4g0h2 2304=d4f0g3h2i5 2305=e0f3g2i5 2306=a0c3d0g4h2i3 2314=a2e0h4i4
2317=a4b1f0g2i3 2319=b1c2f5g4 2321=a0d4e4i0 2323=a4b5c4f1g2h3 2324=a5b0d2e1f4g5i2 2325=a0b2d4g5h3i5
2326=a0c1g2i3 2330=a0d0f5h4 2331=a5b1c4i1 2333=b5c2e0i4 2335=a0b1c5d4h1i3 2338=b5c3d3e2g4
2340=b0c5d4f2g4i1 2341=b0c2d5e5g5 2344=b5e5f3i4 2347=a4b2d1g4i0 2349=b0c1d2e5 2351=a1d1f3h0
2352=a3e4f0g5i0 2354=a4b1d0e4f1i3 2358=b0f4g4h3i2 2360=a1e5g3h2 2362=b0c0f2g3i3 2364=a1b3c2e1h3
2367=b5c3f2g4 2368=f4g1i3 2369=b3d5f1h2i0 2370=a1e2g2h3 2372=d3e3f5h4 2373=a4b2d4f0g5i1 2379=b4d0e2i4
2380=a3c5d3e1f1 2381=a4d4f0h3 2382=a0b3c1d4f5g4h5i0 2384=a2c4f3h0i3 2388=a3b1c4e2f5g2h5i3 2389=b1d2e2f0i5
2392=a1b2d4e3f0i5 2393=b0c2d0f0g1h3i5 2394=b2d4e4i3 2397=a2b1c4e5h0 2398=a3d5h1i2 2400=d0e1f5g0i4
2401=a3b0c1g2 2403=a1c5d5f0g4h2i3 2404=a1b3d4f4g0i2 2405=a5b4c2d4e1g3i5 2408=a3c0g2i4 2412=b5d1e1g2i5
2413=a1d1f0g3i3 2414=f2g1h5i1 2417=a2c2e3f5h1 2418=f1g5h2i5 2421=f3g0i1 2422=a0d0f3h1 2423=b4c3f2g0
2428=a5d2g1h4i3 2429=a2b5c1d4e1g2h3i4 2430=a2b2e5f1g1i5 2431=a3b0d0e2g5i3 2436=a5d5e1f1g3i2
2441=c5d3e0f2i3 2442=b3f1i3 2443=e2f3g3i2 2445=a3b0c0d1e2f5g5h3i1 2450=a0b3c5d1e1f2g1h2i0
2452=b5c2d1f0g1i3 2455=a3b3e5i5 2457=c3e4f2h3 2458=c1d0g0h2i4 2460=a1d1f5g3h4i3 2461=c5e3g2h3
2462=a2e2f5g4h3 2463=c0d5f5h4i2 2464=a1d5e3g1h0 2465=a4b4e2i2 2466=a4b4f2g2 2467=c2e1f4h1 2469=b2g5h4
2472=c3d3e0g1i0 2475=d4e1g2h4i1 2477=b5c2d0f1g0i5 2478=a0b4c5e3g5h2 2479=a5b4c2d0g3i2 2483=b0f0h0
2492=d1f2h0i3 2493=a0b1d5f5g3h3
@ S2494 S2495 9 66 97cdc72b62b1ec517c400e4b4a80f4390a8ebfb6e07ba41403090b6f4bcb10b4
1=a0b1c1f5g2i2 3=a5b2c0i5 4=b4c3d0e5f0h2i5 9=a3c3d0e3i0 10=a3b3d0g0i3 18=a3b3f5g5 19=a3b3f0g0 21=c3e0f4h0
22=e4f5h2i5 23=a4c2g3i4 28=d5f0g3h1i4 30=b1c0d1e5g2h5i4 32=b4c0d3f5h1i4 34=a1b2d0e1g2h2i4 35=a2b2c4f0
37=b3d3e0f0i3 38=c0 39=a5d5f2h3 41=e3f0i0 42=a3b5e0g4 47=a4b1c4e0f2g3i0 56=b4c3d2f5i3 59=a5 60=d5f0
61=e5f2g0i4 64=a5b4c0d1e4 65=a5b5e5h5 66=a4e3g0h2 67=a1b3d4h0i1 68=a0b5d0e5f4g3h1i3 73=c3f1h4i4
76=a4b2d5e5g3i0 77=a4c3d3e2g0h3 78=a0b1d0e1f3g4h5 81=f3g5h0i5 82=f2g0h5i0 83=b2c0g1h2i0 86=a5c2d2e4i3
87=c4e2f4i1 88=a1d0e2f0i5 92=b4c3f0g2 93=a5c1e2i4 96=a1c4e5i2 98=a3c4e2h2i3 100=a4d4g1h5i1 101=a0c0e4f2i3
102=c2d4f1g2h0 103=a5b1d2e1f0h2i0 104=f1g0h5i0 105=a4b3c5f5g3 110=b2c4e3h0 113=b4c1d3e3h5i2
114=a4b2e1f2g3 118=a2b1c4i2 119=c2d0f2i3 120=d4 121=a3c0d2g1 125=a4b0c5i4 126=a2c1g1h5i0 129=a5f3g1h2
135=a5d5e4f4i3 137=b0d1e2g4i2 140=a3d2g0i5 141=a2b5c4d1g1h3 144=f0g3h1i3 145=a3b1e2g2 146=c5e5f2g1h2i4
147=b2c0d4h3i2 149=a5d2e1f2g0h1i5 151=b1c1d5e1f0g3h2 158=a2b4c0d5e5f3g5h3i2 161=a5b5d5f0g5h5
162=a0b4c3d2g2h5i0 164=a1b2e0g4 168=c4d0f3h5 171=b1d0e1f4h2i5 172=a5e2f1g0i1 174=c3d4f5g3i5 176=a3c5e2i1
177=a5b4e1f5i4 178=b3c0d5f1i0 179=b3g1h4 180=a5d4f3g4 183=a0b2e4f2g5h4i0 188=b2c5d4f4h0 192=b3g2h5
193=a5b0c5d1e2f3g2h4 194=a5d5f4g0h3i0 195=b5c1e2f3h4 196=a1c1d2e4h0i4 197=a2c4d4e3g5h4i3 198=c5d0f5i2
199=a3e4g5i5 201=c1d4e0f1g2 205=d0g4h3i5 206=a4c5f4g2i5 207=a3e0h3 208=b4d0e1f3g3h0i1 209=b2d2e0g5h3
210=b1c5d4f0g2i5 211=d5e5f0i3 212=b0c3e0 213=b0c5d5g4 215=d0 216=b1d5g5h0 218=c2d3g2h5i5 219=a5d5f1h2
222=a4c1d5g0 227=c5d3h2i2 232=a4c0d4e0f2g3h5 233=a4b2c4e3f5 237=c1d5g5h0i2 238=c4d0f2h5
239=a3b0c0d3f0g0h3 240=d1e0f0h5 242=b5e0f0i3 246=c0e3f3h0 247=b0c0f3h3 248=a2b0c4d2e3f3g5h1i4
249=c3e1f2i4 251=a2d5e2i3 253=b4d2e4f0g5i5 255=a2c5e0f3g5 256=b2d1e2f4h5i0 258=b4c3d0e1h5i3
259=c0d1e5f2g1h3i4 266=a2c0d4g3 269=a3b5e4f2g4i3 270=d0e0g5h4i3 276=d3e3f4h4 277=b3c2e4f2h3
278=a2c2d5f0g3h4i4 280=a4d0e4i2 281=a4c2f0g2h5i0 284=a3d4e4f3g1i5 285=a5b2d5h0i1 286=a2c4d0e1i3
287=b0g1h4 291=a3b4c3f1h2i2 294=b0g5h4 295=b0c2d5g4 299=c0d5f0i2 302=b2c5d0e1f3g0h4i2 303=a5b5e3f1g1i3
305=a3b5c3d1e2f4g2h0 307=b1c3e4g1i2 308=b0c1e4i2 310=a3b1d3e0i4 312=a1b1e0f5g5i0 314=a4d1f0g5
316=a1d0e1f3g4i2 318=a5b3d4e5g3h3i0 319=a5d1e0f3i4 321=d1e5f1g0h3 326=c0d3f3h1i5 327=a4g0h3i1
330=a2b3d1e0f1g4i0 331=b3c0d5e2 332=c2e1g1h3i0 335=a5b5c1d4f2h3i2 336=a2b3e4f1h5i5 337=a4b5e5h3i1
341=d5f5h0 342=h5 344=a0e5g3h5i0 345=c4d0f4i2 347=a4c3g0h0i1 348=d4f1h0i5 350=d0 352=c3f2h5i5
353=a0c1d3e3g2h0i4 355=b1c2d4e0f4i0 358=d2f3h4i1 359=a2b3e4f2g0 360=a3b4g1h5 362=b1d5e3f2g2
363=a1b3d5e4f0h2 364=c4d1f4i2 365=a5c1e0i3 368=a4b1c5e0f5g2i1 370=a4c4d0e5 371=b2c1d0e5f5g3h4i1
372=d2e4f4g3i0 373=a2b0c1g5 374=b2c0f4g3 376=a1d3e2f4i3 377=a4c5e4g2i3 380=b1e3f5g3h5 381=a2e3f1g4h2i5
382=a2b3e1f0 383=a2b0c4d1f2h0 384=a4b4d1f2h5i2 385=a4d4f5h3 386=c3d0g0h5i4 387=d5 388=a4d5e5f2i4
389=a4b1c5d4e0g3 390=b1c2d3e4f5g4h0 394=c2d2e0h1i5 396=a1d4f2g0 398=a1d4e4f1g2h0i3 399=d5e5g0
400=a4c3e1h5i3 403=c1e0f0h4 406=a0b3c3e3f0g0h3i3 408=d0g5h0i5 409=d0e4f0h4 413=a1b2f2g4h0 414=a4e5g5h1
415=b2c1d3e3h5 417=a0f5g4i1 419=b3c1d5e5f1g2h4i3 420=a5c2d1g3 424=a4c2d3e5g1i0 428=b1c2e3f5i2
429=e3f1g1i3 433=b3c5d1e2g0h4i5 434=a4d1e4i0 437=a2c3d3e1i5 439=a3e1f2i0 441=b1c0d4e5 442=a5b2c5d0e3f1g3
443=a3c4d1e1f2 446=b0d5g0h0i4 447=a2c3d3e5i4 448=a2c2d5e0g0h3i3 451=a5d3e5i1 452=b3d2g1h2i5 453=c5d3f2h4
455=d2 456=a4e1g1h2 457=a5b1g2i3 460=b5c5e5g3 462=b0c3d5e5g4h1 463=a3b2c1d5e3g2i4 464=b5c3d0f2g0h2i1
465=b2c5d5e3g2 467=b1c1d2g0h3i2 469=a5b2d5e2f4g3h0 470=a5b5e2i2 476=a2c1d4e5 478=b1c2f4h4 479=b4c4h3i2
483=a1b1f5g5 487=b3d3g2i1 495=c2e4f5g0h2i0 496=a2c3d1g4h4 510=a3d0h1i4 513=a2b0d1f4 514=a4d1e1f2h4i5
516=a1b1f0g0 520=a5b5e2i2 522=b2d4f4i2 526=d3e0g4h3i0 534=a2b2e5i5 535=e2f3g3i2 536=c2e5g4h5
542=a1d2e4f5h2i4 543=a3b3e5i5 546=e3f4g4i3 547=a0b5e3g3 548=a4d4f3h1 553=b4e3f2h2i1 554=f2g4h0i4
555=a2d3f5g4 558=b3d2e2f0g1 559=a3b1d4e5g4h2 561=a5b4g1i3 565=a4b4f2g2 566=f5g1h4i1 567=b2c1d2e5g1h0i0
568=f0g3i5 573=a0d3e1f0h5 574=b1c0e5g2 579=a1b3c2d2e5 581=b3c2g3i5 583=a1b1e0i0 584=a5b0c1d0e3f2g1h4i4
585=a3b0c5d1f3g2i5 586=a3c2d5i1 589=a1d5e1i0 592=a5b3d4e4f5h3i1 598=b1c0d4e3 600=d1e5f5h3
602=a3b4d3e4h1i0 603=b0d0g5i4 606=a2b4e2f0 610=a2e5g4h1 611=a2b4d1e1g1i2 612=a3b4c1i3 613=a0e5g1h2
616=a4c3e2f2i3 617=a4c5e2g4h1 619=b1d1g3i0 620=d5f1h4i3 621=a2b2f5g5 622=b3c1d2e2f4g2h4 624=c1d3f1i0
626=a0b1e4f5 628=b0c2d4g4 630=a5c1d1e4g3h1i4 632=a0b0f5g5 634=a5c3d5e3g1h2 636=a3c2d5e5f2g4h3i1
637=b4c5e1i3 638=f5g2h4i2 641=a2b0c4d0e3f0g5i2 648=b2c3e5g1 651=b4c3e5f0i1 652=a1b0d1e0f3h5i2
656=b5c2e1f1g0h3i2 657=c3d1f1h0i2 661=b2d0f3i2 664=b1e3f3i4 668=a2b4e4h3i1 670=b5d4e3g0i5 671=a0b2e1g4
673=a2b3c3d2e3f0h5i1 677=b0d1e1g4i0 680=a2b3d4e5f2g4h0 681=a3b5c0f4g0i1 683=e2f1g4i5 684=a0b1d1e3g2h3i0
685=a4c3e3h0i1 687=a3b2c2d3e2f4g5i5 688=b3d3g2i5 689=b5c3d5e4h4 690=c5d1f5i2 691=a2b3e1g0 693=c2d4e3f1h0
694=a0b0e1i1 695=a4b4d2f0g0h2i1 698=e1f4g0i2 705=a5b4e3f1 709=b2c4d3g0 710=a3b5c3e1h2 711=b0d4g1i3
713=a1e3f2i4 718=a4c0g0h2i3 720=b2c1e0f3i4 721=a3b1c0d3e4f4g5h2i0 722=a5d2e5i0 725=d0e0f2h2 729=a1b0c3f0
731=b5c1d0e0f4g0h4i2 737=a2b0f1g4i4 738=a1d0f4g3 740=a5d2e3f2 745=a4e1f5i3 747=a0b4d1f5 748=b1d1g2h4
753=a4g3h5i1 756=b4e0f0g3h5 757=a5f2g3h4i0 759=d2g0h3i3 761=a1d1f4h3 763=a5b2c2d5e2g4 765=a1b5c0i1
766=a3c2d5e0 769=b2c0d5e5g5 772=b0c2d3e1 774=b1d2e2g4i1 776=a4c5e1f3h2 783=a2c5d1e3f4h1i4 784=a5e4f1i0
786=a3c5d2e0f2 787=b2d1f5g3 790=a1d1f5h0 791=b4c0e3f1g5i4 793=a1d0f4g5i3 797=a2b0c5i2 800=b1e2f4h2
807=a4d0g3i2 808=b5c4f0g1h3i4 810=c4f3h1i2 811=b2d0f4i2 813=a1b3g5h0 815=b1c2e3g5 816=a1b2f0h1i4
817=b4d3f1g3h1i0 819=c0d1e5h2i3 820=a0b2e3g4h2i5 827=a1d1f5h3 829=a0c1d1e4f2g2h1i4 830=b5d1g4i3
833=a0b0e2i2 835=a5b0c5g4i3 836=a3b1c2d1f1g0i3 843=a5e3f2g3h2 845=c2e4f5g1 846=b4d4e0f4h0i3
849=a5e0f0h1i2 852=a3b2c2d0h3i0 855=a2e3g4h5 857=a4c1d0e2h3i3 860=a0d5e0f2g1i4 864=a2d2f4h1
866=a3b3e4f2g2i4 867=b0c3d1f5g4h0 870=c1d5f5h2i4 872=a0b1e5f3g5h3i0 874=b0d2f2i0 876=a3d3f1h0
878=d5f4g2h3i0 879=a0e1g3h4 880=b0d0 881=a2b4e1g5h1i2 883=a1c3d4e0f5i4 885=a3b4f1g0h2i5 886=a3b1d4f2g2i4
887=a4b0c1d2e2 890=a0b4d3f2 897=d1e2f2h0 903=b5c5d0f1g2h4i2 909=a3d3f5h2 912=a2d2f5h4 914=a0d5h4i3
915=a0d0e2f2i4 925=a1c5e3f0h3 927=d3f4h0i2 931=a0b4e1h3 937=e2f3g1i0 938=a2e5f4i1 942=a3b2e0f4
943=b3c0d4e0i4 947=a5c1e0f4i2 950=b4c1g4i0 953=b3c4d0f5g1h2 954=b2c1e0f0g5i1 963=b3d0g0h5 966=a5b1g4i2
967=a0e3g2i2 970=d0f0h4i3 973=a0d3e0i5 974=d3 975=b1d1g0i2 984=a5b4g0i1 985=a0d0e3f2g5h1i5 992=b2
993=a5c0g1 999=b5 1000=b5 1002=b5c2d5e0f5g3h0i1 1006=e5f0g0i5 1008=a5b5f1g1 1009=a1b3c3h0i5
1010=d3e0g5h3i0 1012=b1d4e5h2i4 1013=a5b4c2d4e1f4h1i5 1017=a5b5e1f0g0i1 1020=a4c5d5g3i0 1021=a2c4g5i1
1022=a1b0g2h5 1026=b5 1028=a3c1f5g3i5 1030=d1g4h2i2 1032=a0d3e0i4 1033=b0c3d0e1f5 1036=a1c3e5h2i3
1037=a4b3d2e0f1g1h4 1038=b2d2g1h3 1039=a4d0e3f2 1040=a3b1d0f5 1050=a0d3e5f3 1051=a0d2f4g1 1052=f2g4i3
1053=a2b1e0f3h5i5 1055=a0c1f4g0h5i4 1056=d1 1057=a1c5d3e3f5i0 1059=a4b5d5f0g1i2 1060=a3b4e3f2
1065=a2b2d5e1f4g0i4 1070=a3c1d3e1f0g5h4i5 1071=a0b5c1d0e4f4g2i1 1073=c5d4e4g4h1i2 1075=a1b0c5d4e4f2g4h2
1078=a5d0f4g4h5i0 1079=d1g3h0i0 1080=b3c5d3e0f3h0 1085=b2d1f1i2 1086=c1d5f3h4i5 1087=b3d0e0g2i3
1088=a2d5e2i1 1091=c0d2f0i1 1093=a3c1g1h4i2 1095=b1f1h4i3 1096=b2g5h3 1098=a5b3f2h4i2 1099=b1c5e2g1i4
1106=a5b0c1d2e2f5g3h0i1 1109=b5c4d5e0f5g1h0i2 1113=d0 1114=a1f0g3h4i2 1115=b0c4f1h1 1122=b2c5e1f0h1i0
1123=a2b3c5g1h2i3 1125=e5f2g3i1 1126=b2g1h4 1127=a4c3e1f0h1i0 1128=a2e0g5h4 1129=a4b1c4e3g5h5
1139=b5c5d3f0g2h1 1140=a1c4e3f5g3h5i1 1142=b2e4f1g5i1 1146=b4c2e5f1i2 1147=c3d0h1i2 1149=c2f3h1i1
1150=c1d4e0g3h0i2 1154=a1b4d2f3h3 1155=b1c0e4f5g4h5i2 1156=a0b4c3f3g4 1157=a5b5c0e4f1h0i4 1158=c1e2g4h2
1163=a2b5e1g4i0 1166=b3c2e1f3g5 1167=a4b2d4f1h5i0 1172=a3b5d4f1i5 1175=a4d3e3f2i1 1177=b3c2e5f4h3
1178=a2d2f0h4 1179=a5d4e2f4i3 1183=b0d1e4f4g5h3i2 1185=a2b2e1i1 1187=b1d5e5g3h1 1188=a0d3e5f0g3
1192=a5b4c3f4g1h0 1193=a1b2e3f4 1195=c3e4g4h0i2 1196=a4b2e3h5 1199=d0 1200=a5b4c1e3g0h4 1202=b2
1206=a1b3d5e4g2h2i4 1208=b2 1214=b4c3d5e2f4g0h3i0 1215=a5c0d5e4f4g1h3i0 1216=a3b1g2h5 1218=b0c1f3h3
1219=a3b0c5d4e2f3 1220=a0b0c5d3e2g5h2i4 1226=d5g1h0i0 1227=a3b4c0d5e5f3h4i0 1230=a2b3d2e1g0h5i4
1231=a2c4d0g5h2 1233=a5b4e0h3 1234=b1c2d1f1g4 1236=a3e2f1h1i3 1237=b4d5g5h1 1243=b2 1244=b3d3e3f0
1245=a0b3c3 1246=b3c4d3f3g5h0i1 1247=b0d0g1i3 1249=c4d2e1f5g2i3 1252=e0f3g3h0 1255=a5b1c4f1h3 1257=b4g3h0
1259=a1b5e4g4 1261=a4b3c2d3f3g1h0i4 1266=a0b0e5i5 1273=a0d5f3g2i1 1278=a5c3d1g0 1279=a0b3c0d3g3
1280=d2e2f4i1 1281=a1b4c1f3h5i5 1282=b1c2d4e3 1283=a3c1e4f2h4 1284=a0b3c0d0f3 1285=c0d0g3 1289=a2b1d0h2
1290=a4c0d3e1i2 1291=a2c1e5h5i2 1295=a4e1h5i5 1296=a2d1e2i3 1298=a0b5g4h3 1299=b1c0d3e3g5h2
1301=a2b3c2d1e0f5g0i4 1302=b5d2e4f1h0i5 1303=a4c1d2e3i0 1306=b5c4d3e1f2h0i0 1308=a4b5d5e0f5g2h0i4
1311=a4b2c0d5f1 1316=a3d3f4h2 1319=b4d2e2g0i4 1323=a5b3c2d2f4g3h0 1324=a5c0d5e0f3g4h2i4 1325=c5f3h4i0
1329=b3c2h2i5 1330=a3e2f4i5 1331=b5e0g3i5 1332=a3e5f5i4 1333=b3c0h4i3 1335=a1c4e3h4i3 1337=b5c5h3i4
1338=a2b1d1e0f1g5h0i2 1340=f1g2h0i2 1345=a0c4d3e0f4i2 1346=a3b5c3g4i1 1347=a1b5c3d2f3g5i4 1350=a4d5e4i1
1352=a2b1c3e5f4g5h4i2 1353=a3b0h1i5 1356=b5c4d0f1h1i3 1357=a4b5c4d1e0g2h2i0 1358=b4c1d4f3g1h2i2
1365=a4d2f5g0 1366=b1e0f3h2 1369=d5 1371=d1e2f5g4h0i0 1372=a1b4g5h0 1379=a4b3d1e5f0g0h4i1 1382=a1c4d4e2
1388=b5f5h0i2 1389=b3d2f5g4 1390=a1d5f0g4 1392=a3b5c2g4 1395=b5c3f1g0h4i4 1396=b3c5e4g1 1398=b3e4f4g5h0i1
1399=a1c3g2 1400=a0b0c5d5g1i4 1401=c0d3e2g0h4 1402=a5d5f0h4 1407=a4b4e5f3g3i5 1409=c5e1g2h1 1412=a0b3h5i1
1413=b0c1f2g4 1421=b5c2f0g4h3i3 1426=b1g4h2 1427=a3c4e2g3h0i5 1430=a0b4c3d1e1h0 1431=a4b3d2e5f2g0
1436=a2b5c3f5 1437=a4b0c5d0e2g1i4 1438=c3d4f3i5 1440=a4c3d1e5i2 1441=a2d0e2i1 1442=a0d0f1h3 1444=c1e2g0h2
1446=e1f5g4i3 1447=a1d2e0i2 1450=b1c3d4e5f2 1451=b5c1d0g0 1452=a2c2d4f1i0 1453=a3b5c0d4e4f3g2h5i0
1455=a0b5d3f3g2h2 1456=c3e0g3h0 1457=a3d2e1h1i5 1459=a5b0c4d2e2f3g2h3 1460=b5d5g2i3 1461=a0c3d0e3f0h3
1462=b0c3e3g0 1465=a3b4e4f1g2h5 1467=a4b4f2g2 1469=d0 1471=a5b5c2d2h2 1476=e2f4g4i2 1477=a3d3g4h5i4
1481=a0c0d3e4i2 1482=e3f5g5i3 1485=a1c0e4g5i3 1486=c5d4f5i3 1487=d3h0i0 1488=b0e0h3i3 1495=a0b2e5f4
1497=a0e2g1i1 1499=a0b0d0e0f3g0h0 1503=c2d4e1g2i0 1504=d2g2h5i3 1506=a3b2g5i4 1509=b0c0d3f4g1h5
1511=c2f0h3i5 1513=a1b2c2d0e3f5g5h1i0 1515=c1g0h2i4 1519=e3f1g1i3 1520=a2b2e0i0 1523=e4f3g3i4
1524=b5c5d1e5h0i3 1529=a2d2f3h1 1532=a5b5e2f3g3i2 1533=a4b4c1e2f5g1h2i5 1535=a1b0d1f5g2i3 1538=b5d0e0f3i4
1539=a2b2c0f3i4 1541=a4c4f0g1h3 1543=a0b3c2e1h4 1544=b2d2e3f4g1h5i5 1545=a5b5e0i1 1555=a5e1f1i4
1556=a3b0c3d2f4 1557=b2c3f1g4 1558=a1b4d5e0f2g2h1i5 1560=a4c5e0g5i1 1561=c3f1h0i0 1562=a1c1d2f2g5
1563=d5e3f4g5i0 1564=a1c0d2g4h4 1570=a1c0e5i4 1571=f1g3h0i3 1573=b1d0f4i1 1575=d0e2f1h3i0
1577=a0d2e5f1g1i2 1578=b1c0g0h4i3 1586=c4d1e1f3h5 1590=a2b2c1d0f5g1h3i5 1592=a2c5d4e4 1596=a5b4c2g1i4
1597=b4c1e2g0 1598=a3d3f5g1h0i1 1599=b2c5d3f0g4h1 1605=a2c1e2h5i3 1607=b0d5g5h3 1613=a1b4d1e4g3h5i3
1614=a3b4g1i0 1615=b4g5h1 1617=b2c5d4e3f3g0h1i5 1623=e4f2g5i1 1625=c1d2f1i5 1626=a0e3f2g1 1629=a0d0e5f5i3
1630=a2d5g3i1 1632=b3c0d0g1 1635=b3c4d4g2 1638=a4c5d5f5h4i2 1639=a5b2e5f3 1642=a0c2e4f1h3 1643=a2c2e5i0
1649=d3f2h1i4 1651=a0c5d1f3g0h1i3 1652=e2f3g3i2 1655=b2c5d1e1h4i3 1659=b2c5g1h4i5 1660=b0d5e2i3
1661=a2e4f4i5 1666=b3c1e0g2 1669=c5e3f4g1h3i2 1670=a0b5e4f0g1 1671=a5d3h2i1 1672=b2c3d1e4f0h4i0
1675=a2b5d5f5h4i2 1676=c3d4e1f1g5h2i3 1678=c0d1f0i5 1682=b3c3h0i2 1683=b3d3g1i5 1686=a5e3f4h2i2
1687=a3b3c2d0e5i1 1688=a5b0d0f4g2h3i3 1691=b5c3d2f1g2h1i4 1693=b0d5e3g1i0 1696=c3d5f2i4 1699=b3d1e3i2
1703=a3b3c4e1f2g4h1i2 1708=b1c3d4f2g5h1 1709=d1e2f1h2 1713=b2d2e0g1h4 1715=a3b4c1g5 1721=a0b5d4e3g0h2i4
1722=a1d5f2g3 1724=a5c4e4g5i2 1729=a5b4e2f3 1732=a3c5d0e0 1733=d5g0h3i3 1738=a0b4c0d2e3f1g3i5 1739=b4g0h1
1740=d5f5h3i4 1741=b0e1f2g5i2 1742=a5b3d4e2f2h1i0 1743=b1c5d0e0g0 1745=a2c5d5f0g3h4i1 1748=b3d3h2i2
1753=a4b1c5f1 1756=a3d5f0g0h3i5 1757=b4g2h1 1758=a5d5e0f0i2 1759=b3c4e0g4i1 1760=b5c1e0f2g2h1i0
1764=b0e4f1h4 1765=a3c1e0f0g4 1766=d1f1h4i3 1767=a4c4d3e2i1 1770=b2d2g1i4 1771=b1e4g2i1 1778=a2b0e2g4h1i4
1780=a0d3h1i4 1783=a2d5f4g1 1784=a0b0c1f4 1785=b0c4e3f3i1 1792=a5b2d3f0 1793=a0d1e0i3 1795=c5f0h1i1
1799=a5b4c4e4f3g1h0i1 1802=d3e4f0h1i3 1803=a5b0c2d5f3h4i2 1804=a3b3c3d4f4 1806=a5c4d1f5h2
1807=a1b3c5d0e0f4h4 1808=a1b1e5i5 1809=a3c1d2e5g2i0 1810=a3b1c4d4e0f0 1811=a0e5f4h1i1 1814=c1d3e3g5i1
1820=b5c2g2h0i0 1822=b1c5d0g0 1825=a1b2c1d0e4f5g4h3i3 1826=a5c2g0 1833=b1c4d5e5f3g2h1
1834=a5c0d2e2f1g2h1i5 1837=e0f3g3i0 1840=d2g0h1i1 1841=a5c5d1f2h0i0 1845=d1 1847=a0b4c0d3f2
1848=a2c1e0g3h1i0 1849=a2d4e5f4 1851=a4b4e0f5g5i0 1853=e4f5g2i0 1855=a4b1c0d3g1 1856=a0b0e3f2g2i3
1857=b4c0f5h5 1861=b5c0d3e3g3 1862=a0b3e4f0g5h3i2 1864=d5e3g0h5i3 1865=a3c0d4e5i2 1867=d0f3g4h1i2
1868=a1e4f5i2 1869=b1c0d2e2f3g2h3 1871=a1b2c5d4e3h0 1879=a1b4c0d2f1 1880=b2d3e5i2 1881=b4d4g5i0
1882=a4d4f3h0 1883=b4c0f1g0 1884=a5e2g4h1i3 1885=a0b5d1e4g5h2i3 1886=a4e3g1h2 1887=a0b0f4g4 1888=b5c0f4g1
1889=a3b3f0g0 1892=a0b1c0e2f4i5 1893=a3b5c2d0e3i4 1894=a1d2f5g3 1902=b3d4e4g2i3 1904=c1d5e0f4g5h2i3
1907=a5e1f3i2 1908=b5d1e0i5 1909=a4d3f1g3 1911=a3b3e2i2 1914=a2d2f1h4 1915=c1e3g0h3 1916=a4b2e3h5
1917=e5f0g0i5 1919=a0e1f4i5 1921=b5c0d1e2g5i4 1923=f0g2i5 1924=a3b0c0d3e0g5h2i5 1925=a3b0e3f4
1931=b2d3g3h1i2 1932=b4g5h3 1937=a3b1c4e3g1i0 1938=a4d2f0g2 1939=b5c2d5f5g0h1 1943=b3c1d4f5g4i0
1944=a2b2e5i5 1949=a1c1e0f5h2 1952=b3d3g5i4 1959=a5e0f5g2i4 1963=a1e2h0i5 1964=b1g4h0 1968=b3e0f2h4
1970=a0b3d5g5h4i0 1974=a3b3c5e0g1h5i0 1976=b2c0d4e1f0g2i3 1978=a5d0f4i1 1979=a5d3e5i4 1980=b3c1g1h4i4
1982=a0b2c2e2g5 1985=b0c0f5g0i0 1992=b5d1e5f0g4 1994=b4d4g3i0 2001=a1b0e4i3 2003=b3c5e0f4g2h2i0
2004=b2c4g0h5i5 2007=a5b1c4e0f2h3i3 2009=a2b5g4h1 2010=a3d3f4g2h0i2 2012=b1c2d2g0h2i3 2013=f3g0h1i0
2014=b3c5d3e4i0 2016=c2d3e3g0i2 2019=b0d2e5h0i4 2021=a4c3d2i1 2022=d4f2g5h1i0 2023=e2f0g4i3
2024=c0d2e2g1i0 2026=b3c4d1e2 2028=a5e3f4i1 2029=d3g3h4i1 2032=b5c1f0h0 2033=a2b4d0f1i4 2034=a2c4e5f2h3
2035=a4b3c3d4e3g2h1i2 2037=a2e3g1h5 2038=a1c3g5 2039=b3e1g1h5i4 2041=a5b2d4e2f0g5h4 2042=f1g0h3i0
2045=a4c3d1f3h4i0 2048=b1c3d5e0f4 2052=a5e4f0i2 2055=a5b3e4g0 2058=b1d4f0g2 2060=b4c2d2g1 2062=b0c2e5f5
2063=a0d3g3h2i0 2064=a4d4f2h1 2065=b3c2f4g1 2070=a1b5g0h4i0 2071=a0b1c3d1e5f1g4h5i0 2075=a1b4c4d1e4f2g0h3
2077=d1f2g4h3i0 2080=a0c5f5 2082=a3d3f2g4h1i4 2083=d3 2085=c0d5f3i2 2087=a2c0e4f5i3 2088=d1
2089=a0c2d2e4f3g3h2i4 2090=d0e0g5 2091=b2c4f3h3 2092=b4c0d4e3i5 2093=c4f0g4h5i0 2095=a3b5h5 2096=c1d3f1i5
2097=a2e5g4h3 2099=d2f1g4h0i3 2100=a5b0c2d4e5f2g0h0i3 2102=b0c3d4e4f1g4h1 2105=b0c1d1f3i5 2110=b3d3g2i4
2111=b4d2e1i0 2112=a0b3e2h1 2113=c0d1f0h2 2115=b5d3g1i0 2116=a3c2g4i3 2118=a4b1d3f2g4i2 2120=a4d4f2h3
2121=a4d4e5f5i2 2124=a1b0d3f1g3i0 2127=a2b1c1d2g4h3i4 2129=a0b1c1d2e4f3g3h0i2 2131=a3b0f4h3i2
2132=d1e1f0i5 2136=e3f5g2i4 2140=a4c2f5h5i1 2141=a3b4e2f5g1i2 2142=a0b1c1d0e1f2g3h4i3 2144=b3d0e2f4h1
2145=a2c1d0e3f4h2i0 2147=a0f3g2h4i5 2148=h0 2149=a4d3e4i2 2151=a3b1d2f3 2152=a4d4f5h0 2155=b3c2f5g2
2158=b4c1d5e0f2h0i2 2161=a3d0f1g5 2164=b2d0f5h2i1 2165=b5c3h3i4 2167=b0c3d3e4h2 2170=f4g3h5i3
2172=a2c5d4e0f3g2h4i3 2174=b5c4f0g2i1 2175=a1d3e5f2h3 2176=a4b0c1d0e3f0g2 2180=a1d1f0h3 2181=f2g1i3
2182=c2e3g4h3 2183=a0d3e0i1 2187=a0e2g4h1 2189=d4e3f3i1 2191=b5c4e2f1g2h3i3 2195=a0c2d2e1 2196=a2d5e4f3h5
2197=f3g4h0i4 2198=c4e0g3h0 2199=a5b5c1d1e3g4i3 2201=b4d5f0g2 2203=a5b3f2g1i4 2206=a3b2g1h0 2208=a0e5f1i2
2211=a3g5h2i4 2213=c0d1e2g0h5 2214=a0b5c4d4e1f1i2 2216=b0d2e0f5i3 2219=a0b4d5f2 2223=b4c2f0g5h1
2225=a3c5d4g2 2229=a4b3c2g0 2230=a1c2d5e4f3g3h1i5 2233=a2b5c5d0f3g3 2234=a1e3f3i5 2235=a5b0c4d0f0g2h1i5
2237=a0d3e2f3i5 2240=a2b0c5d4f5g0i1 2241=a0d1f3g4 2242=c3f0g0i2 2243=a3b3e5f2g2i5 2244=b5
2246=b0d1f4g1h4i5 2250=a0b2c3d1e0f3g2h2i4 2254=a5b3d4f1h2 2257=a4b4c2e3f1h3 2258=a2c3d4f1g3h5i5
2262=a5c4e5f4i0 2263=a1b3c4g0 2265=a1b4c2i1 2270=a0d5e0i3 2271=b3e4g5i0 2273=b2g4h3 2274=a4b5c4f0g3h1i1
2275=b3c5d0f0g1h1i2 2278=b1c4d0e0g0h2i5 2279=f4g0i3 2281=b5 2282=a3e4g5i0 2283=b0d4f5h3i3 2284=a3d2g5i0
2286=b5 2287=a2c0d1f4g1 2291=a0d0f3h1 2293=c1d2f0i3 2295=b1c2d1f0g2h3i3 2296=d3e1f1i4 2297=a5b0d2f1
2299=a4b4e1i1 2302=b5c3f0g3i0 2303=d3e3f2i4 2304=a0c0d2e4f2g1h1i4 2305=c5d3e3h0i1 2307=a2d3e4f3
2308=b1c5e2f0i3 2309=a1b0d2e3f5h4i4 2312=c0d4e1h2i2 2313=b4c5d2e3f3g1h0i5 2316=b2c1e0h5 2317=a3e1g4h2
2318=a0b2c5d5e1f1g2h4i3 2319=a1b1e5i5 2322=a1c0d2e4i5 2329=a4d4f0g5h2i5 2330=d3e0f5g3h2 2334=a4d2e4i0
2336=c0d4g4i5 2337=a2b2e1i1 2338=e4f3g5i1 2339=a0b5c4d5e3h1 2340=a0b3c0e2f1g2h4i4 2343=a1e0g3i2
2344=d0e1f0h1 2345=a5b5c1e0f3g1h0 2346=a0d2e1f2 2347=a0c1d2e1f3g0 2348=a1b4c3g2 2350=b5c4d5e3f5g2h3i1
2351=c2e0f5h2 2354=a1b4h0i1 2357=a4c5g2i0 2360=b5g0h4 2361=a1d1g5h4i5 2362=c0e5f3g0h1i1 2363=b4d5e2f3g1
2364=a4b0c1d5e0g4h5i2 2366=b1c5e0f3i5 2369=a2b3e0f0g4h1i5 2371=a3c5d2g4 2372=b0c0f5g1h2 2379=a2f2g3h0i4
2380=b2d1f3g4 2381=a3d1e0f4h1 2385=a1b3g5h2 2387=b0f3g1h0i4 2389=d3f0g3i1 2391=b4c0f2g0 2392=b4d3g3h0
2394=c2f2g4h4 2397=b3c1d1g5 2399=a2c5d5e3 2400=a2b5d4f0 2401=a1b2c0e3 2402=a3b0d3e4f4g2h1i5 2404=d5f1h0i2
2405=c0d5f3h1 2411=a2b3d4f1g3 2412=f3g5h2i5 2413=a3d3f0h2 2417=b4c5d4e1f4g0h1i3 2419=b2c1d0e5
2420=b1c3d4e4h5 2421=f2g1h5i1 2423=f1g2i0 2427=a2c5d0g4 2429=a5b5e3f2g2i3 2431=e0h0 2432=c3d2f1g3i1
2433=d5e0f4g2h1 2434=c4d0f5g2h5i0 2435=a1b0c4e5i4 2436=e5i5 2437=a0c5f0g0h5i0 2439=a0b3e2f1g5h0i3
2440=c3f3g1i5 2445=a3c2d5f5i3 2446=a4b4c0d0f1h0i3 2452=a0b5d1e3 2453=a0b0f4g4 2454=a0b2c0d1e4f1g5h5i4
2456=a2b2f1g1 2457=b2d2g5h0 2458=a1b5c4f3g2 2459=a0d0f1h5 2460=a5b2e0g3 2462=a5c5d2e1f0g1i4
2464=c1d2e3g1i0 2468=b1d1g3i4 2471=a4b4e5i5 2472=a1c3e4f4g0 2482=d5 2486=b2 2487=b2 2491=a5c1g4
2492=a1b3e1f0
@ S2493 S2494 9 215 ec76dc0a529e5a4a5c37f25c873e779f4ac6bd5238639b55611a74ce3888bf83
65=a3b3d3f5 86=d0 87=d5 120=d2 143=d5f1h2i0 241=a1e4f3i5 285=d1 318=d0 320=d2 352=c5g3h1i0 364=d2 367=d5
386=b5d0e3g2i5 393=d3 405=a4b5d4e0g2h1 431=b4 446=d5 454=d0 508=d1 513=d2 521=d3 669=d2 685=d3 712=d2
765=d0 816=b3c1d2e2g5h0i3 818=b5c2e4h3 938=d1 954=b1e4g2i1 973=d4 1084=d4 1164=d5 1171=d1 1272=d4 1289=d1
1301=d1 1318=d5 1332=d2 1420=a3c0d0e1i5 1429=d3 1439=d5 1465=d1 1497=b4 1516=a5b5d5 1565=b3 1567=b3
1569=d3 1572=d4 1579=b3 1637=d3 1735=d4 1770=a4d2e5g3h4 1788=d1 1803=b4 1864=d5 1911=b4 1917=b3 1918=d3
1925=b4 1927=b4 1967=d0 1982=b3 1997=b3 2082=a5b3c0e1g4 2194=d1 2236=d2 2367=a2d0e5f0i3 2398=d3
2438=b4e3g2i4
@ S2492 S2493 9 285 e78fae4681cd221434863ba8ab4fa4823f5af189c1b9e8378ae823d07d2aa432
3=a1b5c4d5e3f5g2i1 4=a4b2e4f3 5=c1d0 6=a1c1d0f0i1 14=a5c5e0f5 15=d1 16=c0d1 17=c0 18=e5f4g4i5
20=b1c0e3f1g4h3i2 21=a2b0c0d2g5h3i5 23=c3f2h1i1 24=b5c3e4f0 30=a0b2e4g5 31=b2c5d0h2i5 32=a1b5d2f0i5
33=a1b1e0f3g3i0 34=a3d4e3i0 36=c3d2f4g3i4 39=f3g4h2i4 40=a2b4d5e0f2g5 43=b1c4e5f5 45=a2c1e1f5g2h5i3
46=a1b3c4e0f0i2 47=a5d1g4i3 50=c1e2f4h1 51=a0b0d4e5f2g2h4i5 60=h0 66=b2c5e1f4 67=b0e5f1h3i0 69=c1
70=b2c3f4h4 71=d0 72=a5b2e4g1 73=b1c0f3g5 74=a3b2c1g4 75=a5b2c2f1i0 77=e1f5g5i1 78=b2c4e3g1 80=d1
81=b5d5e3f5g0h3i2 82=f0g5h4i5 85=e1f0h0i1 86=b0d4f5h0i2 87=a1b4c0e1i3 88=b4c4d1e4f2g0h3i0 89=b0c2e1f4
91=a4b3c0d1e1g5i0 92=f5g1i2 93=a2c3d4e0i5 95=a2c4e5h4i5 96=a2b0d3f2i0 98=b3d0g4i5 101=b5c1f5g2h4i0
103=a3b0d5f3 104=b0d3e1i2 106=b5d5g3i2 108=a5b2c1d4h0 113=a3d1e5g4h2i0 115=a4c3g0i4 118=d1g4h5i5
119=a0c5d4f0g2i5 120=b4c0d0f0g0i4 121=c2d4f2i5 123=b0c2d5g3h1i5 125=a2b3d5e0f5h2i3 126=a3d5e2g3
127=a3c4d5f4g1h1i0 128=a2b5c3d0e0f2g4h5 129=b4c5f1g2h0i0 132=b3c0d0e2f1g1i2 133=b2c3e5f5 134=a4b5d2f0
141=b4c0d5e5g5 143=a2d0e5f0i3 144=f5g0h3i0 147=a3d5e5f0g1 148=a3b5c2e4h4 149=a0e4g5h4i0 151=b2c3d4e4f5g0
152=a4b0c2e3f1g3h1 153=a0b2f5h1i5 154=a0b4f3g2i5 156=a2c3g3h1i5 157=a4b0c4f1g3h2 158=d4g0h1i1
162=b2c1e5f2g3 168=c1d2f4i5 170=a4b1d0f5 172=a1b4c5d0h3i4 173=a4d2g3i5 174=b4c1e0f4h0i2 176=c4e0f4g5
180=a3b2d5e0f1g1 183=c5e1g4h1 186=f2g0i3 191=a1b5c0f5 194=c2d3g5i4 196=c0e1f5g4 197=e1f0g0i1
198=a0b2c0d5i3 199=a0d0f1h3 200=d4f3h1i5 201=a3d5e3i4 204=c5d1f4g5i4 208=a1b3d4g2i2 210=a4c0d3g1
211=a1b3d2e2f1h3i4 213=a4b4e0f3g3i0 214=a1b3c2d0e0i2 215=a0d4e4f2i1 216=a5b5c3d1f4g3h0 217=a2c0e1f4g0
219=c1d0e4f3g0h2i5 221=b3d2g3h3i5 224=b0c5f2g5i2 231=a3b1d2f4h4i2 232=a0c5e1i2 236=b4c5d3e1f2g3i4
237=d5e4f3g1h0i1 239=d5e5f1h2 240=a5c2e3f3g1 242=a5b3c2d1f0g5 244=a0c4d2e5 247=b3d1e1f4h2i3 249=e0f5g2i3
254=a5c0e3f4g0h2i2 256=b2d0e0i3 262=e2f5g3i0 263=a1b0c1e3f5h4i4 265=b5c1f1g5h5i3 268=b2d2g0h4
269=d1e2f2h0 271=d5f0g2h1i4 274=a1c3f5g1i5 275=b3c1d2e2g2 277=a4b2c0d4e1f1h5i0 280=b0d0g3i4
283=a2e0g5h0i3 284=a0e5f1i2 287=a4b3c2d2e0f0h1i5 289=b0d2f4h1i1 290=a2b0d3e2f1g0h0i5 293=a5d4f2g0i3
294=d1 295=a0b1c0g3i2 296=a3b4c2f4 301=a3b3e5f0g0i5 302=a1b5c2e0 306=c2e1g1h4i5 308=a0e3g5h1
309=a5b4e0g1h1i0 310=e3f2g2i3 311=a3c1d2e5g0h3i4 313=c2d1e0f5h4i1 314=a5c0d1e5f0i3 316=b1d5e1f4g0
319=a4b2c5d0e0h1 322=c0d3g4i4 323=a4b5d0e1f2h4 324=d5e1h2i2 325=a1e0h5i5 328=c5d5f0g3i1 330=a3c4e5f2g2i1
333=b3g5h4 334=b0c1f3g1 335=b1e0g3h2i5 336=f2g3h5i3 342=b4d4g1h3i3 343=a4b2c1g0 346=a1f5g3h3i2 348=h0
349=a2d4f5g5h4 350=b2c4e1f5g1i0 351=a5b1d2f4h0 355=c2d1e1g4i2 356=a4c5d1e2g3 357=a1b5d3f0
358=b1c2d0e5f2g4h3i1 359=a5b1d0g3h5 361=a5b0f4g3i1 362=c2d0f2i4 363=d1 366=b2d0e3g1i2 368=b5c0e3i2
369=a2b0f0g4h5i2 370=a0b4c5d3e3f1 372=b3c5e4i2 373=b3d2e4h2i4 375=c3d4e5g1h0 378=b5d4e4f1g4h1
379=b0c2f4g3h5 381=a3c5d4e4f5g1h3i0 383=f0g3h1i3 384=d2f4g2i1 385=a3c2d5e1i4 387=d1f1h0i4 389=a2e0g1h3
392=b0c4e3f5g3h5i1 393=a2c3e1g4h3i1 397=h5 398=a3c4e3g5i2 403=a1b5c4d2e2g2i1 404=a0b0d3e4f5g5h3i4
405=a3b0d3e4f4g2h1i5 406=h5 407=a4b4c0d3e1f2g0h1i2 409=a0c1f1i0 410=a5c2f4g4h5i1 413=d4 414=d0
416=a0b3d2e4g1i4 417=a5b2d0h2 418=a0b0f4g2h5 419=d1 421=c0 422=b4d2e1f0g0h2i1 423=a2d2f5h1 425=a0e2g1i3
427=b2c0e5g5h3 431=a4f4g1h0i3 432=b3c5g2i2 434=b4g5h0 435=a3b4c2d1e2f0g3h0i1 436=d0e3f1g0i5
437=c1d3e2h4i1 439=a1b3c3d2f4g4 441=b5c1d5e0f5g4h0 443=a3c5g2i3 444=c5d4f5i1 445=c4e3f1i5 448=b1c4f5g5i0
449=c1d2f1i4 453=a2d2e0f0i3 454=d5g0h3i3 456=a5c0g0h3i4 460=a4b3c0d2f4g2i3 461=a4e5f3g5h3 467=b3d2e4i1
471=b1f3i1 473=a5c4d0e2f3h1i1 474=c4d5g5h1i2 475=b5c4e1g3 476=b4e5f3h1i4 478=c1 480=e5f3g3i5 481=b2c2h1i0
482=a5b3e1i2 483=e1g1 484=d0 485=c4e0g5h0 486=a3c4e0f0g2 487=b2d2h0i0 489=c0d1 490=e0g0 491=a4c4i4
494=a4b0c4d2e1g1h5 500=a4b4e4f1h1 501=c4d1e1f4h4 506=a4e2f3h3i0 507=d5f1g3h0i2 512=a1b3c5d1e2g0
513=b3c5d3e2g0h2i1 515=c5d0h4i1 518=a4b3c0e5f1g0h2 520=c1d5f0h4 521=c0e5f4h5 522=a5d5e3f2g0h4i0
524=a5b5e2i2 525=c5d5e0g2i0 526=a4b4f4h1 527=d4f1g1h1i1 530=a2c5d3e1i0 531=b4f4g1h4i1 532=a3c3d0e1f4g1h5
533=a0b0e1i1 534=a4c1e0f2g1i5 535=a3b5c0d4e3f0g5h5 538=d2f2h4i1 539=b2g4h5 540=e3f0g0i3 541=a0b0e3i3
543=a2d1g5i3 544=a5b5c1d1e0f2g2h1i0 545=a5b4d3e2f5h1 546=a1b4c1d3g2h2i0 548=b5c0d1e3h4 551=a2d1e1f0i4
552=a0d0f3h5 558=f5g4i3 559=a3e4g2i2 560=a5c5e4h0i0 563=a5b5e3i3 564=a5b4c0d4f4g2h3i5 566=a3b4e5f4g2i3
567=d5f4h1i2 571=e3f4g5h0 572=a5b2c2d5e2f4g3h0i3 573=a2c3d0e5i4 576=a4b4c5d5h5 577=a4c4d5e0i1
579=c4d2f4i0 581=a4b2c0e2f3g4i3 583=a4b3d4f1 584=a4b5d0g0h3i4 585=c1d3f1h2 587=a3c0d1g4 592=e0f2g5i3
593=a4c3g1 594=a0d5e1f2i3 596=a4d3h1i0 598=a4b3c1d5f1g2h4i3 600=b0d2g3h5i2 601=c5d5e2f5g3h4i0
603=a4c1d4f0g5h3i1 604=a1c3d0e1f3i2 605=c2d1g4i4 607=f1g5h4i5 608=a4d3e1h3i2 609=b1d0e4f5g3h2i1
610=b0d0g5h2 611=a4b4d4e1f1g4h1i1 614=a3b5c5f0h3i4 617=c3f2h5i5 618=a4b3c1d4e5f5h2i1 619=a3b3e2i2
620=b4d4g0h2 621=a5b0c3d1e5g0 622=a0d4e0i5 626=a3c1d2e2 627=f0g4i5 630=a2b2f0g0 631=b2c1e3f0i5
632=a0d4e5f2g2h0i4 634=b5c3d0e4h1 636=a5d5f4h1 637=a0c5d1e4i3 638=d1e5f5h0 639=a1c5g4i1 640=b4e0g0i1
641=a0c4e2f2g5 643=a1e5h0i4 644=a3d1g5h4i2 646=c2d3f1h4 647=c5d2e3f5i1 649=c0d2e1g4h4i5 650=a4d4f1h3
654=a3d2e4f2i5 662=d0f4g2h5i1 664=a0b1c5e2g2h4 665=b2c2d1f0i5 666=a1b3c2d4f0g4h0 668=d3
670=a2c3d4e2f0h3i1 671=a5d5f4h2 672=d1g1h2i5 675=a5c1d4e3 676=c3e1f3i2 678=b1c0d5h1i0 679=b1d1e4f1g5h4i3
680=a2d3e1f1g5h4 681=b0c1d1e3f5g5h1i3 682=c2f5h4i4 683=a2d2f0h5 684=a4c1d0e5f3i3 685=b0c0d5e4f2g2h3
686=d5f0h4i1 687=a3b0e1g4 689=a5c4d2e2i3 692=a3b3f4g4 693=b0e5f5h3 694=a4b3e3f1g0h5i0 695=b0c4g0i2
696=a5d3e5i1 698=b3c4d3e2g1i5 699=a4b1e4h1 700=b1f4h4 702=a5b0c3d1e0f4g5h1i4 704=b1c5d1e3f1h3i0
705=b2c3f5h5 706=a5d4g1i2 708=a1c5e3f2h1i4 709=a3b4c0f4 710=b0c3f2g1 711=a2b0d3e5f1h4 713=a4b0c2f5h1
715=b4d1e4i3 716=c2d2e5g3i5 717=a2b2c5g0i4 719=a5c3g1 722=b1g3h4 725=b1c1e1g3 727=a3b2e1g5
728=a4e0f2g0h2i4 729=c2d3h1i1 730=b3c1f5h5 731=a3b0c1d1e2f2g0h5 732=b1c1d4f1h4i4 735=b3c4e1g0
738=e4f0g1i3 739=d1e4i4 740=a4b1e1f1h4 741=b2c0d2e3h3 745=c3d4e2g3h1 746=b5d2g3i1 747=a3d1e1f4g0
748=a5b1c0f4g3 751=b0d3e2i0 752=a2c4d1e0i5 754=a5e2f1i4 756=a5d0f4i1 759=a4d4f3h0 760=a3b4c3d1e0g5
763=a3c2e1h0i5 764=d5 765=b3c4d3f3g0h1 766=b4c0d3f2i1 767=b5d0e2f2i3 770=a5b4c3d4g3i0 772=c3d4f5h0
779=a4b1e3f1g5h3 780=f2g3i5 782=b3d3e0f3h0i5 785=a4d4f1g5h0i5 787=a1e3g2i4 790=a2b0c2d3e5g4 791=b2c1d4e3
795=b4d4g1h3 796=d1e4f4g0i3 799=a5d3f1g0 800=c2d5f5g3h0i1 803=b1g4h5 806=a4b3c2d5e5f4i2 808=e0f5g4i1
809=d3 810=a4b2c5f2 812=d5g1h5 813=a3d5e0h4i1 815=b4d3e3g2i4 819=a5c1g1h3i2 820=a0b0f4g4 824=f4g5i2
825=a4b5c2d3e2f1h1i3 826=a5b4d3f0g4i2 828=a1b1d5e0h0 832=a2d1e5f1i0 834=b2e4f0h3i1 835=b1c5d5g3
837=b2g1h0 838=b4e3g3i2 839=b5c3e4f4 841=b1c0d1e2f1 842=a1b2c5d0f5h2 843=b2c1d1g5 844=a1c5g2i1
846=a3b1e5g0 847=a2b3c4d0f5g0h5 850=b1d3f5g0h4i2 851=a0b4e0f2 854=a5c0d3f0h5i1 855=b5c4f1g2 856=c1d4g4i3
857=d3e2g4h5i4 858=a2b0e4f5 859=b4c1d2f0g5h3 861=a4b1d4e2f2h5i3 862=b5c0e4g3 863=a5b3c1e5f1g3i0
864=b4d3e1f1g0h2i5 865=a2b3c5d0e4f2g0h1 866=b1e5g5i2 867=a5b0c3d5e2f2 868=a3b1d3e1f4g2h0i2
870=a2c3e0g4h2i1 872=d1f4g5h3i2 873=b5c1d4e1i4 874=f4g0h2i0 877=a1b2c2d5e4h1i5 879=c3e5g0h5
880=a0c0f3g2h1 883=a0c3g4 885=a0b4c5e3f0h1 887=a3d3f4h5 888=b2f0g3h5i2 889=a5c4d1f5i0 893=b5d4f2h1i5
894=a5b5f2g2 895=a2e1g0h4 898=a4c2e0f3i4 899=a4b3c3d0e2f5i0 901=b2d5e1i3 904=a2b1g0h3 907=a4d4f2g5h3i5
909=a5b5e2i2 913=a2b3c1e0i1 914=b2c1d0e4f0g3h3i4 915=a1b4d5f1g0h4i2 925=a2b0c1d4f3g4h3 928=a5b2g1h4
929=b1c4e5f3i0 933=a4b0c5d5e2g0h1i3 936=c5d3e2f5g1h1i4 937=a1e5f5i4 938=a3d5f3g2i4 942=a0b2c1d4e1f5g0i4
943=a1b5c2d4e4 944=a5b1c4d2e4f3h3i2 947=c2d0f4g5i3 950=b3c0f4h2 952=a0b5c2d5e3f5g4i0 953=d4 957=e2f3g4i5
961=a5b1c2d4e4f3g4h3i5 964=a2e0g0h3 965=b1d2e0f3g1h1i5 966=a1b5d4e5g1h4i3 968=a1c2g5i1 971=b1c0d2e5
973=d2f4h3i5 977=a5b3c2f1g0i5 978=a4b2d3e0g5i0 982=b0c2e3i4 983=a1d1f5g0h2i0 989=a2b0g1i3 991=c4e0g0h2i5
999=b4d2f5g0h1i3 1000=a2b2c3f1 1007=b5d2e1f3h5i4 1010=a4e1g0i0 1011=b2c3d2f2g0 1014=a0b3e2i5 1016=f3g1i4
1018=b2c4d1e3h0 1019=a0e2f4g3 1021=b1d0e0f4i3 1022=a1c4d3e2f0g4h2i0 1025=a1c4d2e2i0 1026=b3g1h0
1027=b1d1g5i2 1028=b5c1d3e0f1g5h5i4 1030=a4b3c0d4e2f2h1i0 1031=a5c1d2e2h0i1 1034=b3c4d0g0 1035=b5f3i5
1036=b0d1g4i2 1039=e4f5g5i4 1040=b2g0h3 1042=a1c3d1e5g2 1043=a0f1g2h4i4 1044=c4d5f4i1 1046=b3d4e4f2h2i5
1047=a1b2c5e2f3g1i3 1048=a5c3d5e3f0g4h1i4 1049=a5b0d0e3f0 1051=a0d2e4f4g1h3 1054=a0c3d0e3f4i2
1056=b5c1d4f2i1 1057=b2c0e4g2i1 1059=a2b0e1f2h0 1064=a3c5e3f5i2 1068=a2d2f3h0 1069=b1c0d5f2g4i3
1071=b1d1e0f3g5h4i4 1072=b4c3d0f1h2i2 1073=b3c0d3f3g2h4 1076=a0b0d3e2f1g1h3i2 1078=a5b5c4d1e2h2i3
1079=a5b0c3d1e1h0i3 1080=b0e4g2h3 1083=a4d5e0g3h4 1084=a3b0d4f5 1085=d4 1086=a5d0e5i2 1087=a3b3e2i2
1089=a1d5e1i4 1092=a2b3d0h5i5 1094=c1d4e5f0g1h5i0 1096=b1f0g0h5i4 1097=a0d4e0i3 1099=a2d4e2i5
1101=b5c1e2f3i0 1102=d2g5h3i0 1104=a4b5d4f2 1105=b2d2g4i3 1107=c3e1g4h1 1108=a3b2c5d4e4f3g1h2i5
1110=b2c4d5e5h2 1111=b3c0d2e5f0h3 1112=a2d0e1g4i1 1113=a4c1d4e3f3g2h5i1 1115=a2b5d3f1 1119=b0c3d2f4i3
1121=b0c3d5e5f2h0 1122=c5d1g1i2 1124=a0b4c3d1e2f0h5i4 1125=b0d0g5i4 1126=b3c5d3f3g4h0i2 1128=c1d5e1f0g2
1129=a5c3e0f0i3 1133=f0g1i5 1136=a5b1c5d4e2f4i2 1138=a5b1e0h2 1144=a0c4d2g1h0 1145=b5c1f4h4 1147=a0b0e1i3
1148=a4b3d1e5f5 1150=a4c1g4h3 1152=c2d5g1i5 1153=a3d0f4g1 1155=a4b4e3i3 1156=b4d5e5f2g5 1163=a2e3f3g4h1i0
1164=e5f4g2i1 1165=a0b1c4e2f2g1i3 1167=b2c0d0f3i4 1169=a4b0d4f1 1170=b0c3d4e2h5 1171=b4c5d0e0h1i4
1174=b0c3d4g4 1175=c1e0g5h2i3 1176=f3g4h1i4 1177=a4b1d2e0f5h3 1181=a2b4e5f3h0i0 1187=b0c2d4e4h1
1190=a4c1d5f2i2 1191=b5c4d0e1 1192=a3d2e2f3g4 1193=b0d0g1h4 1195=d2e5f0g2i1 1196=b3c1e4f5h2
1197=b5c3d1e1f4g2h5i3 1202=b1c4d4e5h2 1203=a2d0g3i4 1207=a0c2d3e3g1h0i5 1208=d4g1h2i0 1211=a5c4e1f0g1h0i5
1215=b3c3h5i0 1216=b5c4d1e1g1 1217=b2f1g3h4i1 1221=a1b0d3f2 1223=f4g2i3 1224=a1b4e3g3 1227=a1b0c3f2i2
1228=b1c1f0g4h3 1231=a0e3g5h2i1 1232=a1d4e5f3g2h5i3 1234=b2c0d4e4g4 1236=a5d2e1f4i0 1237=f0g3h4i3
1239=a5b3g0i2 1244=c2e5g4h5 1246=a4d4f5g1h2i1 1247=b0d3e3i4 1249=c4d2f4i3 1252=a1b5d2f1 1254=a0b5c5f1g2h4
1255=e0f3g2h4i1 1257=a2c3e1f1i3 1259=d4f0h5i2 1261=a5b4c2g1 1263=a5c2d4e0i1 1264=a3b3e0i0 1265=a0b5c3g5
1266=c5d0f2i5 1268=a3c5d1e5f4g3h4i1 1270=b1c4d2f5i3 1271=a4c4d5e2i0 1274=a0c4g4h2i1 1276=a1d4e1i5
1280=a5d3e5i0 1281=a5e3g4h3i5 1284=a0b3d0e3f2h1i5 1287=a5b2d2f4g3h1 1288=a0c3d2e5f1g3i4 1289=d2f5h3i1
1290=a3b4c5e0f2 1292=a2d0e3f0h3i2 1293=b2c0d3e3f5g3i4 1295=a2b3c0f2g1h3i0 1296=c3d2f3h0 1297=a5b4d0f3g4
1298=a0d3e5f3g2h5i0 1299=a1b5f0g3i2 1300=d4 1301=b3c4e5h0 1303=a2b3c1d4e5g4h0i3 1304=f3g0i1 1305=b2e1g1i3
1312=a0b0e4i4 1313=a2b5d4e1f3g0i5 1314=a2c3d5e4f0g3h1i1 1315=a4c4e3f2i5 1317=a2b5c1d3e3f1g4h2i5
1318=c5d2e2f3g0h4i5 1321=a1e5f5h4i0 1322=a2d2f1h5 1323=a3b2c0d1e3f0g2h2i5 1327=a2b4c1d0e3f2h5i4
1328=b4c3e1f5h0i0 1329=a1b4c3d5e5f0g5h0i1 1330=a1b3c1d0f2g5h4 1331=a1b5d3e1g5h5i2 1333=a2b2e0f1g1i0
1334=b4f3g5h0i4 1335=a1c4d5g4i3 1336=b0e1f5g1h5 1337=a2b3c2d5e1h0i0 1338=b4c1d0e0f3g0h3i5 1342=a2c1e5f3h2
1344=b0c2f5g2 1345=a4d1e4i0 1348=a1e5f4g5h4 1350=b0e3g2i5 1354=b3d1e5f0g4h5i0 1356=a1b0e5g5
1360=a0c2d1e5f3g3h0i1 1361=a1b2c5d2e3f0g5h4i4 1362=e1f0g2h2i3 1363=c3d0h5i4 1364=b4c5e2g2h3i1
1366=b5c2h2i1 1367=a3b1c1d3e1f2g0h5i0 1378=d0e0f1i2 1379=d4f4h1i2 1380=a3d2f3g1h0i4 1384=a1c3d5g2
1385=a5b0c3d0f0g4h2i5 1387=e3f0h2i0 1389=b3c4d5e5h2 1390=b2f5g5h3i4 1391=a4b5d2f4g2h0i5 1395=a5b5e3i3
1396=a5b1c2d1f3g2i0 1398=a4b4e2i2 1400=a3d3f5h0 1405=a5b5e4f0g0i4 1406=b0c5d1e0f2g3h1 1411=c5d4h2i1
1412=a0d0f3h4 1415=b1d4e3f3h0i2 1417=e3f4g4i3 1418=b3f4g0h5i3 1419=b1c3d2e4h5 1426=d5e3f3i1
1428=a3b2c4d0e0h2 1433=b0g1h5 1434=c4e0g1h0 1435=c1f5h3i3 1436=b3d1e3f4g5 1437=b4c2f3h3 1438=d3
1440=a3d3f2h0 1442=d2e0f5g2h3i4 1446=a2b5c0f1i4 1447=b3g5h2 1448=a2e4h1i3 1449=a5b4c5d2e0h1i1
1450=a1b3c1e2f5g2 1452=a3c0g0h5i2 1456=a3b3c5d5e2h5i2 1457=b4e1g3h5i2 1458=d3f1h4i0 1462=a1b5c3f5
1463=c1d0f2g3h0 1464=c1d2g2h0i3 1465=c0d0e1f3g3h0i1 1467=a0b4d3e5f3h1 1472=a5b4c3f4 1474=a1c0d2f5g2i1
1475=f1g0h4i0 1476=a0b4d5f2 1477=c4d4e0h4i0 1479=a2c1d2e3f3g0h4i1 1480=e0f1g1i0 1483=d0
1484=a1b3c0e2f1g4h5 1500=d2f5g1h0i4 1502=a2d0e4i0 1504=a4c0e1i2 1507=b4d0e2f0g5h3i4 1509=a0c3d5e4f2g3h4i2
1510=b3g4h1 1511=b4d2f2i4 1513=b2d3e4f1g2i0 1515=b1c1d1f1h1 1516=b1d1g2i3 1518=a1b1c0d0e2h0i2
1519=a1b4c2d3f1g3h5i4 1520=a5h5i3 1521=a5b2c2d4e0 1523=a0c3d0f5g4 1524=a4b3c0d0e2h4i3 1525=a3d3f5h1
1527=b3e0f0i5 1528=d3f3h2i0 1529=a4c0d0g5i2 1530=a1b1e4f2g2i4 1533=a4e1f3i0 1534=d3e5f5h0 1536=b3c1d3e5h5
1537=a4b3c1d2e2f4g0h3i1 1538=a1b2c1d3h0i0 1542=c4f2h3i0 1543=a2c5g1h2i4 1544=a1b4c0e5f4g3i1
1545=a0b3d2e0f3g4i4 1546=b4c3e5f0g2 1547=a1c3d3e2 1549=a5c4g0h5 1550=a1e3h0i2 1552=a0b1f4g3h5i2
1553=a1b5d0e0h5 1554=b2c5e1h0i0 1557=a2b2c5f4h5i0 1558=b0g4h3 1561=a1c0d2e4f5i2 1562=a2d3e2i1
1563=a5c0e2f1g0 1568=a4d0f2h0i5 1569=a4b0c1d5g0 1570=a2c1g3 1571=b5c0d5e2g0h1 1573=a2b1e0f2g3h1i4
1575=d3e1f2g2i3 1576=a3c5d1f0g5h2i2 1579=d1e1f0h2 1580=c1d1e2f1i5 1582=a2c0d4e3f1g2i1 1588=b3g2h0
1590=c0d3f2h5 1594=a0b1e4f1g3h4i0 1596=b5d1e1f0i3 1599=a1b0d1e0f2h4i5 1600=b0c5d5g3
1602=a5b1c3d0e1f2g5h0i2 1603=b1c4d5e3f2h0i1 1605=a0c3d4f1g3h5 1606=a4b3d2e0f2i3 1608=c5d1e0f4h3
1611=a2d2f1h0 1612=c0d1h5i3 1613=c2e3f5h2 1614=d3f0h2i1 1615=a1d5e4f5i2 1622=a0c2d3e3f0h4i2 1623=c0d1f0i2
1624=b0d2e5f1h2 1626=b0e2f0g1h2 1627=d3f3g2h0i1 1628=b0c2f3g4 1630=a2d5f3i1 1631=b4c3f5h5 1632=c4d5f5g3h1
1633=e1f5g5i1 1636=b5c0d1e1f2h2i4 1637=a1c4f4g3h1i2 1639=a2d3f4g3 1640=a3c1f2g1h0i0 1641=a0c3e1i4
1647=a0d2f0g3h5 1650=a1b1f0g0 1652=b2d0f5i2 1653=b4c1d5e3g2h1i2 1655=c4d0e3g4h2 1657=b5e5f2i1
1658=a0b1d1f4g5h3 1659=a0b5c0e1g1i3 1664=c0d0e1h5i3 1666=d1f2h5i4 1667=c1d2e0f0g3h5i1
1668=a4c2d5e0f3g2h1i1 1672=b5c3d4g2i3 1674=a2e4f3i0 1676=a0b5c1d3h5i1 1678=b2e3g5h2i1 1681=a1b0e4g4
1682=a2c0g3h2 1684=a3b5c4e4f2g3i1 1686=c4f0h1i5 1688=a1b5c1d0e3f0g2h2i3 1689=a0b3c4i0 1692=c2d4g4i3
1693=a5f1g3h2 1695=b2c3f5g0 1697=f2g4h5i4 1698=b2c4f3g5 1700=b5e5g4h2i4 1701=a4c1d2f5h5 1702=c1d3e3f1h4i0
1705=b1c4e5f0g5h2 1706=a4c2d0g1 1707=c3e4g2h4 1708=a1b0d1e0f4g3h2i3 1713=a4b3c2f0g4i5 1715=b1d2g2h0
1720=a0b4c2e5 1722=b0e2g2i5 1725=b4c2d4f4g0 1729=b2e1f1g0h4 1730=d3f0g1h4i5 1731=a1b2c3d0e4f1h5i2
1733=a3b0d1e2f5h3i1 1734=d3f4g1h0i2 1737=a0e5g5i1 1739=b1g0h4 1741=c2d4h5i5 1743=b1c2e3i4 1744=a1b4c4h1i4
1745=a1b4i1 1746=b5c0f1g4 1750=a2c5e4f3i0 1751=b0e1f3g1h3 1753=a0b0c4d2e5g4i3 1756=a1e4g2h4i0
1757=c2d1f1h4i0 1758=a3b3f4g4 1763=a5b1d5e1f2h0i4 1764=b3d5g0i1 1765=a0b1c0f4h5i5 1767=a5b0c3e4g4h1i5
1770=a4b2g3i0 1772=b3d4e3i1 1773=b3d3e0g5h2i2 1774=b3c5e2g2h0i4 1775=e2f1g3i4 1778=a3c0d2g1
1780=a1b4c1d4f4 1781=a3c4d4e2i5 1784=a0b4d0e4f3g2h1 1785=a1b4c1e4f1 1786=c1e1g4 1787=c2d5e1f5h1i4
1789=a2b0c5g5h1 1791=d5e4f1g2h3 1792=b0c5g4i4 1797=a2d2f5h3 1798=c0d2f3g0i3 1799=b5c0f3h3 1800=a0c2g3i5
1801=b2e2f0i1 1805=b0d5e3f3i2 1807=c0d3e0f5i2 1809=a1b4c5d1e0f0h3i5 1810=a3c4e5f0g5h0 1811=f4g1i3
1812=a1b3c2d0e1f2g3h3i5 1813=a1b3c2d5e5g0i3 1814=a5b0d1e4 1817=a4b0c2d1e2f5i1 1821=a5d4e5i1 1823=b4c0e5i2
1824=b1c4e2f5 1825=a4c1d1e5f0g0h1i5 1826=a4b1g3h2 1829=a0b3d1f0 1830=a0b3c3d0e3f5g1i1 1831=a5b0e1f1h3
1832=d5e3f3i0 1835=b1c1h4i5 1836=a2b1c4e2h1i5 1839=b4c1e2i3 1840=a0c1d4e2i3 1841=c4e5g1h0i2
1843=a2b1c1d0e3g4h2 1844=a5b3d2e1f5i3 1845=a2e3h4i0 1846=a5b4c2e1f2g0h5i4 1847=b2d0g3i4 1849=c3d5e1f0g3
1850=b3d2g4i1 1851=d0f4h3i1 1853=a3d2e2f3g5i0 1854=b1c4d1e5f3g4h2i2 1855=b0c1d0e5f4h2i2
1858=a4b4c0e2f3g0h2i3 1859=b4c2e1f3g5h5i1 1863=a5b1d0e2f2i4 1866=a4b0e2f2g1h3i5 1867=d4e5f5i0
1871=b5c1e0f4 1873=d3e2f3h2i4 1874=c3d4g2i2 1875=a5b2c0d0e4f0g3i2 1877=d1e5f5h2 1879=c2e5g1h5
1880=f0g1h3i1 1881=b3d5e1g4h2i0 1882=a3c5d2f1g2 1884=a0c3d5e2f5 1885=a5b5e3i3 1886=a3b0g4i2 1888=b4g1h3
1889=d1e5f2g3h3i4 1890=a5b4d2f1h1 1891=a1d4e1i0 1892=a0d5f4g5 1895=a1b4d5f0 1896=c4e1f0g2 1898=a3c0g5
1900=a5b2c0d3e0f4g5h4 1902=a2b5g1h3 1903=a0b2e1f4 1905=c0d4f5h3 1907=a0b1c3d2e1f4g0h2 1908=a2b3e5g5h0i2
1909=e5f1g1i5 1912=c2d1e0f5g0i4 1913=a4b2d2e0f2g5h0i4 1914=b1c5f2h2 1915=a3c2d3e0g5i2 1917=a3c5e5f1g4i4
1918=c2e4f3g1 1919=a4b2c3e1g1h0 1928=a0b4d1e3g5h0i1 1931=a2b1c2d0e5f0i5 1934=a3b0c2g1i0 1935=a4b5d3e1f2h0
1936=b1c0f3h3 1937=c1e2g3h2 1938=b2d2e4g5h1 1939=c0e0f1h1i0 1941=b1c2d3e3g3 1944=a5d1f3g1 1946=c2d3f0g2i0
1947=a0b5e5f2h3 1950=a0b1h5i2 1951=c0d2f1g0i1 1952=b2d4e4f1h3i2 1954=a1c3d4f0g3h2i2 1955=b1c4f1g4
1956=b2c2h3i0 1957=a4b2c0d0e1f1i5 1959=a5b5c5d5e4f5g5h4i5 1960=a1b1c4e4 1961=b5c3d4e0h2 1962=a5e5f1h2i4
1965=a3b0f3g2h0 1966=b4c5d2e1f3h1 1968=a2d4f0h1i1 1969=c2d3e1f3g5i0 1974=e0f3g1h3i4 1978=e4f3g5i2
1980=b1c5e3g2 1983=a0f0g5 1986=b3c2f5h5 1987=c1e1g1h4 1988=a2d2f4h0 1990=f4g2h3i2 1991=b1c1f4g1i1
1993=b4d1e1f4g4 1997=g5i4 1998=a5g4h5i5 1999=c1d3f3h5i4 2000=a1d3f2h4 2003=d5h4i5 2004=a5i4 2005=c2d5f0i2
2007=a4b3d1f5 2008=f5g4h2i4 2009=c4d4 2010=a0b2d0e2f1g3h5 2011=a4b0e3f4g5 2015=g4i5 2017=a1c5e2g4i5
2019=c5d5f5h4 2020=d0g3h5i1 2021=a0c1d4i5 2026=a4b0e2f5h1 2029=c1d4e2f0g1i5 2031=b3c3d2e3f5g4h0
2033=a1d1f0h4 2034=c2d1e1f2g5 2036=b2c5e3f0g3i1 2037=a2c1d3e5f0h4 2038=c3d2g2i4 2040=a1d1f3h4 2042=f5g1i0
2043=a0b5f4g1 2050=a2b5c3g4h0 2051=a2c0d3e3 2056=a1c0d0e3f5g5h0i3 2058=a3b3f5g5 2060=a1d5f3g5
2063=a3b5c0f5g2h1i3 2064=b4c5d5 2065=g5h5 2066=a5b4h4 2067=a2c2d0e3f5g3i1 2068=a2d2f1h3 2069=a4c0g2i4
2070=b4c1h1i2 2071=b4e5g4h5 2072=a3c5d1e1i4 2073=a2e0f3g3h2i1 2075=a3e1f0i5 2076=d4i5 2079=h5
2080=a4d4f3g5i5 2085=d4g4h5i2 2086=c0d5e3f4h1i1 2088=h0 2090=a4b5d3f0h4 2091=a1c0e4f4g2
2093=a2b4c0d0e1g4i3 2094=c3d5f3i4 2095=a0b2d0g3h4 2096=a1c2e4f0g2i5 2097=b2c0d0e3f4 2098=a1d3e1i4
2100=a1d5e5f3i0 2104=f4g3i2 2105=a2b5e3g3h1 2106=b0d1e3i5 2110=d0e5f5i4 2111=a1b0c5d0e4f2g5h3i3
2115=a1c0f3g2h5i2 2116=a0c4f5g0i5 2118=a0c4d1e2f1h2i0 2119=d2f2g1h4i0 2123=d3f2h5i0 2125=a3b0c4d3e5f5g1h2
2126=a5c4e4f0g5 2129=c2d5e5f3h0 2130=c5d0e2h1i2 2132=b3d5e3i2 2134=a2b2d1e0g4i5 2137=h0 2138=c1d2g2i4
2139=f0g2i1 2143=a5b5c3e1f2g3h1i2 2144=c2d0g1i0 2145=a2b0d2e1f1g3 2146=c0e5g0 2148=a3b3e1f2g2i1
2149=b5c1e3f1h5 2156=a5d3e1g5h2i3 2157=a1c0d3e3 2161=b5c5d5f2g2h2i2 2162=a1b4c4d1e4f3g5i5 2163=a0b0e1i1
2164=a4b0c3e5f4g1h2i0 2165=a0b1d1e5f1g4h5 2167=b2c5f4h3 2168=a5d5f0h2 2172=b2d4e5f5i3 2175=a4b0e1f5
2176=a0b4d5f0 2177=a2b0f3g1i1 2178=a3d3f4h1 2179=f0g3i1 2180=a2b4e0g3 2182=a4b3f1h4i2 2183=a3d4e5i0
2186=a1b0d1e3f3g4h2i5 2187=a5e4f1i0 2188=b5c2d4e3f1h0 2189=a3e0g0h1 2193=a3b1c3d4e5f4g0i5
2195=b5c1d2e4f2g0 2196=b3c1d3e2f4g1i0 2197=a3c4d5e2f5g0h2 2198=a3b5d3f2 2200=c4d2f2g3h0 2206=a1b3e4f0h2
2208=a4c4e0g3h3i0 2209=d3e1f1h0 2210=b1c5f3g4 2214=a1d1g4h3i4 2216=b5d3e3i0 2217=b1f0g5h2i1 2219=a3b3e4i0
2220=b5d1g0i2 2221=b1c1d5e2f4g4h3i5 2223=c4d0f4i1 2224=a3c5d4i0 2225=b2g3h1 2227=a5b0g2h3 2228=a2c1g1h4i3
2230=b5c0f3g3i2 2231=a0e5g1i1 2232=a0b4c4d0e4f5g3i3 2233=b5d4f2h4i1 2235=c4d1e1f4g2 2238=a3d1e3i4
2244=b4d4g3h1 2246=d2e4f4h5 2249=c3e1g2h1 2251=d0e4f4g5i3 2252=a2e4g4h1 2253=d3 2256=a1d0g5h4i3
2257=b0c3e4i2 2258=a1b1f5g5 2259=a0d0f1h2 2260=a0b3c0f1i5 2261=b2c3d1e0f0g4h5 2262=a3b4c0d0e2f2g4h1i5
2263=a0c4e4f2g1 2267=b1c2e0f1g4i5 2272=a2b1d3h0i2 2273=a3b1c4d5e1f2g3h5 2276=d5e3f3i4 2278=a2e4f1i3
2280=a0d3f3g1 2281=b3c0d1f4h4i2 2282=a4b5c4e3f2g1h1i3 2284=d0f0g5h0i0 2285=a1b5c1d2e4f3g4h0i0
2289=a5d3e0f1g1h5i3 2291=b1c0d4e5h1i2 2292=b1d2g5i0 2294=a5c3g2 2296=a2b5c0d1e2g5h5 2297=a3b3e4i4
2301=a2b5c0d1e1h5i0 2302=b1c2d5e0 2303=a3e2f2i5 2305=d2f4h0i1 2307=a3e5f3g2i0 2313=a2b2c1d0f5g1h3i5
2315=a4b1d5e5f0g5h0i4 2316=b0e3f2h5 2317=a5b5e4f1g1i4 2318=a1c4d5e0f1g5i2 2320=a3c1d0e0
2328=a2b3c5d1e1f2g4h3i5 2329=a2d2f4h1 2334=c2g1h5i3 2335=a1b1e0i0 2336=d4g4h3i0 2338=a4b5d2e4f0g5h5i3
2344=b3d1g1h2 2347=a2b4e5f1g0i5 2348=b3d1e0f0g5h2i4 2349=a0b0e1i1 2352=b5c4d1e3f3i4 2353=b5d1e5f1h1i1
2357=d2e2f1h4 2358=a2b1c5f1 2359=a2c1d3f4g2h3i4 2360=a1b1c3d3e4f0h3i4 2361=a5b2g0h1i0 2365=f2g3i1
2366=b5e4g1i5 2367=a1e2f5i3 2368=e2f0g0i2 2370=a5d5f2h3 2372=b0e3g3i5 2376=a3b1d5f5i1 2377=b0d4e4i5
2379=a0d0e2f2h5i1 2383=b4c1f5g0 2385=a2e3g5h1 2386=a0c1d3e5f4g4i3 2387=b0c3d0e5g2h5 2390=b0c1d0e4h4
2391=a4c5d1g2 2393=a1b0c4d0e2f0g3h2i1 2395=a4b4e0i0 2397=d5 2399=a0c3d4e5 2400=a2c3g0
2402=a0b1c3d4e4f2g4h2i0 2403=a1b2d1g5h4 2404=c0d3e3g1i4 2406=a4e1g2i2 2407=g4i5 2408=b5e4f4h5i4
2410=b2c5f4g3h0 2412=a4c1d5e3f0g1h2 2413=a4d4g5h4 2414=a5b2c5d4e1f3g1h0i0 2416=a4b2c1d0f2g5 2417=c4d1f4i0
2418=d2 2419=a5b2c1e0f5g4h2 2421=b5c2d4e0i1 2422=d5i4 2423=b5f5g4 2424=d4e4g5i5 2426=a3c3f4h2i1
2427=b4c4h5i0 2428=d5e5f4h4 2429=h5 2430=b4c2d3e3f0h0i5 2431=b3c2d3e4f3g0h4i5 2432=b4d2f3g0 2433=b3c5e2f2
2435=h0 2437=a3b2c3e5f0g5h4 2438=b4e5f1h3 2439=a5c0d1f5g1 2440=a2b2e0i0 2442=a1b5f2g4i0 2443=b1d4e2g3h5i4
2444=b2c4d1g0 2447=a1b4d3e3f1g2h4i5 2449=b0c4f2h2 2452=a3b1d5e5f2h2i3 2455=a5d0e2f4 2456=a2b1e5f1g3h5i2
2457=a1d1f5h4 2462=a0d4f4g5 2469=a3c4d0e2i0 2470=a4c2d4e1f1h3i2 2472=b0c0h5i4 2473=a1b1e2i2 2474=a4b0g2h5
2477=a4d5 2478=a4i5 2479=d4e5f5g4i4 2480=h5 2481=a4d5f4h4i4 2483=a3b3d5e3f3h3i5 2488=a4g5h4i4
2489=a4e3g2h1 2490=b5c5d1f5g5h1i1 2491=a5c4e4g5
@ S2491 S2492 9 1959 1bbae7a4183916e82d21610b6228fc6efa6f5939bab8a70835bec3a7619e4013
@ CA_2490_4_9_6.txt S2491 9 125 48b92ed0e352e4aba88376c1f0ec11099a35fe2845e8a9939d02de612e3e5c77
1=a4d4f0h5 18=a0b1d3e2g2h5 19=a5b5f3g3 20=d2f3h5i0 21=f5g3h1i3 24=b3c1d2g2 32=a2e4f4i0 36=c1d1e5f3i5
39=f4g2h1i2 49=d4 53=d0 61=e4f1g5i3 62=a5c3d0e1i2 67=a3b1d5f2i1 68=b3d3e4f3g1h4i0 70=a1d3f0g2 77=a1b1e2i2
78=a5d3e0f4i2 91=a1e4g2h5 95=b1c3d1f4h0i0 100=a5d5f0h4 102=a4b2e2f0g3h1i3 108=a0d5e5f1i2 111=a0b5c2d4f2
120=d4 126=c0d2f0i4 127=a4b4c5d5e3f0g0 131=a5b5f3g3 140=a1b0c2i1 142=d5 146=d0 148=d5e5f1h1 149=a5d4f1g0
153=b3c0f2g1 154=a0d5e0i3 155=c4f0g0h4i1 156=b5d2f0h1i1 157=b3c2f0g5 167=a1b4d3e0f5g0h2i2 170=a4d4f2h3
173=a1b1c3f2 175=d4 190=c3e4g0h4 192=b4c3d0e0h5 194=b3c0f1g2 196=a5b5f2g2 200=a1b3e4f5 204=a2b3d1f2
208=b0c3d4e1h2 209=b3c5e2g5i1 212=a2b2e3f1g1i3 213=e1f2g3i5 214=a1b0d1f4h3i2 217=f3g1h0i1 235=a0b3g5h4
236=b0d0e2g4h1 238=a5c1d0g2 239=d1f2g4h5i0 240=b4c0d0e5f5g4h3i2 243=d5 246=b5d4e0g3i5 249=a5f2g3h4i0
256=d1e2f0g1i4 267=c4e1g5h1 268=a0e1f3i4 274=b1c3f0h0 276=a0b1e3f5h2i2 280=d0 281=a5b4c2d3e3f0g3h0
283=a5d4e4f0i5 292=a3b4d5f1g5h1 293=a3d3e1f1i2 294=b2c3d2e4f2g5h4i0 296=a5d1e5i3 301=b0c1d3e4h5
302=a0b1d4e5f3i1 305=b2c0f3h3 307=a4c0e4g1i5 310=d5 311=b2g4h1 313=a2d3e2i1 315=f3g2h4i2 316=b1d4e4g0i1
317=d4 318=a3b3d5e1f0h5i1 321=f1g5h2i5 322=d4f1g0h3i2 324=a5b2d1e3f1i2 326=d0 331=a3d1e3i2 335=a0c5d5e3g2
349=a2c5d5f3g3i1 350=a3c4d5g1h1 352=f3g0i5 356=b1c3h3i4 357=b4e0g1i4 360=a2b5d0e3f1g4i5 361=c1d2f1i0
362=d0 364=e4f5g5i4 365=d5 369=a4b2e0f4i2 380=d2 382=a1d1f5h4 391=a3c0e0f4g1 397=a0c2d0f3g4h1
403=a4b4e1i1 410=b5d0g0h2 411=b1d1g2h5 412=c4d3g3h1i5 414=a1c5e2i3 416=b1d5e1f0g3 422=a3b1c3d5f4g0h2i2
426=b3c4d2e2g2h1i0 438=b0f3i0 450=a1b3d2f1 453=b4e2f3h2 460=b3c0f1h1 461=b2c4f3h3 472=b3c5f4g2
473=a1d3e2f4i0 485=a2b5e3f2g1 493=b1c2e3i0 503=a3c3e0f2i5 511=a0e1g1h2i0 513=b5e3f4h1
514=a4b4c3d3e2f0h3i2 522=d5e2f4h2i4 533=a5c2d4e4i3 537=b4d0e0f5h1i4 539=b4d4f4h3i1 540=a5b5f0g0
546=a1d3e1i4 547=a4e1g1h2 550=a0b5e3f2h4 551=f5g2h3i2 556=a2b4g0h1 557=a5d2e3f2i5 562=b4d4f4h3i5
563=b3c1d2e2h4 565=d3f5h0i1 566=a0c3d4e5f2g2h0i4 571=f3g0h1i0 572=d3 583=c4d1h2i2 584=d2f0g3h5i1
585=d0f3g0i2 591=a2c3d0g4 593=d1e5f0g1h4 597=a2d3f0g1i4 600=a1c4d1f2h5i4 606=a0e1f5h0i2 608=b4c0d5e1f0i4
609=b2c4d5e5h0 614=b4g5h2 616=b2c0f3g4 619=c2e1g3h1 621=a3d5e3i4 625=d5 627=a3b3f0g0 629=c3d4e1f5g3i5
630=a5c0e4i2 631=a2b5d0f4 635=a2d2f1g4h5i4 636=b4c0e2h3 637=a0e1f2i3 639=a5b2c3f4h4i5 646=a2b0c2d5e4f3h1
648=a3d5e3i2 651=d2g1h5i5 661=d3 663=b4c3d0e1f1h5i3 664=a3d3f4h1 667=b1d4e5f0h4 670=a2d2f1g5h4i5
674=a2b4g1h0 675=b1c4d5e3g0h2i4 678=a1b4d5e3h2i4 682=b5d0e2f3g5 683=b2c4g5h1i1 691=a5b0c0d3e2h5i3
704=b0c5f2h2 715=a0b0e4i4 717=a2b5d0f4i2 722=a5b2d1f4h3 724=a0d0g5h2i5 729=d3e2f3h2 732=a3d4f1g4 742=d5
745=b4g5h2 746=a5b5c1e2f0h1 747=a0c5d0f3g2 751=a1b4e4f3g5 753=b5c0d0e4g1h0 754=b4e3f3g2h1 755=c4e3f1h3
759=b3c5d5g1 760=a0d0f5h1 763=a0d1e1f3i0 765=c1d5h0i0 778=c5f2h0i0 779=b1c3d3g2 787=a5d5f0h3
788=a4b5c3d3e0f0i1 795=b4e2f2g5h0 797=a0b5f5g1i0 799=b2c1f3g0h4i4 808=a0b1e3f0g5h1i4 819=b3c0d4g5
830=a4c5d1g3i0 831=c4d5g5h1i2 832=a3e2g2h1 842=e5f4g4i5 846=c2d1h4i4 850=a5b0d1e1f4g1 852=b3e5f5g1h4
853=c5d2e3f4g3h0i0 854=a5b1c5d4f0 856=a5d5f1h3 858=b5c0d0e2g3h1i5 861=c3d5f0i1 867=b5c2e4g1 869=c4e5f4g0
871=d4f2g3h1i0 873=a1d1f3h4 875=b4c5d1e1f5i4 886=a4d4f5h2 893=e0f1g1i0 897=b5d0g0h3 898=a0b5f2g1i3
906=a0b4e3f4i0 908=e3f4g4i3 924=a4e3g2h5i1 927=a1b5d5f2g3i4 928=d1g4h2i2 929=b3c4e5g2 942=a0b1d0f4 952=d0
955=d2e4f4h3 963=d4f2g4i1 972=b4c0d3f5g2 976=c5d4h2i2 990=d3f5g3i1 1002=a0b0e4i4 1003=a0b4c2d4e1f3g2h5
1005=a0b4c0d1e2g3i2 1007=d1e4f0g3h4 1008=a5b0g4i3 1013=a4b2e0g0 1017=b5c1d3f0i4 1024=a0d4f5h4i2
1038=e1f2g2i1 1040=a4c1d0f1g2i3 1042=b5c1f3g1 1045=b0c3f1h1 1054=a2b3c1d5e5f0g5h0i2 1055=a4c2d3g5
1063=e0f3g4i5 1072=a2c1g5i2 1075=a5b5e4f2g2i4 1076=c4f1h5i2 1078=a3e4h2i2 1082=d0 1084=d5 1086=e5f1g1i5
1091=b4c0e1i3 1101=a4b3d1f4 1103=a1b2e3f0h5i5 1108=c4d2g1i1 1112=b1e1f5g3h0i3 1121=a5b3d2h4i4
1123=b5d4e4i3 1125=a4e1g2h1i4 1137=a0b2c5g2 1144=b1c3e5f2i1 1148=a3b3e4i4 1152=a5c2e0f2g3i1 1154=a3b3e2i2
1158=a0b5c5d0e5f1g2h4i2 1159=a0e2g3h1 1160=d1g1h3i2 1162=a3b0d4e2 1163=b4c0f2g5 1165=a4b3c3e3f0g5h2i5
1166=e1f5g5i1 1168=b5c1e2f2g3h0i1 1170=a2f2g1h4i5 1175=a3d3f1h0 1177=a4e3g3h5 1178=a4d4f2h5 1182=a0b0f4g4
1184=b2c3d4g4 1186=e5f1g4h3 1201=b2f3g3h4i5 1203=b1c2d2g5 1204=b2c0d0g4 1206=a3d0g5h5i4 1207=b2e1f1g3h5
1209=c5d2g1i1 1215=a1e3g2h0i4 1217=a4b3c0f3 1221=a3b2c3g0i1 1223=a5b1c0d2e2f0g4h5i1 1230=a2e0f1i4
1233=a2c4e0g1h4i0 1234=b0c1f4h4 1235=c1d3e3f2h2i5 1236=a0d0f4h1 1238=c2d0h1i5 1244=d3f5h2i4 1245=a2d2f3h4
1252=d0e0f2h2 1253=a1d1f4h3 1256=a5b0d1f5 1262=a2b4d0e3f5h1 1265=a1b2d2e4h4i1 1268=c0d2f4h3 1275=a3c5d1g2
1277=b3c1d4f5h0i0 1278=a5d1f1g3i4 1280=d5f3h0i1 1283=a1d1f4h0 1287=a2b5c5f3g4h1 1292=c4d1h0i0 1295=d3
1298=a4e1f2i5 1299=b4c5d3e3h1i0 1312=b1c5d3e3f2h1 1313=a4c2e0f3g2 1316=a5b0d5e4f4g3i1 1321=a5b5d0e1f4h0i1
1327=a2b5f1g4i3 1332=a1b5c0e4f3g4h3i1 1339=e0f4g3i2 1342=c2d5f2i4 1363=a0b3c0e4f5g4h1 1365=a4b4e5i5
1366=b4d4e5f4g2i3 1393=a2d2e0f0g4h1 1394=e0f4g4i0 1395=a4c5d2f5g1h1 1396=b0d2e2f4i1 1397=c1d0e5f3i3
1406=b5e0f2h4i3 1409=b5c4d2e0 1410=a3c2d5e3g0h0 1411=b1c4d5e5h3i0 1418=a1b2e0f2h0i1
1425=a1b5c5d3e4f0g0h1i3 1433=e1f3g4i0 1435=b2c5e4g3 1436=c3d4f4g2h1 1438=a0c2d1e0f2i3 1442=b1d1g0i5
1445=c2d4f4h0i3 1448=b3c2d4f5g4i3 1449=a0c5e4i3 1455=a4b4f1g1 1457=a4d0e3f0i5 1461=b2d4g4h5 1463=c3d5h1i1
1468=a3b3e1i1 1473=a5c1d3f4g1h0i0 1499=d5 1506=a2d2e1f1i0 1510=d3 1516=b1c0d1g4h3i2 1521=a2d2f0h4
1522=a5c5e4f3i2 1523=b2c4d5e1h3 1526=c4d0f5g0h5i2 1527=c2e1g5h1 1529=a4b4e5i5 1532=d3 1533=b1e1g4h2i4
1538=a5b0f1g2i4 1546=d2 1551=a3c0g1 1554=a1e5h2i3 1561=a1b3e4f3g2 1562=a0b2e5g5 1567=a3b3f4g4
1570=a2e4f5g3h4i2 1572=a1b5c2d5f5h0i1 1579=b3c3d4e3f2g1h0i1 1589=b3c4d4e1f4g5h2i3 1593=a2c5d4f5h2i1
1598=a2d2f4h3 1605=d1 1614=d4 1620=a2c1d4g0 1626=d0f5g4h2i3 1627=a5b3f4g0i2 1628=a2b1c0e3 1635=a2d3e4f0i5
1636=d5 1640=a3b2e5f0h4 1651=a0e1f1i5 1654=b5c1f4g3 1658=f2g3i1 1661=d4 1663=d1 1665=a5d2e1f4i0
1666=a3c0e2g5h3i4 1667=a1b4c1d0e2h5i5 1669=a5d4e2g5 1670=d0 1672=c4e0g1h0 1673=d1 1679=a3b4g1i0
1680=a3b2f4g0i1 1688=b1c5f4h4 1690=b1d0e2h1i5 1692=a2c1d5e5i0 1693=b4c2d0f5g0h5i1 1694=b1c5d2e2h3
1697=c1d5h3i4 1699=b3c4e0g5 1701=d2 1707=a5d5f1h4 1708=d4 1714=a3b4c1i3 1715=d0 1719=a2c5d3e1
1724=d1f3h5i2 1733=c4d0e2h3i5 1736=b3c2f4g2 1738=b4c2d2e5g3h0i4 1740=f4g5i0 1748=a4d5g0i3 1750=d4e2f2i5
1759=b3d1e1f5i4 1761=b1d1g3i0 1764=a5b4c2e1f2g0i4 1765=a2c3e1i5 1766=d0g3h2i2 1771=a0d0f5h4
1772=c2d0f1g4h3 1777=a0b2d3e1f5h4 1780=a4b0d2e1f3h5 1789=a3e2g4i4 1792=b0c4f5g2 1793=b0c3d3g1
1796=a5d5f1g0h2i0 1798=d5e2f5h2 1799=a3b2c3d5f1g4h0i0 1800=b4d4e3g2h1 1802=b0c2g0i5 1809=b0d0g1h5
1811=b4c1d2e5 1812=d4 1814=b5g3h4 1822=b2c1e4i3 1828=a4c0d2e2 1829=f2g5h1i5 1830=a3b5c3d1e2f4h0i0
1831=a1b5c3d3e4i5 1835=a0d3e0i2 1839=a1b4d2e5f0h3 1841=c2d3f0h5i3 1845=a1c0d4e3i5 1850=b3e2f2g4h5
1853=a3c0d4i1 1856=a4b3f5g5i0 1857=a3b5c4f5 1860=c1e4g0h4 1861=e0f3g3i0 1864=a1d2e0f2i5 1865=d3e3f4h0
1868=d3f0g3i1 1872=c2e0g1h0 1874=a1b4c5d2e2f3g2h3i1 1878=a1b0c5d5e3f5g2h1 1881=a4b2d0e0g0i4
1883=b4c5d4f4g3 1884=a2b2f0g0 1885=a0b5g1i3 1886=e2f4g4i2 1898=a1b5e5g3i3 1904=a3b5d1f0i5 1907=b5c3d4e4g4
1908=a0d3e2g4h5 1911=a0b0d3e4f1g2i1 1916=a1b2d4e3i2 1921=a4d4f3h1 1928=a1b3g5h2 1935=a3d5e5f2g5h2i3
1942=d4 1943=d4f5g4i2 1947=d0 1962=b4c2d4f1g2h0i0 1963=a5c0d4f2h5i4 1966=a3b1c3f2h0i0 1967=b5e4f0g3i5
1970=b5d2e4h3i2 1976=b0d4g4h3 1978=d3f5g4h0i1 1984=b1e3f1g5h3 1986=c0d5e3f1g0h4i4 1988=c2e0f0g3h4
1990=b0d3g5i4 2000=b3c1f2g1 2004=b2c0g3i3 2006=a0d0f3h5 2007=b5c1d3e2f1g0 2008=a4d4f3g1i1 2024=a1e3g3h5
2028=a0d2e4f1i5 2032=d4 2033=a0b2d0f3 2034=b4c0f2h2 2035=a1b5e2g2 2037=d1e0f5g1i2 2038=c0e2f2g4h3
2044=b4d1f1g5h5i0 2048=b4c5d1e1g1 2049=a1c2d2g0i3 2058=a2b4c0i2 2065=a4c1d1e2f3i2 2067=d2e2f3h3
2068=e3f2g2i3 2070=a5b0e2f3h4 2073=b1c3d2e4h5 2075=a5c1g4i0 2078=a1d1f2h4 2079=d4e4f2h2
2080=a1c3d4e1f3g0h0i5 2081=b3c1f0g4 2083=d3f2g3i1 2085=a5b5e3f1g1i3 2087=b3c0d2e2f5g2h5 2088=a3e1f1i0
2089=a2b1d4f5g4i2 2091=b3c2e4i5 2095=b0d4f5g5h2i4 2096=a5d4e5i3 2098=b3d2f4i2 2099=a0e5f4g1h5i0
2101=a2b2e0i0 2102=b0c4f5g4 2104=c5e1g1h3i4 2105=a3b1c4e0h5 2108=a1b4d1e4h0i2 2117=d5
2121=a1b0d1e0f5g4h3i4 2123=b3c1d2f4h5 2134=d2g3h4i4 2137=b5c0f4g0 2138=a2d2f4h5 2140=b2c0e4i3
2146=a5b5e3i3 2147=b1d3e1f2g0 2148=a0d0f2h4 2160=b1c0d0f2g2h0i4 2164=b0c2e3g1 2166=f4g0h3i0 2171=a4b4e0i0
2175=a1d1f4g3h2i3 2176=a0d0f3h4 2177=b0d5f1h2i2 2179=a1c4e1f4i5 2181=a0c2d2e4i1 2183=a2c0d5g1
2186=a5e0g2i1 2194=a3b4c0f2h5 2195=b0c1d0f0g5 2197=a1b3c2d1e5f5g4h0 2199=a3b0d1e5f4g2h3i0 2204=b5c0f3g0
2208=a1b3e0f4g0h4i1 2210=a5b1c0e4f5g3h1i0 2212=a5d5f3h2 2222=a2b4d5e3 2228=a2b2e4i4 2231=a3b3e2f0g0i2
2233=a5b4c1d4e2g0h2 2237=d0g5h2i1 2242=b3c0d3f3g4 2245=a0b0f1g1 2247=b0d2g3i4 2255=a0b1d4f2i0
2256=a0b0e1i1 2266=c1d4f1i5 2272=b1d4g0i2 2274=a2b0d4f4g1i0 2275=a3c4d5e1i2 2276=d1 2278=d0f4h2i5
2300=e5f0g3i2 2304=a4b5c4d0f1 2306=a4b2g5h3 2314=b4c1d1f3g4i2 2315=a4b4e3i3 2318=d4 2321=e2f1g5h0
2325=a5d5f4g1i1 2326=a1e2g0h4 2327=f0g1h5i1 2330=a3d0e3i2 2332=c4d5e2h0i4 2333=b5d1e4g0h2i3 2334=b3c1f5h5
2342=b2c4f5h5 2346=a2c5d0f5g1i3 2347=a5b5f3g3 2350=a0e1f4i5 2358=a2b2f1g1 2359=b1d1e4g2h0 2362=a2c3h2i1
2364=a4d4e3f3i0 2365=a2d3e0f3h0i2 2366=a2b2e5i5 2370=a4d1f3g0 2371=b1c0f4h4 2374=b2d1e0g4i2
2377=b5e4f4g2h3 2380=a3c0d1i4 2381=a3b5c5e5f4i0 2387=b3c1d2e0f4 2390=a0d3e0i5 2395=d1 2397=b1d2e2i3
2400=b2c1d3e3f4g3h4 2402=d2 2404=a3d3f4h0 2408=a0c2d0e2f1h5i3 2416=b4c5e0h1 2418=a0b1e4g3 2419=a2e3g3i0
2426=a5b2c2e2g3h0 2428=d0e0f5h4i2 2435=a1b5c5g4h2 2438=b1c4d0f2i4 2440=b4d2e1f0h4i5 2450=b4c5d0e0g0
2452=e0f5g5i0 2454=a1b5c2d4e4 2455=f0g5h3i5 2458=b2c0f3g0 2460=b2c5e4f3g4 2461=a1b1f4g4 2468=a0c4g5
2470=a3d3e0g4h1 2474=e5f2g4i1 2487=a2b3c3d2f4g0i0
```
