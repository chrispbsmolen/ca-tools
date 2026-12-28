# Works the table builds on

Find the method you used and put its id in the `builds_on` column of your claims, with semicolons between ids. The works are grouped by method and sorted by first author. A work can be under two methods.

If your method is not here, describe it in words in `construction` and ask in your pull request. Most ids are the method, the first letters of the authors' surnames and the year.

This page is made from [references.csv](references.csv) by `tools/references_page.py`.

- [Affine and projective planes](#affine-and-projective-planes)
- [Augmentation, projection and quilting](#augmentation-projection-and-quilting)
- [Binary arrays, direct constructions](#binary-arrays-direct-constructions)
- [Cover starters and groups](#cover-starters-and-groups)
- [Covering perfect hash families](#covering-perfect-hash-families)
- [Cyclotomy](#cyclotomy)
- [Elliptic curves](#elliptic-curves)
- [Exact search, backtracking and SAT](#exact-search-backtracking-and-sat)
- [Fusing symbols](#fusing-symbols)
- [Greedy methods, one row or one column at a time](#greedy-methods-one-row-or-one-column-at-a-time)
- [Linear feedback shift registers](#linear-feedback-shift-registers)
- [Orthogonal arrays and Latin squares](#orthogonal-arrays-and-latin-squares)
- [Post-optimization](#post-optimization)
- [Products, power and tower](#products-power-and-tower)
- [Roux-type, doubling and other recursive constructions](#roux-type-doubling-and-other-recursive-constructions)
- [Simulated annealing, tabu search and other local search](#simulated-annealing-tabu-search-and-other-local-search)
- [Tables, deposits and surveys](#tables-deposits-and-surveys)
- [Lower bounds (not for builds_on)](#lower-bounds-not-for-builds_on)

## Affine and projective planes

| id | work | link |
|---|---|---|
| `polychrome-bai2026` | X. Bai, Covering arrays from line-polychromatic colourings of affine planes, preprint, Zenodo (2026) | [doi](https://doi.org/10.5281/zenodo.23787051) |
| `orthogoval-cijsss2024` | C. J. Colbourn, C. Ingalls, J. Jedwab, M. Saaltink, K. W. Smith and B. Stevens, Sets of mutually orthogoval projective and affine planes, Combin. Theory 4(1) (2024) #8 | [doi](https://doi.org/10.5070/C64163845) |
| `mobius-sms2025` | K. Shokri, L. Moura and B. Stevens, Existence of 3 anti-cocircular truncated Moebius planes and constructions of strength-4 covering arrays, arXiv:2510.13122 (2025; v3, 16 Oct 2026) | [arXiv:2510.13122](https://arxiv.org/abs/2510.13122) |

## Augmentation, projection and quilting

| id | work | link |
|---|---|---|
| `afso-atji2018` | H. Avila-George, J. Torres-Jimenez and I. Izquierdo-Marquez, Improved pairwise test suites for non-prime-power orders, IET Softw. 12 (2018) 215-224 | [doi](https://doi.org/10.1049/iet-sen.2017.0107) |
| `proj-c2008` | C. J. Colbourn, Strength two covering arrays: existence tables and projection, Discrete Math. 308 (2008) 772-786 | [doi](https://doi.org/10.1016/j.disc.2007.07.050) |
| `quilt-c2014` | C. J. Colbourn, Covering arrays, augmentation, and quilting arrays, Discrete Math. Algorithms Appl. 6 (2014) 1450034 | [doi](https://doi.org/10.1142/S1793830914500347) |
| `augment-c2015` | C. J. Colbourn, Augmentation of covering arrays of strength two, Graphs Combin. 31 (2015) 2137-2147 | [doi](https://doi.org/10.1007/s00373-014-1519-9) |

## Binary arrays, direct constructions

| id | work | link |
|---|---|---|
| `cyclic-ck2009` | C. J. Colbourn and G. Keri, Binary covering arrays and existentially closed graphs, in: Coding and Cryptology (IWCC 2009), LNCS 5557 (2009) 22-33 | [doi](https://doi.org/10.1007/978-3-642-01877-0_3) |
| `paley-c2015` | C. J. Colbourn, Suitable permutations, binary covering arrays, and Paley matrices, in: Algebraic Design Theory and Hadamard Matrices, Springer Proc. Math. Stat. 133 (2015) 29-42 | [doi](https://doi.org/10.1007/978-3-319-17729-8_3) |
| `cube-je1989` | K. A. Johnson and R. Entringer, Largest induced subgraphs of the n-cube that contain no 4-cycles, J. Combin. Theory Ser. B 46 (1989) 346-355 | [doi](https://doi.org/10.1016/0095-8956%2889%2990054-3) |
| `binary-k1973` | G. O. H. Katona, Two applications (for search theory and truth functions) of Sperner type theorems, Period. Math. Hungar. 3 (1973) 19-26 | [doi](https://doi.org/10.1007/BF02018457) |
| `binary-ks1973` | D. J. Kleitman and J. Spencer, Families of k-independent sets, Discrete Math. 6 (1973) 255-262 | [doi](https://doi.org/10.1016/0012-365X%2873%2990098-8) |
| `fixedcore-l2026` | P. Lian, Fixed-core binary column extension with one added row, ca-tools submission ca22-3-33-2 (2026) |  |
| `paley-p1933` | R. E. A. C. Paley, On orthogonal matrices, J. Math. Phys. 12 (1933) 311-320 | [doi](https://doi.org/10.1002/sapm1933121311) |
| `codes-s1993` | N. J. A. Sloane, Covering arrays and intersecting codes, J. Combin. Des. 1 (1993) 51-63 | [doi](https://doi.org/10.1002/jcd.3180010106) |
| `orbitfree-s2026` | C. Smolen, Binary covering arrays of strength 3 from the column orbits of a row permutation (programs/orbfree3.c), ca-tools submission smolen-2026-11-t3-orbit-free (2026) |  |
| `invtrace-t2026` | Y. Tao, Translation orbits of inverse-trace rows over GF(32), ca-tools submission tao-2026-12-ca934-7-32-2 (2026) |  |
| `semilinear-t2026` | Y. Tao, Row orbits of the affine semilinear group of GF(32), ca-tools submission tao-2026-12-ca4526-9-32-2 (2026) |  |
| `direct-tiga2015` | J. Torres-Jimenez, I. Izquierdo-Marquez, A. Gonzalez-Gomez and H. Avila-George, A branch and bound algorithm to derive a direct construction for binary covering arrays, in: G. Sidorov and S. N. Galicia-Haro (eds.), MICAI 2015, Part I, LNAI 9413, Springer, 2015, pp. 1-20 | [doi](https://doi.org/10.1007/978-3-319-27060-9_13) |

## Cover starters and groups

| id | work | link |
|---|---|---|
| `ck-cck1999` | M. A. Chateauneuf, C. J. Colbourn and D. L. Kreher, Covering arrays of strength three, Des. Codes Cryptogr. 16 (1999) 235-242 | [doi](https://doi.org/10.1023/A:1008379710317) |
| `product-cmmssy2006` | C. J. Colbourn, S. S. Martirosyan, G. L. Mullen, D. Shasha, G. B. Sherwood and J. L. Yucas, Products of mixed covering arrays of strength two, J. Combin. Des. 14 (2006) 124-138 | [doi](https://doi.org/10.1002/jcd.20065) |
| `psl-g2026` | K. Grey, Improved upper bounds for strength-3 covering arrays over six symbols via mixed short and regular PSL(2, 5) orbits, preprint, Zenodo (2026) | [doi](https://doi.org/10.5281/zenodo.23877721) |
| `hdm-ljy2009` | Y. Li, L. Ji and J. Yin, Covering arrays of strength 3 and 4 from holey difference matrices, Des. Codes Cryptogr. 50 (2009) 339-350 | [doi](https://doi.org/10.1007/s10623-008-9235-1) |
| `starter-lcdst2012` | J. R. Lobb, C. J. Colbourn, P. Danziger, B. Stevens and J. Torres-Jimenez, Cover starters for covering arrays of strength two, Discrete Math. 312 (2012) 943-956 | [doi](https://doi.org/10.1016/j.disc.2011.10.026) |
| `pgl-macc2018` | S. Maity, Y. Akhtar, R. C. Chandrasekharan and C. J. Colbourn, Improved strength four covering arrays with three symbols, Graphs Combin. 34 (2018) 223-239 | [doi](https://doi.org/10.1007/s00373-017-1861-9) |
| `group-ms2005` | K. Meagher and B. Stevens, Group construction of covering arrays, J. Combin. Des. 13 (2005) 70-77 | [doi](https://doi.org/10.1002/jcd.20035) |
| `pgl-s2026` | T. N. Sitjar, New upper bounds for covering arrays of strengths 3 to 6, preprint, Zenodo (2026) | [doi](https://doi.org/10.5281/zenodo.23842218) |
| `dca-y2003` | J. Yin, Constructions of difference covering arrays, J. Combin. Theory Ser. A 104 (2003) 327-339 | [doi](https://doi.org/10.1016/j.jcta.2003.09.005) |

## Covering perfect hash families

| id | work | link |
|---|---|---|
| `singer-cphf-bai2026` | X. Bai, Two-row covering perfect hash families from Singer cycles, and upper bounds for their length, Zenodo (2026), version 2 | [doi](https://doi.org/10.5281/zenodo.24054350) |
| `pcphf-c2026` | A. Canli, New upper bounds for covering array numbers from partly cyclic covering perfect hash families, preprint, Zenodo (2026) | [doi](https://doi.org/10.5281/zenodo.23839216) |
| `cphf-cl2018` | C. J. Colbourn and E. Lanus, Subspace restrictions and affine composition for covering perfect hash families, Art Discrete Appl. Math. 1 (2018) #P2.03 | [doi](https://doi.org/10.26493/2590-9770.1220.3a1) |
| `cphf-cls2018` | C. J. Colbourn, E. Lanus and K. Sarkar, Asymptotic and constructive methods for covering perfect hash families and covering arrays, Des. Codes Cryptogr. 86 (2018) 907-937 | [doi](https://doi.org/10.1007/s10623-017-0369-x) |
| `cphf-itaa2018` | I. Izquierdo-Marquez, J. Torres-Jimenez, B. Acevedo-Juarez and H. Avila-George, A greedy-metaheuristic 3-stage approach to construct covering arrays, Inform. Sci. 460-461 (2018) 172-189 | [doi](https://doi.org/10.1016/j.ins.2018.05.047) |
| `cphf-smc2006` | G. B. Sherwood, S. S. Martirosyan and C. J. Colbourn, Covering arrays of higher strength from permutation vectors, J. Combin. Des. 14 (2006) 202-213 | [doi](https://doi.org/10.1002/jcd.20067) |
| `gbush-sms2026` | K. Shokri, L. Moura and B. Stevens, Covering perfect hash families from a generalization of Bush's orthogonal array construction, arXiv:2612.15106 (2026) | [arXiv:2612.15106](https://arxiv.org/abs/2612.15106) |
| `thesis-s2026` | K. Shokri, Constructing New Families of Covering Arrays Using Finite Geometry and Finite Fields, PhD thesis, University of Ottawa (2026) | [doi](https://doi.org/10.20381/ruor-31663) |
| `cphf-ti2018` | J. Torres-Jimenez and I. Izquierdo-Marquez, A simulated annealing algorithm to construct covering perfect hash families, Math. Probl. Eng. 2018 (2018) 1860673 | [doi](https://doi.org/10.1155/2018/1860673) |
| `epv-ti2018` | J. Torres-Jimenez and I. Izquierdo-Marquez, Covering arrays of strength three from extended permutation vectors, Des. Codes Cryptogr. 86 (2018) 2629-2643 | [doi](https://doi.org/10.1007/s10623-018-0465-6) |
| `cphf-ti2020` | J. Torres-Jimenez and I. Izquierdo-Marquez, Improved covering arrays using covering perfect hash families with groups of restricted entries, Appl. Math. Comput. 369 (2020) 124826 | [doi](https://doi.org/10.1016/j.amc.2019.124826) |
| `cphf-ti2024` | J. Torres-Jimenez and I. Izquierdo-Marquez, New upper bounds for covering arrays of order seven, Mathematics 12 (2024) 1908 | [doi](https://doi.org/10.3390/math12121908) |
| `ipo-wcs2022` | M. Wagner, C. J. Colbourn and D. E. Simos, In-parameter-order strategies for covering perfect hash families, Appl. Math. Comput. 421 (2022) 126952 | [doi](https://doi.org/10.1016/j.amc.2022.126952) |
| `tabu-wc2009` | R. A. Walker II and C. J. Colbourn, Tabu search for covering arrays using permutation vectors, J. Statist. Plann. Inference 139 (2009) 69-80 | [doi](https://doi.org/10.1016/j.jspi.2008.05.020) |

## Cyclotomy

| id | work | link |
|---|---|---|
| `cyclotomy-c2010` | C. J. Colbourn, Covering arrays from cyclotomy, Des. Codes Cryptogr. 55 (2010) 201-219 | [doi](https://doi.org/10.1007/s10623-009-9333-8) |

## Elliptic curves

| id | work | link |
|---|---|---|
| `twoblock-bai2026` | X. Bai, Two-block covering arrays from elliptic curves and curves of genus two, preprint, Zenodo (2026) | [doi](https://doi.org/10.5281/zenodo.24055371) |

## Exact search, backtracking and SAT

| id | work | link |
|---|---|---|
| `sat-hpss2006` | B. Hnich, S. D. Prestwich, E. Selensky and B. M. Smith, Constraint models for the covering test problem, Constraints 11 (2006) 199-219 | [doi](https://doi.org/10.1007/s10601-006-7094-9) |
| `bt-y2007` | J. Yan, A backtracking search tool for constructing combinatorial test suites, Technical Report ISCAS-LCS-07-04, Institute of Software, Chinese Academy of Sciences, Beijing (2007) | report ISCAS-LCS-07-04 |
| `bt-yz2008` | J. Yan and J. Zhang, A backtracking search tool for constructing combinatorial test suites, J. Syst. Softw. 81 (2008) 1681-1693 | [doi](https://doi.org/10.1016/j.jss.2008.02.034) |

## Fusing symbols

| id | work | link |
|---|---|---|
| `fuse-ckrs2010` | C. J. Colbourn, G. Keri, P. P. Rivas Soriano and J.-C. Schlage-Puchta, Covering and radius-covering arrays: constructions and classification, Discrete Appl. Math. 158 (2010) 1158-1180 | [doi](https://doi.org/10.1016/j.dam.2010.03.008) |

## Greedy methods, one row or one column at a time

| id | work | link |
|---|---|---|
| `density-bc2009` | R. C. Bryce and C. J. Colbourn, A density-based greedy algorithm for higher strength covering arrays, Softw. Test. Verif. Reliab. 19 (2009) 37-53 | [doi](https://doi.org/10.1002/stvr.393) |
| `ipogf-fllkk2008` | M. Forbes, J. Lawrence, Y. Lei, R. N. Kacker and D. R. Kuhn, Refining the in-parameter-order strategy for constructing covering arrays, J. Res. Natl. Inst. Stand. Technol. 113 (2008) 287-297 | [doi](https://doi.org/10.6028/jres.113.022) |
| `twostage-sc2019` | K. Sarkar and C. J. Colbourn, Two-stage algorithms for covering array construction, J. Combin. Des. 27 (2019) 475-505 | [doi](https://doi.org/10.1002/jcd.21657) |
| `sipo-wks2021` | M. Wagner, L. Kampel and D. E. Simos, Heuristically enhanced IPO algorithms for covering array generation, in: Combinatorial Algorithms (IWOCA 2021), LNCS 12757 (2021) 571-586 | [doi](https://doi.org/10.1007/978-3-030-79987-8_40) |
| `mipog-yz2011` | M. I. Younis and K. Z. Zamli, MIPOG: an efficient t-way minimization strategy for combinatorial testing, Int. J. Comput. Theory Eng. 3 (2011) 388-397 | [doi](https://doi.org/10.7763/IJCTE.2011.V3.337) |

## Linear feedback shift registers

| id | work | link |
|---|---|---|
| `lfsr-rms2014` | S. Raaphorst, L. Moura and B. Stevens, A construction for strength-3 covering arrays from linear feedback shift register sequences, Des. Codes Cryptogr. 73 (2014) 949-968 | [doi](https://doi.org/10.1007/s10623-013-9835-2) |
| `lfsr-sm2025` | K. Shokri and L. Moura, New families of strength-3 covering arrays using linear feedback shift register sequences, J. Combin. Des. 33 (2025) 156-171 | [doi](https://doi.org/10.1002/jcd.21963) |
| `lfsr-tmps2016` | G. Tzanakis, L. Moura, D. Panario and B. Stevens, Constructing new covering arrays from LFSR sequences over finite fields, Discrete Math. 339 (2016) 1158-1171 | [doi](https://doi.org/10.1016/j.disc.2015.10.040) |

## Orthogonal arrays and Latin squares

| id | work | link |
|---|---|---|
| `mols-acd2007` | R. J. R. Abel, C. J. Colbourn and J. H. Dinitz, Mutually orthogonal Latin squares (MOLS), in: C. J. Colbourn and J. H. Dinitz (eds.), Handbook of Combinatorial Designs, 2nd ed., Chapman and Hall/CRC, 2007, pp. 160-193 | [doi](https://doi.org/10.1201/9781420010541) |
| `mols-a2015` | R. J. R. Abel, Existence of five MOLS of orders 18 and 60, J. Combin. Des. 23 (2015) 135-139 | [doi](https://doi.org/10.1002/jcd.21384) |
| `oa-bose1938` | R. C. Bose, On the application of the properties of Galois fields to the problem of construction of hyper-Graeco-Latin squares, Sankhya 3 (1938) 323-338 |  |
| `oa-bush1952` | K. A. Bush, Orthogonal arrays of index unity, Ann. Math. Statist. 23 (1952) 426-434 | [doi](https://doi.org/10.1214/aoms/1177729387) |
| `oa-hss1999` | A. S. Hedayat, N. J. A. Sloane and J. Stufken, Orthogonal Arrays: Theory and Applications, Springer Series in Statistics, Springer, New York (1999), ISBN 978-0-387-98766-8 | [doi](https://doi.org/10.1007/978-1-4612-1478-6) |
| `oa-jy2010` | L. Ji and J. Yin, Constructions of new orthogonal arrays and covering arrays of strength three, J. Combin. Theory Ser. A 117 (2010) 236-247 | [doi](https://doi.org/10.1016/j.jcta.2009.06.002) |
| `s5-jly2012` | L. Ji, Y. Li and J. Yin, Constructions of covering arrays of strength five, Des. Codes Cryptogr. 62 (2012) 199-208 | [doi](https://doi.org/10.1007/s10623-011-9505-1) |
| `mols-jdm1961` | D. M. Johnson, A. L. Dulmage and N. S. Mendelsohn, Orthomorphisms of groups and orthogonal Latin squares. I, Canad. J. Math. 13 (1961) 356-372 | [doi](https://doi.org/10.4153/CJM-1961-031-7) |
| `mols-p1959` | E. T. Parker, Orthogonal Latin squares, Proc. Natl. Acad. Sci. USA 45 (1959) 859-862 | [doi](https://doi.org/10.1073/pnas.45.6.859) |
| `mols-t2012` | D. T. Todorov, Four mutually orthogonal Latin squares of order 14, J. Combin. Des. 20 (2012) 363-367 | [doi](https://doi.org/10.1002/jcd.21298) |

## Post-optimization

| id | work | link |
|---|---|---|
| `postop-nck2013` | P. Nayeri, C. J. Colbourn and G. Konjevod, Randomized post-optimization of covering arrays, European J. Combin. 34 (2013) 91-103 | [doi](https://doi.org/10.1016/j.ejc.2012.07.017) |
| `postop-tr2017` | J. Torres-Jimenez and A. Rodriguez-Cristerna, Metaheuristic post-optimization of the NIST repository of covering arrays, CAAI Trans. Intell. Technol. 2 (2017) 31-38 | [doi](https://doi.org/10.1016/j.trit.2016.12.006) |

## Products, power and tower

| id | work | link |
|---|---|---|
| `product-cmmssy2006` | C. J. Colbourn, S. S. Martirosyan, G. L. Mullen, D. Shasha, G. B. Sherwood and J. L. Yucas, Products of mixed covering arrays of strength two, J. Combin. Des. 14 (2006) 124-138 | [doi](https://doi.org/10.1002/jcd.20065) |
| `power-ct2010` | C. J. Colbourn and J. Torres-Jimenez, Heterogeneous hash families and covering arrays, in: A. A. Bruen and D. L. Wehlau (eds.), Error-Correcting Codes, Finite Geometries and Cryptography, Contemp. Math. 523, AMS (2010) 3-15 | [doi](https://doi.org/10.1090/conm/523/10309) |
| `power-cz2012` | C. J. Colbourn and J. Zhou, Improving two recursive constructions for covering arrays, J. Stat. Theory Pract. 6 (2012) 30-47 | [doi](https://doi.org/10.1080/15598608.2012.647489) |
| `pca-ct2013` | C. J. Colbourn and J. Torres-Jimenez, Profiles of covering arrays of strength two, J. Algorithms Comput. 44 (2013) 31-60 | [doi](https://doi.org/10.22059/jac.2013.7914) |
| `tower-tikk2015` | J. Torres-Jimenez, I. Izquierdo-Marquez, R. N. Kacker and D. R. Kuhn, Tower of covering arrays, Discrete Appl. Math. 190-191 (2015) 141-146 | [doi](https://doi.org/10.1016/j.dam.2015.03.010) |

## Roux-type, doubling and other recursive constructions

| id | work | link |
|---|---|---|
| `ck-ck2002` | M. Chateauneuf and D. L. Kreher, On the state of strength-three covering arrays, J. Combin. Des. 10 (2002) 217-238 | [doi](https://doi.org/10.1002/jcd.10002) |
| `roux-cmtw2006` | C. J. Colbourn, S. S. Martirosyan, Tran Van Trung and R. A. Walker II, Roux-type constructions for covering arrays of strengths three and four, Des. Codes Cryptogr. 41 (2006) 33-57 | [doi](https://doi.org/10.1007/s10623-006-0020-8) |
| `recur-mtvt2004` | S. Martirosyan and Tran Van Trung, On t-covering arrays, Des. Codes Cryptogr. 32 (2004) 323-339 | [doi](https://doi.org/10.1023/B:DESI.0000029232.40302.6d) |
| `recur-mc2005` | S. S. Martirosyan and C. J. Colbourn, Recursive constructions of covering arrays, Bayreuth. Math. Schr. 74 (2005) 266-275 |  |

## Simulated annealing, tabu search and other local search

| id | work | link |
|---|---|---|
| `sa-ath2012` | H. Avila-George, J. Torres-Jimenez and V. Hernandez, New bounds for ternary covering arrays using a parallel simulated annealing, Math. Probl. Eng. 2012 (2012) 897027 | [doi](https://doi.org/10.1155/2012/897027) |
| `sa-ccl2003` | M. B. Cohen, C. J. Colbourn and A. C. H. Ling, Augmenting simulated annealing to build interaction test suites, Proc. 14th Int. Symp. Software Reliability Engineering (ISSRE 2003) 394-405 | [doi](https://doi.org/10.1109/ISSRE.2003.1251061) |
| `sa-cgmc2003` | M. B. Cohen, P. B. Gibbons, W. B. Mugridge and C. J. Colbourn, Constructing test suites for interaction testing, Proc. 25th Int. Conf. Software Engineering (ICSE 2003) 38-48 | [doi](https://doi.org/10.1109/ICSE.2003.1201186) |
| `sa-ccl2008` | M. B. Cohen, C. J. Colbourn and A. C. H. Ling, Constructing strength three covering arrays with augmented annealing, Discrete Math. 308 (2008) 2709-2722 | [doi](https://doi.org/10.1016/j.disc.2006.06.036) |
| `excursion-g2026` | K. Grey, An explicit covering array CA(411; 3, 11, 6) via excursion-capped tabu search, preprint, Zenodo (2026) | [doi](https://doi.org/10.5281/zenodo.24096230) |
| `search-l2026` | A. LaVerdi, covering-array-search, GitHub repository github.com/alexanderlvdi/covering-array-search (2026) |  |
| `tabu-n2004` | K. J. Nurmela, Upper bounds for covering arrays by tabu search, Discrete Appl. Math. 138 (2004) 143-152 | [doi](https://doi.org/10.1016/S0166-218X%2803%2900291-9) |
| `sa-tr2012` | J. Torres-Jimenez and E. Rodriguez-Tello, New bounds for binary covering arrays using simulated annealing, Inform. Sci. 185 (2012) 137-152 | [doi](https://doi.org/10.1016/j.ins.2011.09.020) |
| `sa-tai2017` | J. Torres-Jimenez, H. Avila-George and I. Izquierdo-Marquez, A two-stage algorithm for combinatorial testing, Optim. Lett. 11 (2017) 457-469 | [doi](https://doi.org/10.1007/s11590-016-1012-x) |
| `sbst-tia2018` | J. Torres-Jimenez, I. Izquierdo-Marquez and H. Avila-George, Search-based software engineering for constructing covering arrays, IET Softw. 12 (2018) 324-332 | [doi](https://doi.org/10.1049/iet-sen.2018.5141) |
| `caex-tjaa2021` | J. Torres-Jimenez, B. Acevedo-Juarez and H. Avila-George, Covering array EXtender, Appl. Math. Comput. 402 (2021) 126122 | [doi](https://doi.org/10.1016/j.amc.2021.126122) |
| `tabu-wc2009` | R. A. Walker II and C. J. Colbourn, Tabu search for covering arrays using permutation vectors, J. Statist. Plann. Inference 139 (2009) 69-80 | [doi](https://doi.org/10.1016/j.jspi.2008.05.020) |
| `tabu-z2006` | L. Zekaoui, Mixed covering arrays on graphs and tabu search algorithms, M.Sc. thesis, University of Ottawa (2006), http://hdl.handle.net/10393/27433 | [doi](https://doi.org/10.20381/ruor-12082) |

## Tables, deposits and surveys

| id | work | link |
|---|---|---|
| `deposit-bai2026` | X. Bai, Covering arrays: verified improvements to the ca-tools table (data, certificates, verification code, Lean sources), Zenodo, version 1.0 (2026) | [doi](https://doi.org/10.5281/zenodo.23787055) |
| `web-colbourn` | C. J. Colbourn, Covering array tables for t=2,3,4,5,6, https://www.public.asu.edu/~ccolbou/src/tabby/catable.html (accessed Nov 2024) |  |
| `survey-c2004` | C. J. Colbourn, Combinatorial aspects of covering arrays, Le Matematiche (Catania) 59 (2004) 125-172 |  |
| `web-tj` | J. Torres-Jimenez, Covering arrays repository, formerly at https://www.tamps.cinvestav.mx/~oc/ (no longer online) |  |

## Lower bounds (not for builds_on)

| id | work | link |
|---|---|---|
| `lb-cko2012` | S. Choi, H. K. Kim and D. Y. Oh, Structures and lower bounds for binary covering arrays, Discrete Math. 312 (2012) 2958-2968, arXiv:1111.0587 | [doi](https://doi.org/10.1016/j.disc.2012.06.013) |
| `lb-daszko2026` | P. Daszko, Breaking the v^2 + v/sqrt(2) barrier: machine-checked strength-2 covering array lower bounds up to v(v + 1), preprint, Zenodo, 2026 | [doi](https://doi.org/10.5281/zenodo.25576515) |
| `lb-hk2025` | I. Hiess and L. Kampel, Determining covering array numbers via balanced covering arrays, Discrete Math. 350 (2027) 115553, arXiv:2510.17596 | [doi](https://doi.org/10.1016/j.disc.2026.115553) |
| `lb-it2019` | I. Izquierdo-Marquez and J. Torres-Jimenez, New covering array numbers, Appl. Math. Comput. 353 (2019) 134-146, arXiv:1711.10040 | [doi](https://doi.org/10.1016/j.amc.2019.01.069) |
| `lb-khks2023` | L. Kampel, I. Hiess, I. S. Kotsireas and D. E. Simos, Balanced covering arrays: a classification of covering arrays and packing arrays via exact methods, J. Combin. Des. 31 (2023) 205-261, data https://srd.sba-research.org/data/balca | [doi](https://doi.org/10.1002/jcd.21876) |
| `lb-kmnnos2020` | J. I. Kokkala, K. Meagher, R. Naserasr, K. J. Nurmela, P. R. J. Östergård and B. Stevens, On the structure of small strength-2 covering arrays, J. Combin. Des. 28 (2020) 5-24, arXiv:1901.03594 | [doi](https://doi.org/10.1002/jcd.21671) |
| `lb-kp1975` | S. Kounias and C. I. Petros, Orthogonal arrays of strength three and four with index unity, Sankhya Ser. B 37 (1975) 228-240 |  |
| `lb-lkklf2011` | J. Lawrence, R. N. Kacker, Y. Lei, D. R. Kuhn and M. Forbes, A survey of binary covering arrays, Electron. J. Combin. 18 (2011) P84 | [doi](https://doi.org/10.37236/571) |
| `lb-nelson2026` | C. Nelson, Nine columns on seven symbols need at least 55 rows: CAN(2,9,7) >= 55, preprint, Zenodo, 2026 | [doi](https://doi.org/10.5281/zenodo.25343103) |
| `lb-pt1989` | S. Poljak and Z. Tuza, On the maximum number of qualitatively independent partitions, J. Combin. Theory Ser. A 51 (1989) 111-116 | [doi](https://doi.org/10.1016/0097-3165%2889%2990081-2) |
| `lb-smm1998` | B. Stevens, L. Moura and E. Mendelsohn, Lower bounds for transversal covers, Des. Codes Cryptogr. 15 (1998) 279-299 | [doi](https://doi.org/10.1023/A:1008329410829) |
| `lb-tao2026` | Y. Tao, The exact value of CAN(3,28,2) and a lower bound for CAN(7,32,2), preprint, Zenodo, 2026 | [doi](https://doi.org/10.5281/zenodo.25047109) |
