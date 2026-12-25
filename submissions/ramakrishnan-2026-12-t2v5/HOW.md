# CA(44; 2, 22, 5)

Construction: two starter words of length 22 with entries in Z_5, developed cyclically over Z_22
acting on the column positions (all 22 rotations of each word). The group acts trivially on the
symbols and there are no fixed columns and no constant rows, so this is the two-starter, no-fixed-point
case of the group and cover-starter constructions (Meagher and Stevens 2005; Lobb et al. 2012). The
starters were found by simulated annealing.

Built from: N/A (built from scratch)

Program: the array is fixed by the two starters:

    s0 = 3 4 2 2 2 2 3 2 3 0 3 4 0 0 1 4 3 3 2 3 1 1
    s1 = 0 1 0 2 4 4 1 0 1 4 0 4 3 0 4 2 1 2 0 1 4 3

Row (j, i), for j in {0, 1} and i in Z_22, has s_j[(c - i) mod 22] in column c. The file lists the
22 rotations of s0, then the 22 rotations of s1. This one-line command rebuilds it exactly:

    python3 -c "s=['3422223230340014332311','0102441014043042120143']; print('\n'.join(' '.join(s[j][(c-i)%22] for c in range(22)) for j in range(2) for i in range(22)))"

Why it works: columns c and c+d show the pairs (s_j[x], s_j[x+d]) over all x and j, which depend
only on d, and distance 22-d gives the same pairs reversed. So it suffices that each d = 1..11 shows
all 25 pairs, which it does (the rarest pair appears exactly once at every d).

Search settings: simulated annealing with random restarts over the 44 starter entries. Cost =
number of (distance d in 1..11, ordered pair) combinations not shown. Move = change one random entry
to a random other symbol, accepted with the Metropolis rule. Each run starts from uniformly random
starters and makes 300,000 moves while the temperature falls geometrically from 1.0 to 0.02; runs
restart until cost 0 or 900 s of CPU time. Random numbers come from xorshift64 seeded from the seed
argument. Command: `cyc2 22 2 5 2 900 300000` (arguments: n m v seed seconds moves-per-run). It reached
cost 0 on the run after 6652 failed runs, in under 20 minutes on one laptop core; a rerun with the same
seed reproduced the same starters. The 60-line C source is available on request.

AI tools used: yes
