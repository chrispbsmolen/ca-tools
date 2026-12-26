# How this array was built

Construction: column replacement with six blocks from the Paley matrix of order 11 and a 2-frameproof code of 1936
words over Z11, made of the Bush orthogonal array OA(1331; 3, 5, 11) with a label coordinate and five classes of
polynomials of degree 4.

CA(66; 3, 1936, 2).

1. The block. P is the 11 x 11 matrix with a 1 in row i and column a when i - a is a nonzero square mod 11, and a 0
   otherwise. It is the Paley matrix of order 11. Every three distinct columns of P show the six non-constant
   triples and 000, and every two distinct columns show 00, 01, 10 and 11. So every three distinct columns of the
   complement of P show the six non-constant triples and 111. programs/build.c tests this.

2. The array. A column is a word (w0, w1, w2, w3, w4, w5) over Z11. The 66 rows are six blocks of 11 rows. Block j
   holds column wj of P for j = 0, 1, 2 and column wj of the complement of P for j = 3, 4, 5.

3. The condition. A set of words gives a covering array of strength 3 if and only if no word agrees, coordinate by
   coordinate, with one of two other words in each coordinate. This is the condition of a 2-frameproof code
   (Blackburn, SIAM J. Discrete Math. 16 (2003) 499-510), also called a separating hash family of type {1,2}. The
   construction is the column replacement of Colbourn and Torres-Jimenez (2010) and Colbourn and Zhou (2012).

4. The code. A word is (label, h(0), h(1), h(2), h(4), h(7)), where h is a polynomial of degree at most 4 over
   GF(11). Call the coefficients of X^2, X^3 and X^4 of h its class (c2, c3, c4). A class has 121 polynomials, one
   for each choice of the other two coefficients, and all of them carry the same label. The code has 16 classes.

   | label | classes (c2, c3, c4) |
   |---|---|
   | 0 | (0,0,0) (1,0,0) (2,0,0) (4,0,0) (5,0,0) (7,0,0) |
   | 1 to 5 | (3,0,0) (6,0,0) (8,0,0) (9,0,0) (10,0,0) |
   | 6 to 10 | (1,2,1) (4,6,3) (0,8,4) (7,10,5) (2,7,9) |

   The eleven classes (c2, 0, 0) are all the polynomials of degree at most 2, that is the Bush orthogonal array
   OA(1331; 3, 5, 11) with a label in front. The other five classes have degree 4 and add 605 words.

5. How the classes were found. Two words of one class agree in at most one of the five values. Words of two
   classes can agree at three given points only when the difference d of the classes satisfies
   d2 + e1 d3 + (e1^2 - e2) d4 = 0, with e1 the sum of the three points and e2 the sum of their pairwise products.
   They can agree at four given points only when d is a multiple of (e2, -e1, 1) for those four points.
   programs/search.c looks for classes that share label 0 and differ from every other class by a d on none of the
   ten planes, and for classes with a label of their own that differ from each other by no such multiple. The
   search is exhaustive, with no random numbers, and the largest family it finds for the points 0, 1, 2, 4, 7 has
   16 classes.

6. The checks. programs/build.c tests the 1936 words directly. They are distinct and no word agrees with one of two
   others in every coordinate, so the array does not rest on the two rules of step 5. The array was checked exactly
   with ca_verify on all 1,207,512,240 sets of three columns, and again by a bit mask count in programs/build.c.

Built from: nothing, no input array. The block is written down from the squares mod 11. No array of Torres-Jimenez
is an ingredient or start.

Program: programs/recipe.sh compiles programs/search.c and programs/build.c, runs the search for the points
0, 1, 2, 4, 7, writes the words and the array and prints the hashes. It is deterministic. A complete run from
scratch reproduced the array exactly (programs/recipe_log.txt). Needs a C compiler.

AI tools used: yes
