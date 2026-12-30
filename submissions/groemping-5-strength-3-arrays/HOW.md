# How these arrays were built

Built from: The 3-level array is built from a starter found by RuffledZest 
(as documented in a json file in RuffledZest's GitHub repo), see also below
Two further such arrays were built by RuffledZest before the arrays that are 
meanwhile in the tables were built (CA(45;3,14,3) and CA(51;3,16,3)).

The 22 and 24 level arrays are built from a prime q and PSL(2,q).

Construction:  

CA(66; 3,22,3) was obtained from the starter 0112010211012210100000
  without adding any rows, but with subsequent application of 
  `maxconstant`. There is currently no array in the table for this cited size.
  
The two large arrays were built by the PSL(2,q)-based construction reported 
by Jayden Ling, with primes 43 and 47, which are still in 
scope for the table with $v=22$ and $v=24$, respectively. 

Program: The arrays were created by the following R code:

maxconstant(groupshift(3,22,3))

jlCA(3,44,22)

jlCA(3,48,24)

The two large arrays are given here as construction certificates and not as files. The table builds
each one from its prime (43 and 47) and checks it exactly (`pslpair-1` in `tools/CONSTRUCTION_CERT.md`).
The rebuilt arrays are the ones Ulrike Grömping submitted in pull request #417, row for row. The
certificates were prepared by Christopher Smolen.

AI tools used: yes (by both RuffledZest and Jayden Ling)
