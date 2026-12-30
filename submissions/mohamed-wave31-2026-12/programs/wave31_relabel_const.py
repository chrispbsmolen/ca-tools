import os, glob

SEED_DIR = r'c:\Users\anon\AntiGravity\WORLD\wave31_seeds'
OUT_DIR = r'c:\Users\anon\AntiGravity\WORLD\wave31_relabel'
os.makedirs(OUT_DIR, exist_ok=True)

def find_disjoint_clique(rows, v):
    N = len(rows)
    q = len(rows[0])
    # Build adjacency bitmask: row i and j are disjoint iff rows[i][c] != rows[j][c] for all c
    # Fast check: for each col c and val s, bitmask of rows having rows[r][c] == s
    col_val = [[0] * v for _ in range(q)]
    for i, r in enumerate(rows):
        bit = 1 << i
        for c, val in enumerate(r):
            col_val[c][val] |= bit
    all_mask = (1 << N) - 1
    adj = [0] * N
    for i, r in enumerate(rows):
        bad = 0
        for c, val in enumerate(r):
            bad |= col_val[c][val]
        adj[i] = all_mask ^ bad

    best = []
    # Quick exact backtracking for clique up to size v
    def dfs(clique, cand):
        nonlocal best
        if len(clique) > len(best):
            best = list(clique)
            if len(best) == v:
                return True
        if len(clique) + cand.bit_count() <= len(best):
            return False
        m = cand
        while m:
            lsb = m & -m
            u = lsb.bit_length() - 1
            m ^= lsb
            if dfs(clique + [u], cand & adj[u]):
                return True
            cand ^= lsb
        return False

    # Try vertices with highest degree first (limit search if N huge)
    order = sorted(range(N), key=lambda i: -adj[i].bit_count())
    for idx in order[:min(N, 200)]:
        if len(best) == v:
            break
        if adj[idx].bit_count() + 1 <= len(best):
            continue
        if dfs([idx], adj[idx]):
            break
    return best

for path in sorted(glob.glob(os.path.join(SEED_DIR, 'seed_*.txt'))):
    fn = os.path.basename(path)
    # Infer v from filename ..._<v>.txt
    v = int(fn.rsplit('_', 1)[1].split('.')[0])
    rows = [list(map(int, ln.split())) for ln in open(path, encoding='utf-8') if ln.strip()]
    N, q = len(rows), len(rows[0])
    # Count already-constant rows
    already = sum(1 for r in rows if len(set(r)) == 1)
    clique = find_disjoint_clique(rows, v)
    d = len(clique)
    print(f"{fn:36s} N={N:4d} q={q:3d} v={v} | alreadyConst={already} -> disjointClique={d}")
    if d > already:
        # Relabel each column so clique[0..d-1] become 0..d-1
        out_rows = [[0] * q for _ in range(N)]
        for c in range(q):
            mp = {}
            for idx, r_i in enumerate(clique):
                mp[rows[r_i][c]] = idx
            nxt = d
            for s in range(v):
                if s not in mp:
                    mp[s] = nxt
                    nxt += 1
            for r_i in range(N):
                out_rows[r_i][c] = mp[rows[r_i][c]]
        # Save full relabeled AND dropped (N-d)
        p_full = os.path.join(OUT_DIR, 'rel_' + fn)
        with open(p_full, 'w', encoding='utf-8', newline='\n') as f:
            for r in out_rows:
                f.write(' '.join(map(str, r)) + '\n')
        p_drop = os.path.join(OUT_DIR, 'drop_' + fn)
        drop_set = set(clique)
        with open(p_drop, 'w', encoding='utf-8', newline='\n') as f:
            for i, r in enumerate(out_rows):
                if i not in drop_set:
                    f.write(' '.join(map(str, r)) + '\n')
        print(f"   -> SAVED relabeled ({N} rows) & dropped ({N-d} rows)!")
