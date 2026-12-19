"""Independent, exhaustive covering-array checker (stdlib only)."""
import argparse, itertools, hashlib, json
from pathlib import Path

def read_array(path):
    rows = [[int(x) for x in line.replace(",", " ").split()] for line in Path(path).read_text().splitlines() if line.strip()]
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("empty or ragged matrix")
    return rows

def check(rows, v, t=2):
    if not rows or not rows[0] or any(len(row)!=len(rows[0]) for row in rows):
        raise ValueError("empty or ragged matrix")
    n,k=len(rows),len(rows[0])
    if not 2<=t<=k or v<2 or any(not isinstance(x,int) or not 0<=x<v for row in rows for x in row):
        raise ValueError("invalid strength, symbols, or matrix dimensions")
    patterns=set(itertools.product(range(v),repeat=t))
    missing=0
    examples=[]
    for cols in itertools.combinations(range(k),t):
        found={tuple(row[c] for c in cols) for row in rows}
        gaps=patterns-found
        missing+=len(gaps)
        if gaps and len(examples)<5:
            examples.append({"columns":cols,"missing":sorted(gaps)})
    return {"N":n,"t":t,"k":k,"v":v,"requirements":len(list(itertools.combinations(range(k),t)))*v**t,"missing":missing,"verified":missing==0,"examples":examples}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path); p.add_argument("v",type=int); p.add_argument("--strength",type=int,default=2)
    a=p.parse_args()
    try:
        result=check(read_array(a.file),a.v,a.strength)
        result["sha256"]=hashlib.sha256(a.file.read_bytes()).hexdigest()
        print(json.dumps(result,indent=2))
        return int(not result["verified"])
    except (ValueError,OSError) as e:
        print(e);return 2
if __name__=="__main__":raise SystemExit(main())
