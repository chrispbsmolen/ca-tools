# CA(304; 3, 276, 4), CA(344; 3, 286, 4) and CA(101; 3, 51, 3)

Submitted by Piyush Kumar, independent.

Construction: for 4 symbols, column extension of CA(304; 3, 256, 4) by simulated annealing, with new columns that are constant on most 4-row orbits, under a symmetry of order 5; for 3 symbols, two cover starters developed under Z_5 x Z_5 with one fixed column, a swap of symbols 0 and 1 and one constant row, found by simulated annealing.
Built from: table/arrays/CA_304_3_256_4.txt (Piyush Kumar) for the two 4-symbol arrays; the 3-symbol array was built from scratch.
Program: the Python program at the end of this file rebuilds all three arrays exactly from the data listed here. The data were found by a stochastic search, so this file and the array files are their own record.
AI tools used: yes

## Starting array and credits

- CA(304; 3, 256, 4) is Giovanni Arangio's additive-map construction with the maps restricted to orbits of a multiplicative subgroup of GF(256). Its 256 columns are the first 256 columns of the first 304 rows of both 4-symbol arrays, unchanged.
- The idea of adding columns that are constant on each group orbit of rows is known at strength 2 (Yang Yu, yu-2026-12-t2-onecol, on arrays of Giovanni Arangio; Matt Van Horn's block-constant groups). Here it is used at strength 3, with some blocks not constant.
- The method of CA(101; 3, 51, 3) (group development of starters, a symbol swap, a fixed column) follows Chateauneuf, Colbourn and Kreher 1999, Meagher and Stevens 2005 and Lobb et al. 2012. RuffledZest's CA(63; 3, 21, 3) is an earlier strength-3 array here with a starter plus a fixed column.

## The two 4-symbol arrays

Symbols 0..3 are F_2^2, addition is bitwise XOR. For masks p, q let L(x) = parity(p AND x) + 2 parity(q AND x), x = 0..255. Each map L_b gives four rows (b, c), in the order c = 0, 2, 1, 3, and column x has entry L_b(x) XOR c. New column j has entry f_j(b, c).

Every triple of columns is covered if and only if
1. the first 256 columns form a covering array;
2. for every new j, every z != 0, x, a, w, s some b has L_b(z) = w and f_j(b, a XOR L_b(x)) = s (two old columns x, x XOR z and one new);
3. for all new i < j, x, a the pairs (f_i, f_j)(b, a XOR L_b(x)) take all 16 values (one old, two new);
4. any three new columns show all 64 triples.
A block b on which f_j is constant serves condition 2 for all x and a at once, so most blocks are constant in most new columns.

Data: one entry per map, `p q i F0 F1 ...`. i = P(b) is the index of the image of map b under a permutation P of order 5 (multiplication by an element of order 5 of GF(256), polynomial x^8+x^4+x^3+x^2+1). Fo lists f_5o(b,0) f_5o(b,1) f_5o(b,2) f_5o(b,3). The other columns are f_(5o+g)(P^g(b), c) = f_5o(b, c), g = 0..4.

Search: simulated annealing on the Fo, first with the stricter requirement that constant blocks alone serve condition 2, then with the exact count of uncovered triples. For 344 rows, 10 maps (two P-orbits) were added first, chosen to even out how often each value L(z) = w occurs.

CA(304; 3, 276, 4), 76 maps:

0 0 0 3333 0000 3333 1111; 70 143 4 3333 3002 2022 2130; 74 226 5 0000 0323 2222 1103; 55 3 6 0000 0000 1111 3333; 203 118 7 1023 3333 1111 3201; 12 109 8 0000 0000 0000 3333; 125 225 9 3112 1111 0000 3021; 252 117 10 0000 1111 1113 0000; 199 27 11 2222 0000 0233 1111; 113 140 12 2222 3333 2103 2031; 129 148 13 2222 1111 1332 3333; 59 110 14 1203 1111 0012 3333; 182 151 15 2222 1111 0211 1111; 240 24 1 0000 3333 1111 0000; 186 250 2 0000 3333 2222 0000; 141 249 3 0000 1111 2222 2222; 11 15 19 2301 1111 3333 0000; 145 11 20 2103 3302 3333 2222; 38 145 21 0231 1111 0321 0000; 4 38 22 1111 1111 3333 3012; 154 4 23 1111 3333 3333 2222; 183 154 24 1111 0000 1211 2222; 34 183 25 0000 2102 0000 2222; 158 34 26 3333 3333 0113 2222; 45 158 27 1111 0130 3333 1111; 149 45 28 0122 1111 0000 2222; 188 149 29 1111 2301 0000 1030; 179 188 30 0000 0000 1111 1111; 184 179 16 0000 1230 3333 1111; 41 184 17 2222 1111 1111 1032; 15 41 18 2133 3120 2222 2222; 100 170 34 1032 0000 0000 2222; 212 144 35 3210 0000 1230 0000; 26 244 36 1111 1111 0000 1111; 94 32 37 3333 2222 0320 0000; 176 58 38 2310 0023 1111 3333; 206 100 39 3333 2001 1111 3333; 68 212 40 3333 3333 0000 2113; 238 26 41 1111 2222 1111 3333; 126 94 42 3333 3333 0000 2013; 138 176 43 3333 0000 0000 0000; 170 206 44 3201 0000 2222 0000; 144 68 45 2203 1020 1111 3333; 244 238 31 1111 0000 3201 0000; 32 126 32 3333 1111 3333 2222; 58 138 33 0000 3333 0000 0310; 18 66 49 1111 1301 3203 1111; 185 208 50 0312 1302 2222 0000; 251 128 51 2222 3333 3321 0000; 43 233 52 2222 2222 1310 3333; 171 146 53 1111 2222 3210 0000; 66 80 54 2222 2222 2222 1111; 208 105 55 1111 0000 3333 3333; 128 123 56 3333 1111 1111 2013; 233 194 57 2222 0132 0000 0000; 146 57 58 2222 0123 2222 2301; 80 18 59 0000 1111 2222 1111; 105 185 60 0312 2222 3333 3230; 123 251 46 1111 2222 2222 3333; 194 43 47 1111 2222 0000 2310; 57 171 48 0000 2222 2222 2222; 95 47 64 3333 2222 3333 3210; 98 49 65 0000 3333 0000 3333; 234 245 66 3333 3333 3121 2222; 228 242 67 2222 3333 3333 3333; 61 30 68 2222 2222 2222 2103; 136 196 69 0000 3102 3333 2222; 14 7 70 0312 1023 3230 1111; 217 236 71 2222 2222 1111 2222; 181 218 72 3333 1230 2222 3210; 134 195 73 3333 3333 1111 1111; 215 235 74 0123 2222 1111 1111; 108 54 75 3130 2222 0032 1111; 51 25 61 2222 1201 1011 2013; 81 40 62 3031 0000 2301 3020; 187 221 63 1111 3333 2222 3333

CA(344; 3, 286, 4), 86 maps:

0 0 0 0000 1111 1111 2222 3333 0132; 70 143 4 2321 0000 0211 3213 1233 3333; 74 226 5 2302 0021 1111 0000 3333 2222; 55 3 6 0310 0132 3333 2222 1111 1111; 203 118 7 2130 3333 1111 2222 0000 0000; 12 109 8 1111 1111 1203 0000 2222 0231; 125 225 9 1111 2222 0013 2222 1111 0212; 252 117 10 0233 3333 2222 2013 1030 0331; 199 27 11 0000 1111 3023 2100 2222 2122; 113 140 12 1012 0231 2222 2133 0320 2222; 129 148 13 0310 0000 3333 0000 1111 2222; 59 110 14 1111 0000 3333 2222 3210 3333; 182 151 15 2000 1310 3333 1111 1003 1111; 240 24 1 3033 3333 0000 2222 2301 2222; 186 250 2 3333 0000 1111 3012 2222 1111; 141 249 3 2222 0000 1302 1111 1312 0222; 11 15 19 3333 1111 2222 3010 0213 3333; 145 11 20 0000 0000 0000 3310 0000 3333; 38 145 21 3333 1032 2222 1302 2222 1111; 4 38 22 2103 1111 2010 1230 0313 0000; 154 4 23 0123 2222 3201 3333 0000 0000; 183 154 24 2222 2222 2331 3333 3333 1111; 34 183 25 1111 0000 0000 3333 1111 0000; 158 34 26 3120 1230 3333 1111 1111 3333; 45 158 27 0123 2222 1312 3130 2311 3010; 149 45 28 3333 2222 1302 3333 3333 3012; 188 149 29 0000 2222 3333 2222 1230 0231; 179 188 30 3333 0000 1111 0310 0321 0120; 184 179 16 0000 0000 2222 3333 0312 1111; 41 184 17 2111 0000 3333 0320 3212 0100; 15 41 18 2222 1111 2222 2222 1111 1111; 100 170 34 2222 3333 1023 2222 0000 3333; 212 144 35 0213 2222 0123 0000 0000 1111; 26 244 36 0000 3333 2010 2222 0000 2222; 94 32 37 0000 2222 0000 0113 2310 1132; 176 58 38 3333 3333 3333 0123 0000 2222; 206 100 39 3213 2222 1111 0231 3333 0000; 68 212 40 2222 3120 0000 3201 0000 1111; 238 26 41 1111 2222 2222 3333 1111 1111; 126 94 42 3333 2222 3012 3210 0000 3333; 138 176 43 3333 0000 1111 3333 3333 1111; 170 206 44 0000 1111 1111 3120 3333 0000; 144 68 45 0000 1111 0000 1111 3210 3333; 244 238 31 0000 3333 0000 0123 2222 1320; 32 126 32 0000 2222 1201 0000 2222 1111; 58 138 33 3333 2222 0000 3333 0000 2222; 18 66 49 3120 0321 1111 0000 3020 2132; 185 208 50 1111 1111 3333 0000 1111 3020; 251 128 51 1111 3333 2222 1111 3333 0000; 43 233 52 0000 1203 1111 1111 3333 0000; 171 146 53 1111 0000 0000 0000 0000 2222; 66 80 54 3333 3333 3333 1111 0000 0000; 208 105 55 2222 1111 3333 1111 3302 1000; 128 123 56 2222 0000 0133 0132 1111 1203; 233 194 57 1111 1230 1111 0000 3333 2031; 146 57 58 2222 3333 3302 0000 0201 0000; 80 18 59 1032 2031 2222 1320 3333 3333; 105 185 60 0000 0000 2222 3333 1203 2130; 123 251 46 2310 1111 0223 1111 2222 2222; 194 43 47 2222 2031 3333 3333 3333 2222; 57 171 48 1111 1203 3333 1111 1111 1010; 95 47 64 3333 3333 1111 3333 2222 0000; 98 49 65 1111 3333 1111 1111 3120 2222; 234 245 66 0012 0000 2222 0000 0000 0210; 228 242 67 1111 3333 0023 2222 0312 1111; 61 30 68 2103 1111 1111 0000 1111 3333; 136 196 69 1231 1203 2222 3212 0003 1321; 14 7 70 3120 1023 3020 3333 2222 1111; 217 236 71 1232 1203 0000 3333 3333 3333; 181 218 72 3333 0212 0000 2222 2222 2222; 134 195 73 2222 1111 2031 3022 3333 0223; 215 235 74 3333 0000 1111 0000 2030 0000; 108 54 75 2130 1111 1303 0000 0000 1311; 51 25 61 2031 2222 3333 1111 2200 2222; 81 40 62 2222 2022 3311 3210 2222 2002; 187 221 63 2222 3333 0100 2222 1111 2100; 247 231 77 3200 3102 2222 3333 1111 0000; 133 239 78 3333 1111 0031 3333 0031 2222; 210 10 79 3333 0123 0000 2222 2222 3333; 211 164 80 2222 1123 3333 1111 2222 1232; 115 166 76 1302 1200 0000 1111 2222 3201; 205 192 82 1111 2230 2013 0000 2310 3333; 159 248 83 0000 1322 2222 2222 1111 3333; 28 163 84 2222 3333 1120 2222 2222 1203; 173 101 85 3333 1111 0000 2130 1111 3032; 227 254 81 1111 0231 2222 1111 1233 3333

## CA(101; 3, 51, 3)

G = Z_5 x Z_5, elements c = c0 + 5 c1, added componentwise. Columns (o, c), o = 0, 1, at position 25 o + c, and a last fixed column. Starters (last digit: fixed column):

x1 = 100210012010112202012202212102010000220210122221100
x2 = 110022010211210121120001000122011201021000002001022

Rows: for each starter x and each i in G the row with entry x(o, c - i) at (o, c) and the starter's last digit in the last column (25 rows), followed by the same 25 rows with symbols 0 and 1 swapped; last, the row of all 2. 2 (25 + 25) + 1 = 101 rows. Both starters are also fixed by c -> (1 + 2t) c in GF(25) = F_5[t]/(t^2 - t - 3), c = c0 + c1 t, an element of order 3. With the two last digits set to 0 and 2 this leaves 36 free entries, and simulated annealing found the starters.

Earlier report: Avila-George, Torres-Jimenez, Carrion and Hernandez, Using Grid Computing for Constructing Ternary Covering Arrays, InTech 2012, doi 10.5772/36019, Table 6(b), report a CA(101; 3, 55, 3) (and 101 rows for 50 columns), which would give 101 rows for 51 columns by deletion. They report verifying their arrays. A later article by three of the authors, with a different annealing method (Math. Probl. Eng. 2012, 897027, Table 2(a)), has 102 rows for 50 columns, and the November 2024 Colbourn tables have 102 rows for 52 columns and 103 for 59. We have not been able to obtain the 55-column array.

## Checks

Each file was checked over all column triples with ca_verify.c and two other programs (numpy counting and bitset intersection). CA(101; 3, 51, 3) was also rebuilt from the two starters in Wolfram Language and checked there.

sha256:
- CA_304_3_276_4.txt: 0da6b1c3358b807e0a966669bab0fb1f015078dbe1b271f54c55d2dc7755a71c
- CA_344_3_286_4.txt: 34f23adbbd9e65083ecde2ffd18074d2ab45d387935ae9b85c05f5371033b164
- CA_101_3_51_3.txt: 239609caaaf5585fd7fb274bc5d0d3336f1e3ac063e2d6c8cc4c2ff852ba5530

## Program

Run in the folder of this file: python3 rebuild.py (save the lines below under that name).

    import re
    t = open("HOW.md").read()
    par = lambda v: bin(v).count("1") & 1
    def four(line):
        E = [e.split() for e in line.split(";")]
        M = [tuple(map(int, e[:3])) for e in E]
        F = [[[int(d) for d in w] for w in e[3:]] for e in E]
        f = {}
        for b in range(len(E)):
            for o in range(len(F[0])):
                q = b
                for g in range(5):
                    f[q, 5 * o + g] = F[b][o]
                    q = M[q][2]
        return [[(par(p & x) + 2 * par(q & x)) ^ c for x in range(256)]
                + [f[b, j][c] for j in range(5 * len(F[0]))]
                for b, (p, q, _) in enumerate(M) for c in (0, 2, 1, 3)]
    A, B = [four(s) for s in t.split("\n") if s.count(";") > 50]
    C = []
    sub = lambda c, i: (c % 5 - i % 5) % 5 + 5 * ((c // 5 - i // 5) % 5)
    for s in re.findall(r"^x[12] = (\d+)$", t, re.M):
        s = [int(d) for d in s]
        R = [[s[25 * o + sub(c, i)] for o in (0, 1) for c in range(25)] + [s[50]] for i in range(25)]
        C += R + [[(1, 0, 2)[a] for a in r] for r in R]
    C.append([2] * 51)
    for name, X in (("CA_304_3_276_4", A), ("CA_344_3_286_4", B), ("CA_101_3_51_3", C)):
        open(name + ".rebuilt.txt", "w").write("".join(" ".join(map(str, r)) + "\n" for r in X))
