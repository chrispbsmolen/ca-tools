Construction: Bush index-one orthogonal array over GF(19) with symbol erasure and a bipartite matching of missing interactions to erased cells.

Built from: N/A

Program: `submissions/bansal-matching-t4-t5-2026-12/programs/matching.py` in this repository, Python 3.10 or later, standard library only. Copy that file as matching.py and run the commands below. There are no random seeds.

AI tools used: yes

```sh
python3 matching.py --emit 5 20 17 > CA_2475736_5_20_17.txt
python3 matching.py --emit 5 20 18 > CA_2476079_5_20_18.txt
```

Use K. A. Bush's orthogonal array of index unity. Enumerate coefficient
tuples (constant term first) in lexicographic order over residues 0 to 18.
Evaluate the polynomial at 0 through 18 and append the coefficient of X^4.

For 17 symbols erase 0 and 1, drop those two constant rows and drop all
361 monic quadratics. For 18 symbols erase 0, drop the zero row and drop
all 19 monic linear polynomials. A deleted nonconstant row loses only
interactions on finite columns, since its last entry was erased.
Use the matching in the program to assign each missing interaction to
a distinct erased cell of a surviving row, sharing the matching across
column sets related by scaling. Fill any remaining erasures with the
smallest retained label and renumber from zero.

This extends Arihant Bansal's matching construction in
`bansal-matching-2026-12`. Related work on symbol fusion is due to
Colbourn, Kéri, Rivas Soriano and Schlage-Puchta. No existing array file
was used. Arihant Bansal directed the work. GPT-6.3 Astra in OpenAI Codex
developed the construction.
