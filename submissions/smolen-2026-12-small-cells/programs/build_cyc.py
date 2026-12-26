#!/usr/bin/env python3
# Build a covering array from one cyclic starter: rows = 3 constant rows, then for c in Z_v and shift i the row (s[(j+i) mod k] + c) mod v.
# usage: build_cyc.py STARTER v OUT
import sys
s=[int(ch) for ch in sys.argv[1]]; v=int(sys.argv[2]); out=sys.argv[3]; k=len(s)
rows=[[c]*k for c in range(v)]
for c in range(v):
    for i in range(k):
        rows.append([(s[(j+i)%k]+c)%v for j in range(k)])
open(out,'w').write(''.join(' '.join(map(str,r))+'\n' for r in rows))
print("wrote",out,len(rows),"rows",k,"columns")
