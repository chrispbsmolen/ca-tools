#!/usr/bin/env python3
# Chateauneuf-Kreher doubling (2002): from A = CA(N3;3,k,v) and B = CA(N2;2,k,v) build CA(N3+(v-1)N2;3,2k,v):
# rows [A | A], then for i = 1..v-1 the rows [B | B+i mod v].
# usage: ck_double.py A.txt B.txt k v OUT   (the first k columns of each input are used)
import sys
A=[[int(x) for x in l.split()] for l in open(sys.argv[1]) if l.strip()]
B=[[int(x) for x in l.split()] for l in open(sys.argv[2]) if l.strip()]
k=int(sys.argv[3]); v=int(sys.argv[4]); out=sys.argv[5]
A=[r[:k] for r in A]; B=[r[:k] for r in B]
rows=[r+r for r in A]
for i in range(1,v):
    rows+=[r+[(x+i)%v for x in r] for r in B]
open(out,'w').write(''.join(' '.join(map(str,r))+'\n' for r in rows))
print("wrote",out,len(rows),"rows",2*k,"columns")
