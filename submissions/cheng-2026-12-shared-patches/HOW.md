# Strength-three covering arrays from ordered designs with shared repair rows

Construction: Cohen, Colbourn and Ling ordered design with binary patches, adapted to incomplete binary patterns and repair rows shared across several symbol pairs. The small binary matrices were found by single-cell tabu search.

Built from: none. The ordered design is generated algebraically. All binary ingredients were found from scratch and are printed below.

Program: Use the deterministic recipe below and the listed binary matrices in their given order. The recipe reconstructs the exact files without rerunning the search.

AI tools used: yes

## Why sharing works

For each set of three columns the ordered design supplies every ordered triple of distinct symbols. For triples with two distinct symbols, a common approach is to insert a binary covering array for every unordered symbol pair. Here the binary matrices deliberately leave some of those patterns uncovered. We permute the columns independently for each pair so the remaining patterns occur in a small set of additional rows. Each such row serves several pairs. Triples with all three symbols equal are checked directly for every symbol and every set of three columns. All are present in the patches and shared rows.

The ordered-design approach follows M. B. Cohen, C. J. Colbourn and A. C. H. Ling (2003, 2008), DOI 10.1109/ISSRE.2003.1251061 and 10.1016/j.disc.2006.06.036. The use of tabu search for covering arrays follows K. J. Nurmela (2004), DOI 10.1016/S0166-218X(03)00291-9. The explicit partial matrices and their placement rules below specify the changes to the construction.

| k | v | Ordered | Pair rows | Shared rows | N |
|---:|---:|---:|---:|---:|---:|
| 12 | 14 | 2184 | 1095 | 44 | 3323 |
| 13 | 14 | 2184 | 1202 | 54 | 3440 |
| 14 | 14 | 2184 | 1287 | 52 | 3523 |
| 12 | 20 | 6840 | 2280 | 95 | 9215 |
| 13 | 20 | 6840 | 2500 | 120 | 9460 |
| 14 | 20 | 6840 | 2676 | 116 | 9632 |
| 15 | 20 | 6840 | 2850 | 38 | 9728 |

## Ordering and common rules

Use zero-based indices throughout. All loops, pairs, triples and Cartesian products run in lexicographic order unless another order is specified. Concatenate the ordered design, then the pair rows sorted by the unordered pair (u,w) with u < w, then the shared rows in construction order. Each file uses decimal symbols separated by one space with a newline after each row.

Set q = v - 1, either 13 or 19. Work modulo q and label infinity by q. Evaluate each transformation on columns 0 through k - 1, treating column q as infinity. First use a*z + b for a = 1 through q - 1 and b = 0 through q - 1, fixing infinity. Then use (a*z + b)/(z + d) for a,b,d in 0 through q - 1 with a*d != b modulo q. A zero denominator gives infinity, and infinity maps to a. These are exactly the elements of PGL(2,q), which acts sharply transitively on ordered triples of distinct projective points.

The instructions below assign each unordered pair an ordered alphabet (symbol for 0, symbol for 1), a binary matrix and a partial map from its input columns to output columns. For a partial map list the unused input and output indices separately in increasing order. Rotate the unused OUTPUT list to the left by (w*(w-1)/2 + u) modulo its length. Match the unused inputs to that rotated list in order. This completes the permutation. An explicitly unpermuted matrix keeps its original column order. Substitute the assigned symbols in each binary row. A dot in a pattern below denotes an unrestricted position in a shared row.

## Twelve columns

For v = 14 take centres a from 0 through 10. The ordered neighbour list is a+1 through a+5 modulo 11, followed by 11,12,13. Use r = 4 rows and multiplicity m = 2. For v = 20 take centres a from 0 through 18 with neighbours a+1 through a+9 modulo 19, followed by 19. Use r = 5 and m = 1.

At each centre start with r rows filled with a. Enumerate the pairs of row indices in order, giving them ranks from 0. Match the neighbours b, in order, to (T,h) where T runs over three-element sets of row indices and h runs from 0 to m-1 inside that loop. For each j in T set the entry of row j at column

    c(j) = (m * rank(T minus {j}) + h + a) mod 12

to b. Append these r shared rows together after all neighbours at a are processed. Use B12 with alphabet (b,a) and map input columns (1,3,4) to c(j) for the three j in increasing order. Its only missing nonconstant patterns are the three placements of one 0 amid two 1s on those columns. The three shared rows indexed by T supply precisely those placements. For the remaining pairs use F12 with (u,w) unpermuted.

## Thirteen columns

Split the first 4g symbols into consecutive groups of four with g = floor(v/4). For group A of index i, visit the next floor(g/2) groups in circular order. When v = 14 visit the additional group (12,13) last at every i. Split each visited group into consecutive pairs (x,y). Each A and (x,y) requires six shared rows for eight pairs.

For r = 0,1,2,3 let P(r) be (2r,2r+1). The first shared row has A[r] in P(r) and x in the final five columns. The second has A[r] in P((r+1) mod 4) and y in the final five. Next, for each r in order, write a row initially filled with a = A[r]. Put x at the four positions X = P(r) followed by (8,9). Put y at Y = P((r+1) mod 4) followed by (11,12).

For each of (b,V) = (x,X) and (y,Y), use B13 with alphabet (a,b). Map (7,8,10,9,11) to (10,V[2],V[3],V[0],V[1]) and (0,1,2,12) to the four positions holding a in this last row other than 10, in increasing order. The two partial patterns `.......11010.` and `000....011110` cover all eleven missing nonconstant interactions of B13. They are supplied respectively by the shared row ending in five copies of b and the shared row for a.

For every remaining pair (u,w) within a group, use F13 with alphabet (u,w). Scan the shared rows in order for the first containing u at least twice and w at least once. Map (0,3,12) to the first two positions of u and the first position of w, respectively. This supplies F13's single missing nonconstant pattern.

## Fourteen columns

For v = 14 use the 13 blocks i + (0,1,3,9) modulo 13 in that order. For v = 20 take the 25 blocks B[i] = 5i + ((a+i*b) mod 5) for i = 0,1,2,3, ordered by a,b from 0 to 4. Append the four blocks (5i,5i+1,5i+2,5i+3) for i = 0,1,2,3.

For each ordered block B append four shared rows indexed by r = 0,1,2,3. Concatenate four copies each of B[r XOR c] for c = 0,1,2, then two copies of B[r XOR 3]. For a pair of indices i < j in B find the unique 0 <= h < l <= 2 with h XOR l = i XOR j. Use B14 with alphabet (B[i],B[j]). Map (5,6,8,12) in order onto the four positions starting at 4h, and (3,4,9,13) onto the four starting at 4l. Rows indexed by i XOR h and j XOR h supply the two complementary patterns `...1100.01..01` and `...0011.10..10`. Together they repair B14's eight missing nonconstant interactions. Unassigned pairs use F14 with (u,w) unpermuted.

## Fifteen columns

Use the v = 20 centres and neighbours of the twelve-column case. Split each neighbour list into two consecutive groups of five. For each such group G append one shared row consisting of five copies of a followed by G twice, rotated to the right by a positions. For b = G[i] use B15 with alphabet (b,a). Map (7,2,5,9,12,4,13) to (0,1,2,3,4,5+i,10+i) with a added to each destination modulo 15. This gives the pattern `..1.01.1.1..10.` which supplies all three missing nonconstant interactions.

## Binary matrices

### B12

```
010001010100
101010111100
001101101101
110000001001
000011111011
101101011010
011110010001
100100110111
110111100000
101011000111
011000100010
010110001110
```

### B13

```
1101001101010
1110000010011
0111110001010
0100010100111
1111111100001
0010011111000
0011001000111
1000111001011
1110000001101
1001010010100
0001100111001
1010100100110
0100101010100
```

### B14

```
10010001110011
11000101001101
10011110001010
10100011011100
11101100010110
01010111110000
11101001101000
11110010100101
00011100111100
00100100111011
00111111000001
01001010011011
00001011100111
01110001001110
```

### B15

```
011010001110001
110001001011100
001100100011101
010010110101100
000111111010000
110110010011011
101000110110010
101011010000101
011100011000110
000111000110110
011011100001010
101110001101000
000001011101011
110101100100001
100000101000111
```

### F12

```
000000100010
110110101000
111111011101
100000001111
001100111100
011010100101
101010010010
101101100001
110001110100
000011111001
000111000110
010100010011
011001001010
```

### F13

```
0101000110111
1011010001011
0011111100001
0000110111110
1100110100001
0101111011101
1011100000100
1001011110000
0110000111000
0110011000110
0101101101010
1100000011010
1000001101101
1010101010011
```

### F14

```
10111000110001
01010001110110
00110111000101
11111100011100
01001110010011
10000101011111
10101011000110
11100101100011
00100010111111
01100011011000
11010010001011
10011111111000
01001001101101
11000110100100
00111100101010
```
