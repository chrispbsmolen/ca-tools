# How these arrays were built

Built from: The three 3-level arrays are built from starters found by RuffledZest 
(as documented in the json files in RuffledZest's GitHub repo), see also below

The 22 and 24 level arrays are built from a prime q and PSL(2,q).

Construction:  

* CA(45; 3,14,3) was obtained from the starter 01120200221010 with 
  adding constant rows at the top. 
  The array matches the table size and was obtained by RuffledZest
  earlier than the array in the table.
* CA(51; 3,16,3) was obtained from the starter 0121101110200100 
  with adding constant rows at the top.
  The array matches the table size and was obtained by RuffledZest
  earlier than the array in the table.
* CA(66; 3,22,3) was obtained from the starter 0112010211012210100000
  without adding any rows, but with subsequent application of 
  `maxconstant`. There is currently no array in the table for this cited size.
  
The two large arrays were built by the PSL(2,q)-based construction reported 
by Jayden Ling, with primes 43 and 47, which are still in 
scope for the table with $v=22$ and $v=24$, respectively. 

Program: The arrays were created by the following R code:

groupshift(3,14,3)

groupshift(3,16,3)

maxconstant(groupshift(3,22,3))

jlCA(3,44,22)

jlCA(3,48,24)

AI tools used: yes (by both RuffledZest and Jayden Ling)
