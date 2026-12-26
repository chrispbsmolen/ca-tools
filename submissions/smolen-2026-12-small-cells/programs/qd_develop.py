#!/usr/bin/env python3
# Develop a covering quasi-difference matrix (file written by qdcov2) into a covering array of strength 2.
# Rows: for every column c of the matrix and every group element h: (d[i][c] + h for i in rows), fixed symbols stay; then the rows that
# cover the pairs of fixed symbols (one all-fixed row for one fixed symbol; a 6-row binary array for two).
# Symbols: group elements 0..g-1 (mixed radix index), fixed symbol x = g + x.
# usage: qd_develop.py MATRIX OUT
import sys
lines=open(sys.argv[1]).read().split('\n')
hdr=lines[0].split(); ords=[int(x) for x in hdr[2].split(',')]; ninf=int(hdr[4])
D=[[int(x) for x in l.split()] for l in lines[1:] if l.strip()]
g=1
for o in ords: g*=o
def add(x,y):
    r=0; mul=1
    for o in ords:
        r+=((x%o+y%o)%o)*mul; mul*=o; x//=o; y//=o
    return r
k=len(D); m=len(D[0]); rows=[]
for c in range(m):
    for h in range(g):
        rows.append([g+(-D[i][c]-1) if D[i][c]<0 else add(D[i][c],h) for i in range(k)])
if ninf==1: rows.append([g]*k)
elif ninf==2:
    # CA(6;2,k,2) for k <= 10: columns = the 3-subsets of {0..5} that contain 0
    import itertools
    subs=[set((0,)+p) for p in itertools.combinations(range(1,6),2)]
    assert k<=10
    for r in range(6): rows.append([g+(1 if r in subs[i] else 0) for i in range(k)])
elif ninf>2: raise SystemExit("no hole array for more than 2 fixed symbols")
open(sys.argv[2],'w').write(''.join(' '.join(map(str,r))+'\n' for r in rows))
print("wrote",sys.argv[2],len(rows),"rows",k,"columns",g+ninf,"symbols")
