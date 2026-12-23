# Strength-six covering arrays over 12 symbols | Lucas Popa

Construction: Bush orthogonal array over GF(13), symbol fusion, row deletion and compatible group packing with displacement moves.
Built from: N/A
Program: Use the deterministic Python 3.10+ recipe below with groups12.txt, groups13.txt, groups14.txt and SHA256SUMS.txt in a fresh directory. Save the code block as rebuild.py and run python rebuild.py. Keep the supplied CA files outside that directory. The recipe checks every output hash. The group lists fix every search decision, so no random seeds are needed for reconstruction.
AI tools used: yes

Lucas Popa directed the work, set the objectives and reproduced an earlier version on Windows. ChatGPT designed and implemented the search and ran the final computations and local verification. The arrays and accompanying reconstruction materials are submitted under CC BY 4.0.

No external starting array was used. Earlier group lists from the same project were refined by moving both members of a pair to separate compatible groups, allowing one displacement per branch. Three passes with seed 994 removed 454, 139 and 48 more rows respectively.

Enumerate coefficient vectors by base-13 integer, constant term first. Evaluate each polynomial at 0 through 12 modulo 13 and append its degree-five coefficient. Keep the first k columns. Map 0 and 1 to zero and subtract one from the other symbols. Omit rows with fewer than six nonzero entries and rows identified in the corresponding group list. Append one row per group in file order, taking the union of compatible nonzero entries and filling unspecified positions with zero.

For each array a standalone C++ checker enumerated every six-column subset and marked the base-12 indices of all observed ordered tuples. All 12^6 indices were present in every subset. A separate Python audit checked identifiers, compatibility and row counts. See verification.txt for local outputs. External verification is requested.

Related method: K. A. Bush, Orthogonal Arrays of Index Unity, https://doi.org/10.1214/aoms/1177729387

```python
"""Reconstruct all three text arrays with Python 3.10+, standard library only."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
def block(offset):
    out=[]
    for i in range(13**3):
        a,b,c=i%13,(i//13)%13,i//169
        values=bytes([((a+b*x+c*x*x)*pow(x,offset,13))%13 for x in range(13)]+[c if offset else 0])
        out.append(int.from_bytes(values,'little'))
    return out
def source():
    lo=block(0)
    table=bytes(max(0,i%13-1) for i in range(256))
    for h,v in enumerate(block(3)):
        for j,u in enumerate(lo):
            yield h*2197+j,(u+v).to_bytes(14,'little').translate(table)
def compute(k,name,expected):
    data=[list(map(int,s.split())) for s in (here/f'groups{k}.txt').read_text().splitlines()]
    which={i:n for n,g in enumerate(data) for i in g}
    if len(which)!=sum(map(len,data)):raise ValueError('Duplicate IDs')
    added=[bytearray(k) for _ in data]
    spelling=[str(i).encode() for i in range(12)]
    sha=hashlib.sha256()
    with (here/name).open('xb') as f:
        def emit(r):
            b=b' '.join(map(spelling.__getitem__,r))+b'\n'
            sha.update(b);f.write(b)
        for i,r in source():
            r=r[:k]
            if i in which:
                dest=added[which[i]]
                for j,v in enumerate(r):
                    if v:
                        if dest[j] not in (0,v):raise ValueError('Conflict')
                        dest[j]=v
            elif r.count(0)<=k-6:emit(r)
        for row in added:emit(row)
    if expected is not None and sha.hexdigest()!=expected:raise ValueError('Hash mismatch')
    print(name,sha.hexdigest(),flush=True)
if __name__=='__main__':
    for s in (here/'SHA256SUMS.txt').read_text().splitlines():
        expected,name=s.split()
        compute(int(name.split('_')[3]),name,expected)
```
