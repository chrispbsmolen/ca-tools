# Coset lifts on k = q + 2 columns, q = 7, 11, 13, 17, 19

Construction: coset lift of a short list of representatives over the Bush code. Each of the m representatives (c, d, a, b) over GF(q) is written out as a row of an m x (q+2) table: the q entries c + alpha d for alpha in GF(q), then a, then b. If every two columns of this table contain all q^2 pairs, the lift is a CA(m q^(t-2); t, q+2, q). The lift is the kernel construction of Colbourn, Keri, Rivas Soriano and Schlage-Puchta (2010); the reduction to this strength-2 table is Justus Jeserigk's. The start lists use his skeleton: one heavy line, Redei-type blocking sets packed by an integer program, and a Konig edge colouring. A local search with additive constraint weights (in the style of PAWS, Thornton, Pham, Bain and Ferreira 2004) then removes 1 to 3 representatives. Local search on these models is not new either: Jeserigk used it before us (see Credit).

Built from: N/A (no table array was used as a start; the starting lists are computed by start_lists.py)

Program: lift.py in this folder (Python 3, standard library only) rebuilds the arrays from the lists R_q*.txt:

    python3 lift.py 13 4 R_q13_m237.txt > CA_40053_4_15_13.txt
    python3 lift.py 17 4 R_q17_m401.txt > CA_115889_4_19_17.txt
    python3 lift.py 19 4 R_q19_m502.txt > CA_181222_4_21_19.txt
    python3 lift.py 11 5 R_q11_m168.txt > CA_223608_5_13_11.txt
    python3 lift.py 13 5 R_q13_m237.txt > CA_520689_5_15_13.txt
    python3 lift.py 7 6 R_q7_m67.txt > CA_160867_6_9_7.txt

AI tools used: yes

## How the lists were found

    python3 start_lists.py . 7 11 13 17 19
    cc -O3 -std=gnu11 -o search search.c
    ./search 7 67 1 60 R_q7_alg2_m68.txt R_q7_m67.txt
    ./search 11 168 6 60 R_q11_alg2_m169.txt R_q11_m168.txt
    ./search 13 237 1 60 R_q13_alg2_m238.txt R_q13_m237.txt
    ./search 17 401 1 60 R_q17_alg2_m402.txt R_q17_m401.txt

q = 19: the m = 502 list came from an earlier run of the same program from R_q19_alg2_m505.txt; its seed was not logged. 382 of its 502 lines are lines of that start list. The file is sorted; the other four are in the order search writes them.

These commands were run again on 29 December 2026 on an Apple laptop and gave the q = 7, 11, 13 and 17 lists byte for byte. q = 7 needs 10,112,591 steps (about 19 seconds there), q = 11 needs 28,981, q = 13 needs 1,277 and q = 17 needs 4,747. On a slow computer raise the limit of 60 seconds.

The start lists depend on the scipy version or the system. With scipy 1.18.1 on Windows, start_lists.py gives start lists of the same lengths, but with other lines for q = 7, 13, 17 and 19, so the search commands cannot be expected to give the same files there. The line counts for q = 19 in this file refer to the start list made with scipy 1.17.1. The submitted lists and lift.py do not depend on this.

The arguments of search are q, m, seed, seconds, start list, output list. start_lists.py needs numpy and scipy (scipy 1.17.1 was used). lift.py does not need them.

The lists for q = 7, 11, 13 and 19, and lift.py, search.c and start_lists.py, are already in this table, in submissions/ling-2026-12-qplus2-lifts-small (pull request 530). Of the lists and programs, only R_q17_m401.txt is new here.

## Sizes

| array | m | smallest size in the table at 10d08b57 | rows saved |
|---|---|---|---|
| CA(40053; 4, 15, 13) | 237 | 40222 | 169 |
| CA(115889; 4, 19, 17) | 401 | 119068 | 3179 |
| CA(181222; 4, 21, 19) | 502 | 185193 | 3971 |
| CA(223608; 5, 13, 11) | 168 | 226270 | 2662 |
| CA(520689; 5, 15, 13) | 237 | 522886 | 2197 |
| CA(160867; 6, 9, 7) | 67 | 163268 | 2401 |

## Credit

* Justus Jeserigk (covering-arrays-theory) for most of the method:
  * the reduction to strength 2 (docs/PHASE7_T2_REDUCTION.md, pull request 91);
  * the type I blocking sets (docs/PHASE8_ARGUMENTE.md section 1.2), the skeleton with one heavy line d = 0, pure-a lines and pure-b lines, and the packing condition (section 1.3), and the integer programs that pack them (scripts/phase8/ls_pack.py for his lists at q = 11, 13 and 17, and scripts/phase8/apex.py, with one common point, for his list at q = 19; pull request 113);
  * the completion of the heavy line by vertex splitting and a Konig edge colouring (section 1.3, and scripts/phase8_spec_repro.py);
  * local search on coset-lift models: a tabu search on the same strength-2 model at q = 7 (scripts/phase8_p7_tabu.c); a WalkSAT/PAWS trial on that model at q = 9 (27 November 2026, docs/phase8/SPRINT_BAER3_PRIME_LOG.md); and a tabu search with PAWS weights on his k = q + 3 model (28 November 2026, scripts/phase9_m3_search.c and docs/phase9/M3_DETERMINISTISCH_LOG.md), which starts from a constructed list and removes representatives, as we do here. His log for q = 7 (docs/phase8/SPRINT_BOUNDS_Q16_LOG.md) reports a short try for m = 67 that stopped at one uncovered pair and leaves the question open.
* All six arrays these improve on are his: the q = 7 array is from pull request 91, the other five are from pull request 113.
* Bai XunDi (2026) developed line-polychromatic constructions and earlier bounds for k = q + 2.
* T. N. Sitjar (2026), new upper bounds for covering arrays of strengths 3 to 6, for the general form: a covering array as a union of cosets of a linear code.
* Colbourn, Keri, Rivas Soriano and Schlage-Puchta (2010) for the kernel lift, and Bush (1952) for the code.
* Added here: a second type of blocking set (type II in start_lists.py: point at infinity at a vertex of the projective triangle; (q + 1)/2 points on one pure-b line and one on each of (q - 1)/2 others, where type I has one point on one pure-b line and two on each of (q - 1)/2 others), its place in the packing next to type I, a step that moves surplus pairs onto the heavy line, and the search runs. The type II sets are used at q = 7, 11, 17 and 19, and the surplus step at q = 7 and 17. At q = 13 the start list uses type I only. It has the same skeleton and length (238) as Jeserigk's list, and his log reports 238 from apex.py too, so for the two q = 13 arrays only the search step, which removes one representative, goes beyond his method. We did not find type II sets in the parts of his repository we read; ls_pack.py and apex.py leave out the two directions that would give them.

None of the submitted lists was obtained by starting from one of Jeserigk's lists. Our start lists share lines with some of his because both follow the same skeleton: 147 of the 502 lines at q = 19 are also in his 516-line list data/phase8_repro/R_q19_v19_j1_n7_m516.txt, and 146 of those come straight from start_lists.py. The array we improve on at v = 19 uses another list, data/phase8/R_q19_m513.txt (513 lines); our list has no line in common with that one. The same count against the lists behind the other arrays we improve on gives 5 of 67 at q = 7 (data/phase7/R_q7_m68.txt) and none at q = 11, 13 and 17. These are counts of equal lines. We did not test whether two lists are the same after renaming symbols. An earlier 13-symbol list of ours did start from his m = 238 list; it was thrown away and the search was run again from our own list.

## Checks

Every array was checked over all column sets by ca_verify and by tools/ca_crosscheck.c of this repository. A third checker, written separately, agrees, and with the last row of each array removed it reports missing combinations.

## Limits

We do not claim the method is new or the sizes are optimal. No human expert has checked this work.
