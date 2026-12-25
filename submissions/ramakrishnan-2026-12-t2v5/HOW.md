# CA(44; 2, 22, 5)

Construction: cyclic development of two starter vectors over Z_22 (a group construction in the
sense of Meagher and Stevens 2005, with two starters and no fixed points), the starters found by
simulated annealing.

Built from: N/A (built from scratch)

Program: the array is fixed by two starters of length 22 over {0,...,4}:

    s0 = 3 4 2 2 2 2 3 2 3 0 3 4 0 0 1 4 3 3 2 3 1 1
    s1 = 0 1 0 2 4 4 1 0 1 4 0 4 3 0 4 2 1 2 0 1 4 3

Row (j, i), for j in {0, 1} and i in Z_22, has s_j[(c - i) mod 22] in column c. The file lists
the 22 rotations of s0, then the 22 rotations of s1. To rebuild it:

    python3 -c "s=['3422223230340014332311','0102441014043042120143']
    print('\n'.join(' '.join(s[j][(c-i)%22] for c in range(22)) for j in range(2) for i in range(22)))"

Why it works: in columns c and c+d the pairs shown are (s_j[x], s_j[x+d]) over all x and j, which
depend only on d, and distance 22-d gives the same pairs reversed. So it suffices that each
d = 1..11 shows all 25 pairs, which it does (the rarest pair appears once at every d).

The starters were found by a simulated annealing search over pairs of starters (cost = number of
missing (distance, pair) combinations), single-cell moves, run with seed 2 for under 20 minutes on
one laptop core.

AI tools used: yes
