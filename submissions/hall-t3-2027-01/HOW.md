# Three smaller strength-three covering arrays

## Construction

Row deletion and repair by local search. We took a row out, counted which ordered triples were missing and changed cells to recover coverage. Candidate changes came from focused tabu search with value-specific reversal restrictions, and from cyclic simulated annealing. Parallel workers kept promising arrays and tried different continuations. The repair could change any cell. The 18-column branch also deleted the last column. The reference identifiers in `claims.csv` credit post-optimization, tabu search, annealing and the methods inherited from each start. No new general construction is claimed.

AI tools used: yes

Richard Hall contributed the three reductions with AI assistance. AI agents developed and ran the searches, prepared these records and checked the results. No independent human check is claimed.

## Built from

The two starting arrays come from [Christopher Smolen, *ca-tools*](https://doi.org/10.5281/zenodo.24168008), [commit dbba48bd6d383c7a4d3e6371d88f298f996c63c3](https://github.com/chrispbsmolen/ca-tools/tree/dbba48bd6d383c7a4d3e6371d88f298f996c63c3). The table lists both as S7 contributions under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The rows and cells changed here are documented below.

* **H** starts from `CA_505_3_16_6.txt` by Juan Antonio Hernández Juárez ([#360](https://github.com/chrispbsmolen/ca-tools/pull/360)). This used Chateauneuf–Kreher doubling and post-optimization, with the 298-row array in that submission and Oleksii Kukuiev’s 42-row pair array. Hernández Juárez built the 298 from the first eight columns of the 340-row array by Bai XunDi ([#214](https://github.com/chrispbsmolen/ca-tools/pull/214)). Bai reduced the 341 rows of Alexander LaVerdi ([#87](https://github.com/chrispbsmolen/ca-tools/pull/87)), who started from Christopher Smolen’s 361 rows. Smolen extended an eight-column construction based on fusion of a Bose orthogonal array.
* **J** starts from `CA_546_3_19_6.txt` by Rushikesh Jawale ([#516](https://github.com/chrispbsmolen/ca-tools/pull/516), merged via [#524](https://github.com/chrispbsmolen/ca-tools/pull/524)). It used Dohyeon Kim’s partial doubling recipe, Jayden Ling’s 336-row base and Oleksii Kukuiev’s 42-row pair array.

## Program

Use the Python 3 program and edit record in this file. They reconstruct the three exact arrays from the two table files alone. They read no candidate array. The edits were extracted from saved stages after the searches. They are a deterministic recipe, independent of timing and random numbers. They do not reproduce the order of the stochastic search moves.

From a checkout of the indicated commit with this submission folder added, run the commands below in a POSIX shell at the repository root. Use a checkout containing `CA_505_3_16_6.txt` and `CA_546_3_19_6.txt` in `table/arrays/`. Each stage is checked against the SHA-256 of its space-separated rows, one LF per row. The last loop separately compares the newly built files with the submission.

```sh
set -eu
sub=submissions/hall-t3-2027-01
tmp=$(mktemp -d)
awk '/^```python$/ {on=1;next} /^```$/ {on=0} on' "$sub/HOW.md" > "$tmp/build.py"
python3 -IB "$tmp/build.py" "$sub/HOW.md" "$tmp/arrays"
for file in "$tmp"/arrays/CA_*.txt
do
    cmp "$file" "$sub/${file##*/}"
done
```

### Search history

The CPU search used a C++20 portfolio of focused tabu, a version with adaptive weights and cyclic annealing. The GPU search used CUDA on an RTX 5090 with both tabu and annealing workers. Table entries below are checkpoints. Intermediates with gaps are included to explain the repair and are excluded from the three claims.

| Output | Sequence of stored states | Final repair |
|---|---|---|
| 503 rows, 16 columns | H → H504 → H503 | GPU to 504 then to one missing triple at 503. CPU finished. |
| 544 rows, 19 columns | J → J545g → J544g | GPU to 545 then to two missing triples at 544. CPU finished. |
| 543 rows, 18 columns | J → J545c → J18 → J544c | A separate CPU run gave another 545-row array. Retain the first 18 columns and reduce to 544 rows on CPU. GPU finished. |

The archived GPU launcher settings were as follows. The two starts with seed 20270102 used the program default. Each row budget is in seconds per target size. The run notes specify 12 CPU threads and the saved code has a default seed of 20270102. The exact CPU overrides and timing are unrecorded. Those runs exchanged incumbents and cannot be replayed reliably from a seed.

| Start | First target | Blocks | Steps per launch | Budget | Seed |
|---|---:|---:|---:|---:|---:|
| H | 504 | 192 | 4000 | 75 | 20270102 |
| J | 545 | 128 | 3000 | 75 | 20270102 |
| J544c | 543 | 160 | 3500 | 70 | 88803 |

### How to read the record

Each header begins with `@` and gives the stage name, input, width, row to delete (0 for none) and output hash. Start with the given file or a copy of the earlier stage. Retain the leftmost columns up to the width, then delete the indicated row. After deletion, number rows from 1. In the edits, columns are a, b, c and so on from the left. For example, `5=f2` sets column 6 of row 5 to symbol 2. Symbols are numbered from 0. A deletion is chosen to align successive stored matrices with the fewest cell edits, so it need not be the deletion the search first tried.

```python
from pathlib import Path
from hashlib import sha256
from string import ascii_lowercase
import sys

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

how, output = map(Path, sys.argv[1:])
output.mkdir(exist_ok=False)
book = {}
records = how.read_text(encoding="utf-8").split("```text\n@ ")[-1].split("\n```")[0]
for block in records.split("\n@ "):
    line, *changes = block.splitlines()
    tag, base, k, drop, expected = line.split()
    k, drop = int(k), int(drop)
    require(tag not in book, "duplicate stage")
    if base in book:
        rows = [r[:k] for r in book[base]]
    else:
        require(base in ("CA_505_3_16_6.txt", "CA_546_3_19_6.txt"), base)
        data = (Path("table/arrays") / base).read_text(encoding="ascii")
        rows = [list(map(int, s.split())) for s in data.splitlines()]
    if drop:
        del rows[drop - 1]
    for edit in " ".join(changes).split():
        number, assignments = edit.split("=")
        require(len(assignments) % 2 == 0, edit)
        for i in range(0, len(assignments), 2):
            c = ascii_lowercase.index(assignments[i])
            rows[int(number) - 1][c] = int(assignments[i+1])
    require(all(len(r) == k for r in rows), tag)
    raw = "".join(" ".join(map(str, r)) + "\n" for r in rows).encode("ascii")
    require(sha256(raw).hexdigest() == expected, tag)
    book[tag] = rows
    if tag.endswith(".txt"):
        require(Path(tag).name == tag, tag)
        (output / tag).write_bytes(raw)
    print(tag, len(rows), k, expected[:12])
require(len(book) == 12 and len(list(output.glob("CA_*.txt"))) == 3, "incomplete record")
```

### Edit record

```text
@ H CA_505_3_16_6.txt 16 0 f32c8c584afec0efcd4cbebf3abd1fe043ef4d2fc1557df6d24a38681f7c8539
@ H504 H 16 16 dd21f2e1858fcf07182caba333ddbc76bee28159b3709f3e5a8fb3340097d89b
5=f2 10=f0n1 11=g1o1 14=a1i1 21=p3 29=p0 31=j3 33=h5p5 36=k1 39=n5 44=p1 47=o1 49=l1 50=b2j3 51=h3p0
52=n0o1 53=i3 57=p0 59=e5m0 60=c0h2p4 66=b3 69=l3 71=f4n0 75=n0 86=a4i5 91=k0 97=b1m5 99=c5k5l2 102=n3
107=l4 111=n5 117=f4n4 126=j5 128=a0 133=k3 141=m5 142=m1 143=k3 148=k1l5 162=j4n4 165=i3n1 166=e0m5
170=d4l4 172=b4j2 173=k5 174=p2 175=n0 177=k1 179=p3 180=k0 187=d2l2 190=e3m3 191=d0 193=b4j2 209=n3
214=j3 223=h1p1 229=j0 236=f2 237=c3 239=m5 240=j3 241=i5 242=l1 245=n0 247=g1o1 249=c5k5 252=a0m2
253=n1p0 254=m0 268=o1 271=o5 276=d5l5 282=b3 284=a1i1 287=p1 289=n1 290=k2 291=g1o1 293=f2n2 294=g4l1
295=h3p4 297=h0p1 298=g1o4p3 299=g2h1p0 300=h1o1p0 301=k3 306=e5m2 309=a1i2 310=a0i1 317=b3 338=h0p5
341=g0h0o1 352=a4i3 357=e2m1 366=c5 379=h3p2 382=o3p2 383=g4h3 384=g3o2p1 385=c0k3 393=a3i0 394=a1i4
397=b0j3 398=c2k5 399=e0m3 401=b2j5 408=c1k4 411=e5m2 425=g5 426=g4 428=h0p3 435=h0i5 436=a3i0p1
441=e5m2 455=l5 463=h1p0 464=h1p0 465=p2 466=g4o2 467=h4o1p0 469=c1k0 470=h0i4 477=a5 481=b0j5
482=c2k1 490=b3j3
@ H503 H504 16 190 130eb6f349860900a6253c7d66d6b5ad0735de9189c0a8e16a3991515c3e8cb6
1=f4 5=f0n5 10=f2n3 11=e5o0 14=a2 26=m1 29=p4 31=b0p0 33=e4h4 34=e1f3m1n3 36=k5 39=f0h1l2n0p0
44=d5e2f0h5l5m2p5 49=l4 50=b3 51=h2p2 52=f5h4n5o2 53=i1 56=g1 57=p4 59=e1m1 60=h4k0 61=b2j2 65=j3k3
66=j3 67=i4 69=d2l2 71=c0f5i1n5 74=g1o1 75=f2n5 85=c4 86=a1 87=a3l5m5 91=k3l3 92=d1 93=d2l4 97=e1m1
99=k0l4 100=a1f2i1 102=n0 106=c2k3 107=d4 111=f1g4n0o1 116=e1m4 117=n0 121=d4 122=c5k5 126=j1 128=i0
132=b3g1j3o1 133=c2 140=e1m1 141=m0 143=c3k1 147=a2i4 148=c5d0k5l0 160=k1 162=b1f2j2n1 163=c0
165=a0i1n4 166=e5m2 168=p3 172=b2j5 173=c0k0 174=p1 175=f1n3 177=m1 178=o1 179=e3h3m5p2 180=c0
186=b0d2j0l2 187=d3l1 190=d4 192=b0j3 196=e1g1m1o1 198=p1 201=f0 203=h0p0 205=g5 208=n0 209=j2 212=o4
217=k5 219=f4 220=a5 222=h0p0 223=k4 228=b3j3 233=g5 234=e0m0 235=n5 236=c2k1 238=e1m1 239=b3j2
240=a5i3 241=d4l4 244=f4n4 251=i0 252=n0p3 255=f0 256=l5 258=b4e2f2g0j5m2n2o0p1 260=c5k5 261=a2
263=a0e1i0m1 264=f2 266=e1m1 270=g1o1 272=f2n0 274=c1k1 275=d3l4 276=e1 277=b1e4f1h1i0j1l5n1p2 281=j3
283=i3 284=d3l3 288=f1n2 289=c5k3 291=h5 292=f1n1 293=c3g0k3l4 294=h5 295=h5p0 296=h1p2 297=g4h4o3p1
298=g5h0o0p1 299=g3p5 300=c1k2 301=a0i1 305=e2m3 307=d1l2 308=i4 309=a1i2 312=b2j3 313=c2k3 316=b0
321=b1j2 326=e0m4 328=d3 336=h1p3 337=h1p3 338=h2p4 339=g4h5o0p1 340=g1h1o2p4 342=c0k5 343=a1i1 351=i5
353=e4m1 354=b0j2 356=e0m2 358=b1j3 363=b3j5 364=b2j4 365=c0 378=g5h1p5 379=o1p1 380=g3h3o4p3
381=g5h5o2 382=g2h0o3p3 383=g4h4o1 384=c1k4 385=a2i5 388=e3m0 392=a0i3 395=e0m2 397=c0k3 400=b1j4
401=f4n1 402=d0 405=b2j5 407=c2k5 410=e1m4 415=e0 419=f5n2 423=g4o4 424=g2 425=o2 427=a5i2 432=h3p3
434=a3h2 435=a4 440=e0m4 447=b0j1 454=d5 456=f3n2 458=h3p1 462=g1h3o3p2 463=g3h2o2p1 464=h0o2p1
465=g3h5p4 466=g4h0o3p5 467=h4p3 469=a2h1i1 471=f4n3 472=e1m5 475=d5l4 476=a0 477=a1i0 479=e5m4
481=c0k5 483=f5n4 485=f2n0 486=d4l3 487=f3 488=b2j0 489=b2j1 491=c2k1 499=e3m2 502=d3l2 503=f0n5
@ CA_503_3_16_6.txt H503 16 0 152bac851b5f70b47f28f582ba6eabf79332a5037caf8bfebb0f9afbe3c9c90c
1=f0 11=o2 21=p0 33=p3 62=h2 66=j0 67=i1 71=n4 99=c0 111=f4 126=b3j2 129=i4 147=a1i2 165=f5 167=j1
179=e4p4 192=j0 244=f5 248=c3 261=i5 263=m4 267=o3 275=d1 276=e5m3 277=l0 297=g1h5o1 308=i2 316=j2
321=j0 328=d5l4 342=c5 379=g4h1o4 381=g4o1 388=e1m4 402=d3 424=g4o2 425=g3 435=i5 454=d3 464=h5 472=e4
483=f4 488=j3
@ J CA_546_3_19_6.txt 19 0 6f2620ac70ecf4236a6537d3aaae3bdea2e28fe0cd83ccae1c042bac119ad957
@ J545g J 19 356 5716be7b3631d9a626330d467832f92ab2ddd974d38fb5c2f5c850d8c716b248
337=g2h1i2j4k2l4s3 338=h1i2j1k2l2 339=g2h4i3j2k3l1 340=g3h3i3j3k3l3s1 341=g4h1i1j1k4l1s3 342=g2h3l2s3
343=g0h3i3j3k3l3s2 344=h3i3j3k3l3 345=g3h2i2j2k2l2s1 346=g4h0i0j0l0s3 347=i3j3k1l4 348=g0i1k1l1s2
349=h1i1j1k1l1 350=g3h1i1j1k1l1s1 351=g4s3 352=g2h5i5j5k5l5s3 353=g0h5i5j5k5l5s2 354=g5h5i5j5k5l5s2
355=h5i5j5k5l5 356=g2h0i0j0k0l0s3 357=g0h0i0j0k0l0s2 358=g3h0i0j0k0l0s0 359=g3h0i0j0k0l0s1
360=h0i0j0k1l0 361=g2h4i4j4k4l4s3 362=g0h4i4j4k4l4s2 363=g4h4i4j4k4l4s1 364=g3h4i4j4k4l4s1
365=g4h4i4j4k0l4s3 366=c1o2 367=c1o3 368=c1o4 370=c1d3o0p2 371=a2g5m3s1 372=a2m4 373=a3m2 374=m5
375=a2k4m1 380=k0 381=r2 384=g2s0 385=f0r5 386=e3q2 387=e4q0 388=e4q1 389=e4q2 390=e3g0h0i0j0k0l0q2s5
391=g3s0 394=c3o5 395=h4i4j4l4 400=e3g3k4q2s2 401=d5p0 402=d0p2 403=d5 404=d5p3 405=d3k1p2 406=a0m1
407=a0g4m2s0 408=a0m3 409=a0m4 410=a3k4m2 411=a1m2 412=a1m3 413=a1m4 414=a1m5 415=a1f3k4m0r2
420=e3g5q2s4 424=e5q3 425=g1s0 426=b0n1 427=b0g3n2s5 428=b0n3 429=b5n3 430=b0n5 431=c0o1 432=c0g5o2s1
433=c0o3 434=c0o4 435=c0f3o5r2 437=g1s3 440=k0 444=g5s3 445=e5q4 446=b1n2 447=b2n4 448=b1n0 449=b1n5
450=b5e1n4q0 451=f3r4 453=f2r1 454=g1s5 455=f3k0r2 457=d4p0 458=d5p2 459=d0p2 460=d2p1 464=f3g4r2s3
466=g3s4 469=b4 470=e0k0q5 471=b2n3 472=b2n4 473=b2n5 474=b2n0 475=b2n1 480=e3q2 481=c2g4o3s5 482=c2o4
483=c2o5 484=c2o0 485=c3o2 495=e4k4q3 510=a3k1m2 512=d3g4o2s3 514=c4o2 515=c4o3 516=g4m2 520=a4m3
521=e5q0 523=q3 524=e3q1 525=e3g2k1q2s1 529=f4g4r3s3 530=k4 532=g5s1 535=e2k1q1 536=d4p5 537=d1p0
538=d4p1 539=d3p1 540=c3d4k0o2p3 541=f5r0 542=f5r1 543=f5r2 544=g0s4 545=f5k1r4
@ J544g J545g 19 445 8d7c70b70d255be8f7875e1d50147d4104206c3211a8f485e2100fc3230f4c5c
337=h3i1j1k5l3 338=h3i3j3k3l3 339=g5h2i2k2l2s2 342=h2i2j2k2 343=h2i2j2k2l2 344=g5h1i1j1k1l1s2
346=h4i4k0l4 347=h1k5l1 348=h1j1 349=g5h3i3j3k4l3s2 352=k3 355=f5r3 358=g5s2 361=k1 363=g5k3s2
366=c5o0 367=c5o4r4 369=c5o5 370=d5p4 371=a1b2e4g3h5i5j5k5l5n4p2q0s5 372=a5m1 373=a2m5 374=a2m3r4
375=d4p3 376=k1 378=c0k3o3 380=c2o1 381=f5k3r0 382=f5g2r1s4 383=f5r2 385=f1r0 386=e5k1q0 388=e3k3q0
390=h4i4j4l4 391=c1g1o2s2 392=c5f1o4r0 393=c5o2 394=c1 395=h0i0k1l3 396=k5 401=d0p1 402=d5p1
403=d3g1s4 406=k5 407=g3s5 411=k5 413=a0m3 415=f0r5 419=a0f1r0 421=e1k3q2 422=e5q1 423=e4q1 426=k4
427=b3n5 428=k4 429=b3n1 430=g3s2 432=g3s5 433=c4o1 435=f4r3 436=k1 437=a4g3m0s5 438=a1k3m4 439=f1r5
440=h3i3j3k3l3 442=f5r1s2 443=m5 444=f3r1 445=k4 446=b1n3 447=k4n4 450=k1 451=g1s3 452=f4k3 453=f3r1
455=d0k3p1 457=g0s3 458=d4p3 459=d0p5 460=k4 461=f5g5r1s1 462=k4 463=r1s2 465=g4k1s5 467=k3 468=b0n4
469=b4n3 470=g5k4s0 472=b3k4n0 475=k4 476=f1r0 477=k4 487=d4g3 490=k5 491=c5f3o0r3 492=d0g4p1
494=b4e1q2 495=k3 496=b0n2 497=b2n5 498=b5n3 500=k4 502=d4g3k4p3s0 503=m3r4 506=a2m4 508=a0f5m5r3
509=a0m5 510=k3 511=a3b4e1f3m2n5q2r2 514=c5o4 515=g5k3m4s0 517=a5m2 520=e1q2 521=e3q5 522=e5q2 525=k5
526=f5g4r1s0 528=f3g3r1s1 531=g3s5 532=b1n0 534=b0n5 535=d3k1p4 536=d3p5 537=g2k3s5 539=c4o3 540=f4r5
542=f3r0 543=f3r1
@ CA_544_3_19_6.txt J544g 19 0 b2cc836d93b898bdc9e97c3e25b6c5da7ed55862c54b3c5a6d19e19db2b25744
337=h1k4l1 346=i0j3l3 347=h3l3 355=f3r4 362=f3o0 367=f1r0 369=c3o1 371=f2 378=c4o1 391=c5g3o4
392=c4f0o0r2 395=h3i3l0 401=d4p5 403=d0 413=a1m4 415=f4r3 419=f4r2 427=b5n1 430=g0s5 433=c0o3 435=f2r1
438=a5m2 439=a4f3r4 440=h0i4j0l4 442=g0 446=p1 449=b4n3 457=d0p1s1 458=p2 459=d4p3 466=b3n5 470=s1
476=c1f5 491=r4 492=d5g5p0s0 508=f1r0 515=g1s2 517=a0m3 532=b4n1 534=b5n4 536=d0p2
@ J545c J 19 353 c2ed954a3022944da06c5e4a941bf45e404652b7e452b71b1f6d04390ce4d8cc
337=g3h3i3j3k3l3s4 338=g4h4i1j1k3l3s0 339=h1i5j5k5l1 340=a5b5c5d5e5f5g5h3i3j3k3l3 341=h3i3j3k3l3
342=g3h2i2j2k2l2s4 343=g4i3j3s0 344=i5j5k5 345=h0 346=h3i3j3k3l3 347=g3h4i4j1k4l4s4 348=g4h3i3j3k3l3s0
349=h1i5j5k5l1 350=h1j5 351=h3i3j3k3l3 352=h5i5j0k5l5m1n1o1p1q1r1 353=g5h1i5j5k5l1s2
354=g4h5i5j5k5l5m5n5o5p5q5r5s0 355=g4s3 356=g3h0i0j0k0l0s4 357=h0i0j0k0l0 358=h1i5j5k5l1
359=h2i0j3k0l0 360=g3h3i3j3k3l3s2 361=g3h4i4j1k4l4s4 362=g4h4i4j4k4l4s0 363=g3h1l1s0 364=h4i4j4k4l4
365=a0b0c0d0e0f0g3h1i2k2l1 367=c1o3 368=h4i4j4k4l5o4 369=c1h1j5o5 370=c2j0o1 371=a5f2j4m0r3 372=a2m4
373=h2l2 374=a2h0m0 375=a1m0 376=h1i1k1l1 378=l5 381=g2s3 382=f5r1 383=i2j2k3l4 384=f4j0r2 386=e4j1q5
387=e3g3q4s4 388=l5 389=e3q1 391=c3o4 394=h2j3 395=e0j2q5 396=j4 397=g2s4 398=h2l2 399=h0 401=d5p0
402=d5p1 404=h2j3 405=j2 406=a0j4m1 407=a0m2 408=h2l2 409=a0h0m4 410=a2m1 411=a1j4m2 412=a1m3 413=h2l2
414=a3h0m5 415=a0m5 418=h3i3j3l3 419=h1j5 420=j0 421=e5q0 422=g2q4s2 423=i2j2k3l4 424=e5j0q3 425=e2q1
426=b0n1 427=b0n2 428=k2 429=b0j2n4 430=b4h0i0j2k0l0n3 431=c0e3o1q4 432=c0o2 433=c3h5k3l4 434=c0h1j5o4
435=j0 436=a4f1j1m5r2 438=e4l5q1 440=e3q2 441=f3g5r4s0 443=c3h1i5j5k5l1o4 444=h1j5 445=j0 446=b1d4n2p5
447=b1n3 448=k2n1 449=b1j2n5 450=b1h5i5j5k5l5n0 451=f3g1j1r4s2 452=f4r0 453=l5 458=i2j2k3l4 459=j0
461=f3r4 463=k2 464=j2 465=b3h2i5j0k5l5n4 466=b3j1n4 468=d1l5p4 471=b2e1n3q2 472=b3n4 473=k2
474=b2j2n0 475=b2h4i4j4k4l4n4 477=g1s3 478=k2 479=j2 480=b0h4i4j1k4l4n1 481=c2o3 482=c2o4
483=c3h0i0j0k0l0o4 484=c2h1j5o1 485=j0 488=h3i5j5o4 489=h1j5 490=j0 491=j4 493=h2l2 494=h0 496=b5n0
497=n4 498=e0i2j2k3l4q3 499=j0 501=f5r0 503=f0k2r3 504=j2 505=b2h5j5k1l1 506=a3f0m4r1 508=d2p5
509=h2j3 510=d0j2p5 511=c4o5 513=i2j2k3l4 514=j0 515=d5p4 518=i2j2k3l4 519=j0 520=f4r3 521=e3q4
522=e3g0q4s4 523=e1q4 524=h2j3 525=j2 526=f3j4r4 528=h2l2 529=h0 533=f3r0 534=h2j3 535=g2j2s1
536=b3d3j1n4p4 537=d4p0 538=l5 539=p1 540=d1p0 541=f3g0r4s1 542=f3r5 544=f3h2j3r1 545=f2j2r1
@ J18 J545c 18 0 2a789ae63034e1669cd137ec042b6a3ceabab9f8238dc9cfd82848407f4ba414
@ J544c J18 18 416 c855dba817cc1c0e824eb5b9f72a1f587212314f928af61eab68e27860d533bc
338=h2i2j2k2l2 343=i1j1 345=g0h3i3j2k3l3 346=b0n1q3 347=h1j0l1 350=g0 352=g0l4 355=g2 359=g0l5 361=j5
362=b0p0 364=g0l0 365=g0h0i1j1k1 368=c4o5 369=d5 371=a4m5 376=h4i0k0l0 377=c4o0 379=l0 380=f2r1 381=j1
384=l4 385=o5 386=j5 387=e2g5q3 389=e5l0q3 392=c0o2 394=l5 395=b5n4 397=g5 399=g5 402=g1 404=d2l5p0
405=o3 409=a3g4m1 412=a5m1 414=a1 415=a4m3 416=g5n1p0 417=h2i2j2l2o5 418=g3q3 420=e0j1q1 421=e4g5q0
423=e3g1l4q4 424=b3e0n2q5 425=b3n4 428=g4 429=b1n0 430=e5q0 431=c5o1 432=c0o3 433=g4 435=a5j5m0
436=a3m5 438=g4l0 439=b4q5 442=j1l5 445=d3p4 447=n3 450=j5 453=f3l0r1 454=a0m5 455=d5j1p0 456=d5g0p1
457=d5p5 458=d5l4p3 460=g4 464=b1i2k2l2n0 465=b0j5n1 467=d2p5 468=b4l0n2 469=g4 470=e3q4 471=b0n1p4
474=b1n0 476=g5 478=e2q3 479=b1h3i3j3k3l3n0 480=d0p1 482=c1o2 483=c3o4 486=d5g3p1 487=h5i3j2k1l3
489=b3e2n4q3 491=d5p1 495=j1 496=d3p4 498=l4 501=d5g4p1 502=f3r0 504=b1h1i1j1n0 505=a5m0 507=d1p4
508=l5 510=j1 513=g4l4 515=j1 516=a1m3 518=a2l4m3 521=e5g5q1 523=g2l5 526=b3d3p4 529=b3e3n4q4
530=i1j5k1l5 531=b1d1p3 532=f0r3 533=b5g4l5n3 534=g0 535=b2j5n3 536=d5g2p1 538=d4l0p2 543=f5l5r3
544=f1r0
@ CA_543_3_18_6.txt J544c 18 416 406b86b4626bc5b927bfa23f524b687cdacf6fa311124639cb1702c6197d2871
337=g5h4j5 338=h4j1l5 342=g2h4j5 343=h5j2 344=c4o0 346=e2n5q1 347=g4h4i0j5l0 351=e3m5q0 352=h4
354=h1j4l2 355=g0 356=g4h4j5k4 359=c1e0q1 361=g1k5 362=b5d4h2j5 364=h5 366=c1g2o2 367=g3h4j1l5
368=c1j1o4 369=d2 370=c5o4 371=g0h0j0 372=g5h5j2 373=j0 375=l5 376=g0h2i4j2k5l4 377=g3h2j5 378=j1
379=c3e0h5o1q4 381=g3h0j0k0 382=g0h1j4l2 383=j4 384=h4 385=c2l1o1 386=g1h5j1k5 387=e3g2h2j5q5 388=j1
389=e4h5q2 391=a3b3e3g3h4i5j5l5m4n4q4 392=g5 393=j2 395=e2q1 396=g0h5j1 397=g2h5j2 398=c3j0o0 399=e4q2
400=l5 401=g4h3j3k4 402=g3 403=j2 404=d3p1 405=c4o5 406=j3 407=g1h5j2 408=j0 409=a4m2 410=l5
411=g0h2j2 412=g3h5j2m0 413=j0 415=a1l5q4 416=c1h1i1j0k1l1o4 417=e4g0q2 418=e0q5 419=e4g3k0q5
420=g2h1j4l2 421=j4 422=e4h4q2 423=e2l1q1 424=g5h1j4 425=g1 428=a2e3m5q0 429=e4g2h1j4q5 430=g1h4j1l5
431=c1j4o4 434=a3g1h1j4k5m4 435=g1h2j5 436=e1j1q4 437=h5 438=e2n3q1 439=g2h3j4 440=g0h4j1l5
441=c1h3i3j3k2l3 444=d1g5h2j2p2 445=g3 447=b4n2 448=l1 449=h2j2k5 450=f3g0h2j5r4 451=c4f3j1o0r5 452=h5
453=a1e5m3q0 454=d4g3h3j3k0p5 455=g1h1j4l2 456=d2j4 457=h4 458=a2e3l1m5q0 459=g5h5j1 460=g0
464=g1h0j0k5 465=g5h2j5 466=d1j1p4 467=b1h5n5 469=e0g5h0j0q1 470=b5d2g5n0p3 472=f3 474=g5h5j1 475=g2
476=d5p2 477=e4g3q2 479=h0j0 480=g5h4j1l5 481=j2o4 482=c4e2o0q4 484=g2h3j3 485=g0h4j1l5
486=c1h2i5j5k5l2 488=b2n1q1 489=g0h3j3 490=g2h5j2 491=j0 493=l5 494=g3h2j2k0 495=d0g3h1j4l2n5p2
496=e4j4q1 497=h4 498=l1 499=b1d3e2g4h0i0j0k4l0n2p4q3 501=c2o3 502=a1b0c4d5e2g2h5i2j1k2l2m3n1q3r5
503=l5 504=a4g4h2j2k4m5 505=g3 506=d3j2p0 507=a3m1 509=g3h1j4k0 510=g1h1j4l2 511=j4 512=c5e2h4o0q4
513=l1 514=g3h0j0k0 515=g5h1j4l2 516=c0f5j4o3r2 517=a0h4m4 518=l1 519=c1h5j1k4o2 520=g2 521=e0j2q3
524=g0h4j3 525=b4d5g0h5j2n1p2 526=j0 527=c3e3q0 528=b1e2l5n0q1 529=g1h1j4l1
530=a0b5d2e4f3g5h3i3j2k3l3n3o2p0r1 531=g1m4o3q5r2 533=g2 534=g1h3j3k5 535=g5h2j5 536=j1 537=h5
539=g4h1j4k4 540=g0 541=a1j2
```
