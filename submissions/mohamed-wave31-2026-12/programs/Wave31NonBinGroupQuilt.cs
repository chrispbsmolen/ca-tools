using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;

// Wave31NonBinGroupQuilt.cs - Non-Binary Generalized Permutation-Group Short-Orbit WSC Solver (C# 5 / .NET 4.x)
// Solves tau-stratified quilting arrays QA(N; t, q, v, tau >= tauMin) over G = G_col x H_sym (any G_col <= S_q, H_sym <= S_v):
//   1. Builds G_col from either "agl:<multDiv>" (over GF(q)) or a column-permutation generator file (.grp),
//      and H_sym from "id", "cyc" (Z_v), "dih" (D_v), "alt" (A_v), or "sym" (S_v).
//   2. Partitions all (t-subset, needed tuple) pairs into exact G-orbits (using Stab_{G_col}(rep) x H_sym).
//   3. Discovers short row orbits via non-binary constraint union-find over cyclic & 2-generator subgroups of G,
//      plus balanced free orbits, deduplicated by canonical row key.
//   4. Runs multi-start ratio-greedy + fast incremental-wgain PAWS-weighted Weighted Set Cover Local Search (WSC-LS).
//   5. Independently verifies ALL C(q, t) t-subsets exhaustively from scratch before saving.
class Wave31NonBinGroupQuilt
{
    struct GElm
    {
        public byte[] ColImg; // newRow[ColImg[c]] = SymImg[row[c]]
        public byte[] SymImg;
    }

    struct CandOrbit
    {
        public string CanonKey;
        public int Cost;
        public byte[][] Rows;
        public int[] Covers;
    }

    static int T, V, Q, TauMin, Vpow;
    static int[] PowV;
    static bool[] Need;
    static int NeedPerSet;

    static int NumAllSets;
    static int[] AllSetCols;
    static int genIdx;
    static int[] genCur;

    // GF(q) arithmetic
    static int[,] FAdd, FMul;

    static void InitField(int q)
    {
        int p = 2;
        while (p * p <= q && q % p != 0) p++;
        if (q % p != 0) p = q;
        int m = 0, x = q;
        while (x % p == 0) { x /= p; m++; }
        if (x != 1) throw new Exception("q must be prime power for agl");
        FAdd = new int[q, q];
        FMul = new int[q, q];
        if (m == 1)
        {
            for (int a = 0; a < q; a++)
                for (int b = 0; b < q; b++)
                {
                    FAdd[a, b] = (a + b) % p;
                    FMul[a, b] = (a * b) % p;
                }
            return;
        }
        var mods = new Dictionary<int, int[]> {
            {4, new[]{1,1,1}}, {8, new[]{1,1,0,1}}, {9, new[]{1,0,1}},
            {16, new[]{1,1,0,0,1}}, {25, new[]{2,0,1}}, {27, new[]{1,2,0,1}},
            {32, new[]{1,0,1,0,0,1}}, {49, new[]{3,0,1}}, {64, new[]{1,1,0,0,0,0,1}},
            {81, new[]{2,1,0,0,1}}, {121, new[]{2,1,1}}, {125, new[]{2,1,0,1}},
            {128, new[]{1,1,0,0,0,0,0,1}}
        };
        if (!mods.ContainsKey(q)) throw new Exception("Add GF modulus for q=" + q);
        int[] modPoly = mods[q];

        int[][] vecs = new int[q][];
        for (int a = 0; a < q; a++)
        {
            vecs[a] = new int[m];
            int tmp = a;
            for (int i = 0; i < m; i++) { vecs[a][i] = tmp % p; tmp /= p; }
        }
        for (int a = 0; a < q; a++)
            for (int b = 0; b < q; b++)
            {
                int sum = 0, pw = 1;
                for (int i = 0; i < m; i++) { sum += ((vecs[a][i] + vecs[b][i]) % p) * pw; pw *= p; }
                FAdd[a, b] = sum;
                int[] prod = new int[2 * m];
                for (int i = 0; i < m; i++)
                    for (int j = 0; j < m; j++)
                        prod[i + j] = (prod[i + j] + vecs[a][i] * vecs[b][j]) % p;
                for (int d = 2 * m - 2; d >= m; d--)
                {
                    int c = prod[d];
                    if (c == 0) continue;
                    for (int i = 0; i <= m; i++)
                        prod[d - m + i] = (prod[d - m + i] - c * modPoly[i] % p + p) % p;
                }
                int pr = 0; pw = 1;
                for (int i = 0; i < m; i++) { pr += prod[i] * pw; pw *= p; }
                FMul[a, b] = pr;
            }
    }

    static int ComputeTau(int code)
    {
        int[] cnt = new int[V];
        int x = code;
        for (int i = 0; i < T; i++) { cnt[x % V]++; x /= V; }
        int eq = 0;
        for (int s = 0; s < V; s++) eq += cnt[s] * (cnt[s] - 1) / 2;
        return T * (T - 1) / 2 - eq;
    }

    static void GenAllSets(int pos, int start)
    {
        if (pos == T)
        {
            int b = genIdx * T;
            for (int i = 0; i < T; i++) AllSetCols[b + i] = genCur[i];
            genIdx++;
            return;
        }
        for (int c = start; c <= Q - (T - pos); c++) { genCur[pos] = c; GenAllSets(pos + 1, c + 1); }
    }

    static void BuildAllSets()
    {
        long comb = 1;
        for (int i = 0; i < T; i++) comb = comb * (Q - i) / (i + 1);
        NumAllSets = (int)comb;
        AllSetCols = new int[NumAllSets * T];
        genIdx = 0; genCur = new int[T];
        GenAllSets(0, 0);
    }

    static long PackSet(int[] cols, int off)
    {
        long key = 0;
        for (int i = 0; i < T; i++) key = (key << 7) | (uint)cols[off + i];
        return key;
    }

    static List<byte[]> BuildColGroup(string spec, int maxOrder)
    {
        if (spec.StartsWith("agl:"))
        {
            int multDiv = int.Parse(spec.Substring(4));
            InitField(Q);
            if ((Q - 1) % multDiv != 0) throw new Exception("multDiv must divide q-1");
            int prim = 1;
            if (multDiv > 1)
            {
                for (int g = 2; g < Q; g++)
                {
                    int cur = 1, ord = 0;
                    for (int k = 1; k <= Q - 1; k++) { cur = FMul[cur, g]; if (cur == 1) { ord = k; break; } }
                    if (ord == Q - 1) { prim = g; break; }
                }
            }
            int step = (Q - 1) / multDiv;
            int multGen = 1;
            for (int i = 0; i < step; i++) multGen = FMul[multGen, prim];
            var list = new List<byte[]>(multDiv * Q);
            int a = 1;
            for (int mi = 0; mi < multDiv; mi++)
            {
                for (int b = 0; b < Q; b++)
                {
                    byte[] img = new byte[Q];
                    for (int x = 0; x < Q; x++) img[x] = (byte)FAdd[FMul[a, x], b];
                    list.Add(img);
                }
                a = FMul[a, multGen];
            }
            return list;
        }
        else
        {
            // Load .grp file (Wave29 format: [generator] sign img0 img1 ... img_{Q-1}, ignore sign)
            var gens = new List<byte[]>();
            foreach (string line in File.ReadAllLines(spec))
            {
                string s = line.Trim();
                if (s.Length == 0 || s.StartsWith("#")) continue;
                string[] toks = s.Split((char[])null, StringSplitOptions.RemoveEmptyEntries);
                int off = (toks[0] == "generator") ? 1 : 0;
                int rem = toks.Length - off;
                int colOff = (rem == Q + 1) ? off + 1 : off;
                if (toks.Length - colOff != Q) throw new Exception("Bad generator line: " + s);
                byte[] img = new byte[Q];
                for (int i = 0; i < Q; i++) img[i] = (byte)int.Parse(toks[colOff + i]);
                gens.Add(img);
            }
            byte[] id = new byte[Q];
            for (int i = 0; i < Q; i++) id[i] = (byte)i;
            var seen = new HashSet<string>();
            var list = new List<byte[]>();
            Func<byte[], string> key = arr => {
                char[] ch = new char[Q];
                for (int i = 0; i < Q; i++) ch[i] = (char)(33 + arr[i]);
                return new string(ch);
            };
            seen.Add(key(id));
            list.Add(id);
            int head = 0;
            while (head < list.Count)
            {
                byte[] cur = list[head++];
                for (int gi = 0; gi < gens.Count; gi++)
                {
                    byte[] g = gens[gi];
                    byte[] nxt = new byte[Q];
                    for (int c = 0; c < Q; c++) nxt[c] = g[cur[c]];
                    if (seen.Add(key(nxt)))
                    {
                        list.Add(nxt);
                        if (list.Count > maxOrder) throw new Exception("Col group exceeds maxOrder=" + maxOrder);
                    }
                }
            }
            return list;
        }
    }

    static List<byte[]> BuildSymGroup(string mode)
    {
        var list = new List<byte[]>();
        if (mode == "id")
        {
            byte[] p = new byte[V]; for (int i = 0; i < V; i++) p[i] = (byte)i;
            list.Add(p);
            return list;
        }
        if (mode == "cyc")
        {
            for (int s = 0; s < V; s++)
            {
                byte[] p = new byte[V]; for (int i = 0; i < V; i++) p[i] = (byte)((i + s) % V);
                list.Add(p);
            }
            return list;
        }
        if (mode == "dih")
        {
            var seen = new HashSet<string>();
            for (int dir = 0; dir < 2; dir++)
                for (int s = 0; s < V; s++)
                {
                    byte[] p = new byte[V];
                    for (int i = 0; i < V; i++) p[i] = (byte)((dir == 0 ? (i + s) : (V - i + s)) % V);
                    string k = string.Join(",", p);
                    if (seen.Add(k)) list.Add(p);
                }
            return list;
        }
        // Generate all permutations of 0..V-1 (filter even if alt)
        bool altOnly = (mode == "alt");
        byte[] cur = new byte[V];
        bool[] used = new bool[V];
        Action<int> rec = null;
        rec = delegate (int pos)
        {
            if (pos == V)
            {
                if (altOnly)
                {
                    int inv = 0;
                    for (int i = 0; i < V; i++) for (int j = i + 1; j < V; j++) if (cur[i] > cur[j]) inv++;
                    if ((inv & 1) != 0) return;
                }
                list.Add((byte[])cur.Clone());
                return;
            }
            for (byte x = 0; x < V; x++)
            {
                if (used[x]) continue;
                used[x] = true; cur[pos] = x;
                rec(pos + 1);
                used[x] = false;
            }
        };
        rec(0);
        return list;
    }

    static byte[] ComposeSym(byte[] p2, byte[] p1) // p2(p1(x))
    {
        byte[] res = new byte[V];
        for (int i = 0; i < V; i++) res[i] = p2[p1[i]];
        return res;
    }

    static byte[] InvertSym(byte[] p)
    {
        byte[] res = new byte[V];
        for (int i = 0; i < V; i++) res[p[i]] = (byte)i;
        return res;
    }

    static string RowKey(byte[] r)
    {
        char[] ch = new char[Q];
        for (int c = 0; c < Q; c++) ch[c] = (char)('0' + r[c]);
        return new string(ch);
    }

    static string ExpandOrbit(List<byte[]> Gcol, List<byte[]> Hsym, byte[] starter, int maxOrb, out byte[][] rows)
    {
        var set = new Dictionary<string, byte[]>(Math.Min(maxOrb + 4, Gcol.Count * Hsym.Count));
        string minKey = null;
        byte[] buf = new byte[Q];
        for (int gi = 0; gi < Gcol.Count; gi++)
        {
            byte[] cimg = Gcol[gi];
            for (int hi = 0; hi < Hsym.Count; hi++)
            {
                byte[] simg = Hsym[hi];
                for (int c = 0; c < Q; c++) buf[cimg[c]] = simg[starter[c]];
                string k = RowKey(buf);
                if (!set.ContainsKey(k))
                {
                    if (set.Count >= maxOrb) { rows = null; return null; }
                    set[k] = (byte[])buf.Clone();
                    if (minKey == null || string.CompareOrdinal(k, minKey) < 0) minKey = k;
                }
            }
        }
        rows = new byte[set.Count][];
        int idx = 0;
        foreach (var kv in set) rows[idx++] = kv.Value;
        return minKey;
    }

    // Non-binary constraint union-find: finds all rows fixed by subgroup H = <gensH>.
    // For each component root r, allowedMask[r] has bit s set iff root=s is consistent with all self-loop constraints!
    static bool TryFixedRowConstraints(List<GElm> gensH, out int[] orbId, out byte[][] colFromRoot, out int[] allowedMask, out int numOrbs)
    {
        int[] par = new int[Q];
        byte[][] parPerm = new byte[Q][]; // r[c] = parPerm[c][r[par[c]]]
        byte[] idSym = new byte[V];
        for (int s = 0; s < V; s++) idSym[s] = (byte)s;
        for (int c = 0; c < Q; c++) { par[c] = c; parPerm[c] = idSym; }

        int[] rootAllow = new int[Q];
        int fullMask = (1 << V) - 1;
        for (int c = 0; c < Q; c++) rootAllow[c] = fullMask;

        Func<int, int> find = null;
        find = delegate (int x)
        {
            if (par[x] == x) return x;
            int r = find(par[x]);
            parPerm[x] = ComposeSym(parPerm[x], parPerm[par[x]]);
            par[x] = r;
            return r;
        };

        for (int gi = 0; gi < gensH.Count; gi++)
        {
            byte[] cimg = gensH[gi].ColImg;
            byte[] simg = gensH[gi].SymImg;
            for (int c = 0; c < Q; c++)
            {
                int u = c, w = cimg[c]; // constraint: r[w] = simg[r[u]]
                int ru = find(u), rw = find(w);
                byte[] pu = parPerm[u]; // r[u] = pu[r[ru]]
                byte[] pw = parPerm[w]; // r[w] = pw[r[rw]]
                if (ru == rw)
                {
                    int newMask = 0;
                    for (int s = 0; s < V; s++)
                    {
                        if (((rootAllow[ru] >> s) & 1) == 0) continue;
                        if (pw[s] == simg[pu[s]]) newMask |= (1 << s);
                    }
                    rootAllow[ru] = newMask;
                    if (newMask == 0)
                    {
                        orbId = null; colFromRoot = null; allowedMask = null; numOrbs = 0;
                        return false;
                    }
                }
                else
                {
                    // pw[r[rw]] = simg[pu[r[ru]]] => r[rw] = pw^{-1}(simg(pu(r[ru])))
                    byte[] link = ComposeSym(InvertSym(pw), ComposeSym(simg, pu));
                    // Intersect allowed values on rw mapped back to ru
                    int newMask = 0;
                    for (int s = 0; s < V; s++)
                    {
                        if (((rootAllow[ru] >> s) & 1) == 0) continue;
                        int srw = link[s];
                        if (((rootAllow[rw] >> srw) & 1) != 0) newMask |= (1 << s);
                    }
                    if (newMask == 0)
                    {
                        orbId = null; colFromRoot = null; allowedMask = null; numOrbs = 0;
                        return false;
                    }
                    par[rw] = ru;
                    parPerm[rw] = link;
                    rootAllow[ru] = newMask;
                }
            }
        }

        var rootToId = new Dictionary<int, int>();
        orbId = new int[Q];
        colFromRoot = new byte[Q][];
        var allowList = new List<int>();
        numOrbs = 0;
        for (int c = 0; c < Q; c++)
        {
            int r = find(c);
            int id;
            if (!rootToId.TryGetValue(r, out id))
            {
                id = numOrbs++;
                rootToId[r] = id;
                allowList.Add(rootAllow[r]);
            }
            orbId[c] = id;
            colFromRoot[c] = parPerm[c];
        }
        allowedMask = allowList.ToArray();
        return true;
    }

    static bool IsRowWellBalanced(byte[] row, int maxImbalance)
    {
        int[] cnt = new int[V];
        for (int c = 0; c < Q; c++) cnt[row[c]]++;
        int mn = cnt[0], mx = cnt[0];
        for (int s = 1; s < V; s++) { if (cnt[s] < mn) mn = cnt[s]; if (cnt[s] > mx) mx = cnt[s]; }
        return (mx - mn) <= maxImbalance;
    }

    static bool VerifyExactAll(List<byte[]> rows)
    {
        int N = rows.Count;
        bool[] seen = new bool[Vpow];
        int[] touched = new int[N];
        for (int m = 0; m < NumAllSets; m++)
        {
            int b = m * T;
            for (int r = 0; r < N; r++)
            {
                byte[] row = rows[r];
                int code = 0;
                for (int p = 0; p < T; p++) code = code * V + row[AllSetCols[b + p]];
                seen[code] = true;
                touched[r] = code;
            }
            for (int code = 0; code < Vpow; code++)
                if (Need[code] && !seen[code]) return false;
            for (int r = 0; r < N; r++) seen[touched[r]] = false;
        }
        return true;
    }

    static void Main(string[] args)
    {
        // Args: t v q tauMin groupSpec hMode outPath [maxOrb=300] [wscSec=15] [seed=42] [nFree=2500] [maxImb=3]
        if (args.Length < 7)
        {
            Console.WriteLine("Usage: Wave31NonBinGroupQuilt.exe t v q tauMin groupSpec hMode outPath [maxOrb] [wscSec] [seed] [nFree] [maxImb]");
            Environment.Exit(2);
        }
        T = int.Parse(args[0]);
        V = int.Parse(args[1]);
        Q = int.Parse(args[2]);
        TauMin = int.Parse(args[3]);
        string groupSpec = args[4];
        string hMode = args[5];
        string outPath = args[6];
        int maxOrb = args.Length > 7 ? int.Parse(args[7]) : 300;
        double wscSec = args.Length > 8 ? double.Parse(args[8]) : 15.0;
        int seed = args.Length > 9 ? int.Parse(args[9]) : 42;
        int nFree = args.Length > 10 ? int.Parse(args[10]) : 2500;
        int maxImb = args.Length > 11 ? int.Parse(args[11]) : 3;

        var totalSw = Stopwatch.StartNew();
        PowV = new int[T]; PowV[T - 1] = 1;
        for (int i = T - 2; i >= 0; i--) PowV[i] = PowV[i + 1] * V;
        Vpow = PowV[0] * V;
        Need = new bool[Vpow]; NeedPerSet = 0;
        for (int c = 0; c < Vpow; c++) if (ComputeTau(c) >= TauMin) { Need[c] = true; NeedPerSet++; }

        var Gcol = BuildColGroup(groupSpec, 30000);
        var Hsym = BuildSymGroup(hMode);
        long fullOrder = (long)Gcol.Count * Hsym.Count;
        Console.WriteLine(string.Format("[NBGRP] t={0} v={1} q={2} tau>={3} | spec={4} |Gcol|={5} |Hsym|={6} (|G|={7})",
            T, V, Q, TauMin, groupSpec, Gcol.Count, Hsym.Count, fullOrder));

        // 1. Partition C(q, t) t-subsets into Gcol-orbits
        BuildAllSets();
        var keyToIdx = new Dictionary<long, int>(NumAllSets);
        for (int m = 0; m < NumAllSets; m++) keyToIdx[PackSet(AllSetCols, m * T)] = m;

        bool[] vis = new bool[NumAllSets];
        var reps = new List<int[]>();
        int[] imgBuf = new int[T];
        for (int m = 0; m < NumAllSets; m++)
        {
            if (vis[m]) continue;
            int[] rep = new int[T];
            for (int p = 0; p < T; p++) rep[p] = AllSetCols[m * T + p];
            for (int gi = 0; gi < Gcol.Count; gi++)
            {
                byte[] gimg = Gcol[gi];
                for (int p = 0; p < T; p++) imgBuf[p] = gimg[rep[p]];
                Array.Sort(imgBuf);
                vis[keyToIdx[PackSet(imgBuf, 0)]] = true;
            }
            reps.Add(rep);
        }
        int nReps = reps.Count;

        // 2. For each rep, compute (Stab_{Gcol}(rep) x Hsym)-orbits of needed tuples -> Universe IDs 0..U-1
        int[] repTupleUid = new int[nReps * Vpow];
        for (int i = 0; i < repTupleUid.Length; i++) repTupleUid[i] = -1;
        int U = 0;
        int[] posOfCol = new int[Q];
        int[] digits = new int[T];
        int[] ndigits = new int[T];
        for (int ri = 0; ri < nReps; ri++)
        {
            int[] rep = reps[ri];
            for (int c = 0; c < Q; c++) posOfCol[c] = -1;
            for (int p = 0; p < T; p++) posOfCol[rep[p]] = p;

            var stabPerm = new List<byte[]>();
            for (int gi = 0; gi < Gcol.Count; gi++)
            {
                byte[] gimg = Gcol[gi];
                bool ok = true;
                byte[] bp = new byte[T];
                for (int p = 0; p < T; p++)
                {
                    int np = posOfCol[gimg[rep[p]]];
                    if (np < 0) { ok = false; break; }
                    bp[p] = (byte)np;
                }
                if (ok) stabPerm.Add(bp);
            }

            int bo = ri * Vpow;
            for (int code = 0; code < Vpow; code++)
            {
                if (!Need[code] || repTupleUid[bo + code] != -1) continue;
                int uid = U++;
                int tmp = code;
                for (int p = T - 1; p >= 0; p--) { digits[p] = tmp % V; tmp /= V; }
                for (int si = 0; si < stabPerm.Count; si++)
                {
                    byte[] bp = stabPerm[si];
                    for (int hi = 0; hi < Hsym.Count; hi++)
                    {
                        byte[] hs = Hsym[hi];
                        for (int p = 0; p < T; p++) ndigits[bp[p]] = hs[digits[p]];
                        int ncode = 0;
                        for (int p = 0; p < T; p++) ncode = ncode * V + ndigits[p];
                        repTupleUid[bo + ncode] = uid;
                    }
                }
            }
        }
        Console.WriteLine(string.Format("[UNIV] nReps={0}/{1} | Universe U={2:N0} ({3:F2}s)",
            nReps, NumAllSets, U, totalSw.Elapsed.TotalSeconds));

        // 3. Discover short row orbits + balanced free orbits
        var rng = new Random(seed);
        var candMap = new Dictionary<string, byte[][]>();
        int maxPool = 10000;

        Action<byte[]> tryAdd = delegate (byte[] st)
        {
            if (candMap.Count >= maxPool) return;
            if (maxImb >= 0 && !IsRowWellBalanced(st, maxImb)) return;
            byte[][] rows;
            string canon = ExpandOrbit(Gcol, Hsym, st, maxOrb, out rows);
            if (rows != null && !candMap.ContainsKey(canon))
                candMap[canon] = rows;
        };

        // Build sampled non-identity elements of G = Gcol x Hsym
        var nonId = new List<GElm>();
        int colStep = Math.Max(1, Gcol.Count / 250);
        for (int gi = 0; gi < Gcol.Count; gi += colStep)
            for (int hi = 0; hi < Hsym.Count; hi++)
            {
                if (gi == 0 && hi == 0) continue;
                nonId.Add(new GElm { ColImg = Gcol[gi], SymImg = Hsym[hi] });
            }
        // Also add 200 random elements if Gcol is large
        for (int k = 0; k < 200 && Gcol.Count > 250; k++)
        {
            int gi = rng.Next(Gcol.Count);
            int hi = rng.Next(Hsym.Count);
            if (gi == 0 && hi == 0) continue;
            nonId.Add(new GElm { ColImg = Gcol[gi], SymImg = Hsym[hi] });
        }
        // Shuffle nonId
        for (int i = nonId.Count - 1; i > 0; i--)
        {
            int j = rng.Next(i + 1);
            GElm tmp = nonId[i]; nonId[i] = nonId[j]; nonId[j] = tmp;
        }

        var seenSub = new HashSet<string>();
        Action<List<GElm>, int> exploreSub = delegate (List<GElm> hgens, int maxRand)
        {
            if (candMap.Count >= maxPool) return;
            int[] oid, amask;
            byte[][] cfr;
            int nO;
            if (!TryFixedRowConstraints(hgens, out oid, out cfr, out amask, out nO)) return;
            if (nO == 0 || nO >= Q) return;
            // Count free choices
            long space = 1;
            int[][] opts = new int[nO][];
            for (int o = 0; o < nO; o++)
            {
                var ol = new List<int>();
                for (int s = 0; s < V; s++) if (((amask[o] >> s) & 1) != 0) ol.Add(s);
                opts[o] = ol.ToArray();
                if (space < 1000000L) space *= opts[o].Length;
            }
            if (space <= 1) return;
            var sb = new StringBuilder(Q * 2);
            for (int c = 0; c < Q; c++) { sb.Append((char)(33 + oid[c])); sb.Append((char)(33 + cfr[c][0])); }
            if (!seenSub.Add(sb.ToString())) return;

            byte[] row = new byte[Q];
            if (space <= 400)
            {
                int[] assign = new int[nO];
                Action<int> dfs = null;
                dfs = delegate (int idx)
                {
                    if (idx == nO)
                    {
                        for (int c = 0; c < Q; c++) row[c] = cfr[c][assign[oid[c]]];
                        tryAdd(row);
                        return;
                    }
                    int[] arr = opts[idx];
                    for (int k = 0; k < arr.Length; k++) { assign[idx] = arr[k]; dfs(idx + 1); }
                };
                dfs(0);
            }
            else
            {
                int[] assign = new int[nO];
                for (int s = 0; s < maxRand && candMap.Count < maxPool; s++)
                {
                    for (int o = 0; o < nO; o++) assign[o] = opts[o][rng.Next(opts[o].Length)];
                    for (int c = 0; c < Q; c++) row[c] = cfr[c][assign[oid[c]]];
                    tryAdd(row);
                }
            }
        };

        int lim1 = Math.Min(nonId.Count, 500);
        for (int i = 0; i < lim1; i++)
            exploreSub(new List<GElm> { nonId[i] }, 60);

        int pool2 = Math.Min(nonId.Count, 250);
        for (int i = 0; i < 600 && pool2 > 0; i++)
            exploreSub(new List<GElm> { nonId[rng.Next(pool2)], nonId[rng.Next(pool2)] }, 40);

        int shortCount = candMap.Count;

        // Balanced free orbits if fullOrder <= maxOrb
        if (fullOrder <= maxOrb)
        {
            byte[] st = new byte[Q];
            for (int i = 0; i < nFree && candMap.Count < maxPool; i++)
            {
                int shift = (Q % V > 0) ? rng.Next(V) : 0;
                for (int c = 0; c < Q; c++) st[c] = (byte)((c + shift) % V);
                for (int c = Q - 1; c > 0; c--) { int j = rng.Next(c + 1); byte tmp = st[c]; st[c] = st[j]; st[j] = tmp; }
                tryAdd(st);
            }
        }

        Console.WriteLine(string.Format("[ORBS] Found {0:N0} orbits (short={1:N0}, free={2:N0}, maxOrb={3}) ({4:F2}s)",
            candMap.Count, shortCount, candMap.Count - shortCount, maxOrb, totalSw.Elapsed.TotalSeconds));

        // 4. Parallel coverage evaluation
        var candKeys = new List<string>(candMap.Keys);
        int nRaw = candKeys.Count;
        var rawCands = new CandOrbit[nRaw];
        int[] repFlat = new int[nReps * T];
        for (int ri = 0; ri < nReps; ri++)
            for (int p = 0; p < T; p++) repFlat[ri * T + p] = reps[ri][p];

        Parallel.For(0, nRaw, () => new int[U], (ci, stState, stampBuf) =>
        {
            string key = candKeys[ci];
            byte[][] rows = candMap[key];
            int stamp = ci + 1;
            var hit = new List<int>(256);
            // Notice: every row in the same orbit covers the EXACT same universe elements!
            // Wait: if we apply Gcol x Hsym to a single starter row r0, then for every g=(cimg, simg),
            // g(r0) on rep is equivalent to r0 on g^{-1}(rep) — NO! We only test repFlat (nReps reps),
            // so we MUST iterate over all rows in the orbit (each row hits different reps' orbits)!
            for (int r = 0; r < rows.Length; r++)
            {
                byte[] row = rows[r];
                for (int ri = 0; ri < nReps; ri++)
                {
                    int rb = ri * T;
                    int code = 0;
                    for (int p = 0; p < T; p++) code = code * V + row[repFlat[rb + p]];
                    int uid = repTupleUid[ri * Vpow + code];
                    if (uid >= 0 && stampBuf[uid] != stamp)
                    {
                        stampBuf[uid] = stamp;
                        hit.Add(uid);
                    }
                }
            }
            rawCands[ci] = new CandOrbit { CanonKey = key, Cost = rows.Length, Rows = rows, Covers = hit.ToArray() };
            return stampBuf;
        }, _ => { });

        var cands = new List<CandOrbit>(nRaw);
        for (int i = 0; i < nRaw; i++)
            if (rawCands[i].Covers.Length > 0) cands.Add(rawCands[i]);
        int nC = cands.Count;

        var elemToOrbsList = new List<int>[U];
        for (int u = 0; u < U; u++) elemToOrbsList[u] = new List<int>();
        for (int ci = 0; ci < nC; ci++)
        {
            int[] covs = cands[ci].Covers;
            for (int j = 0; j < covs.Length; j++) elemToOrbsList[covs[j]].Add(ci);
        }
        int[][] elemToOrbs = new int[U][];
        int uncovable = 0;
        for (int u = 0; u < U; u++)
        {
            elemToOrbs[u] = elemToOrbsList[u].ToArray();
            if (elemToOrbs[u].Length == 0) uncovable++;
        }
        if (uncovable > 0)
        {
            Console.WriteLine(string.Format("[WARN] {0}/{1} universe elements uncovered by candidate pool! Increase maxOrb or nFree.", uncovable, U));
            Environment.Exit(3);
        }
        Console.WriteLine(string.Format("[EVAL] {0:N0} useful orbits cover 100% of U={1:N0} ({2:F2}s)",
            nC, U, totalSw.Elapsed.TotalSeconds));

        // 5. Multi-start Greedy + Incremental-wgain WSC-LS
        var wscSw = Stopwatch.StartNew();
        int bestCost = int.MaxValue;
        List<int> bestSol = null;
        int[] ec = new int[U];
        int[] uncovList = new int[U];
        int[] uncovPos = new int[U];

        for (int gRun = 0; gRun < 12; gRun++)
        {
            Array.Clear(ec, 0, U);
            int nUncov = U;
            for (int u = 0; u < U; u++) { uncovList[u] = u; uncovPos[u] = u; }
            var sol = new List<int>();
            int cost = 0;
            bool[] inSol = new bool[nC];
            int[] gain = new int[nC];
            for (int ci = 0; ci < nC; ci++) gain[ci] = cands[ci].Covers.Length;

            while (nUncov > 0)
            {
                int bestCi = -1;
                double bestScore = -1.0;
                if (gRun == 0 || nC <= 2500)
                {
                    for (int ci = 0; ci < nC; ci++)
                    {
                        if (inSol[ci] || gain[ci] == 0) continue;
                        double sc = (double)gain[ci] / cands[ci].Cost;
                        if (gRun > 0) sc *= (0.85 + 0.30 * rng.NextDouble());
                        if (sc > bestScore) { bestScore = sc; bestCi = ci; }
                    }
                }
                else
                {
                    int pickU = uncovList[rng.Next(nUncov)];
                    int[] eorbs = elemToOrbs[pickU];
                    for (int k = 0; k < eorbs.Length; k++)
                    {
                        int ci = eorbs[k];
                        if (inSol[ci] || gain[ci] == 0) continue;
                        double sc = (double)gain[ci] / cands[ci].Cost * (0.90 + 0.20 * rng.NextDouble());
                        if (sc > bestScore) { bestScore = sc; bestCi = ci; }
                    }
                }
                if (bestCi < 0) break;
                inSol[bestCi] = true;
                sol.Add(bestCi);
                cost += cands[bestCi].Cost;
                int[] covs = cands[bestCi].Covers;
                for (int j = 0; j < covs.Length; j++)
                {
                    int u = covs[j];
                    if (ec[u] == 0)
                    {
                        int p = uncovPos[u];
                        int lastU = uncovList[--nUncov];
                        uncovList[p] = lastU;
                        uncovPos[lastU] = p;
                        int[] eo = elemToOrbs[u];
                        for (int k = 0; k < eo.Length; k++) gain[eo[k]]--;
                    }
                    ec[u]++;
                }
            }
            sol.Sort((a, b) => cands[b].Cost.CompareTo(cands[a].Cost));
            for (int si = 0; si < sol.Count; )
            {
                int ci = sol[si];
                int[] covs = cands[ci].Covers;
                bool red = true;
                for (int j = 0; j < covs.Length; j++) if (ec[covs[j]] <= 1) { red = false; break; }
                if (red)
                {
                    for (int j = 0; j < covs.Length; j++) ec[covs[j]]--;
                    cost -= cands[ci].Cost;
                    sol.RemoveAt(si);
                }
                else si++;
            }
            if (cost < bestCost)
            {
                bestCost = cost;
                bestSol = new List<int>(sol);
                Console.WriteLine(string.Format("  [GREEDY #{0}] N={1} ({2} orbits)", gRun, bestCost, bestSol.Count));
            }
        }

        if (wscSec > 0.1 && bestSol != null)
        {
            var curSol = new List<int>(bestSol);
            int curCost = bestCost;
            bool[] inSol = new bool[nC];
            Array.Clear(ec, 0, U);
            foreach (int ci in curSol) { inSol[ci] = true; foreach (int u in cands[ci].Covers) ec[u]++; }

            int[] ewt = new int[U];
            for (int u = 0; u < U; u++) ewt[u] = 1;
            long[] wgain = new long[nC];
            int[] tabuAdd = new int[nC];
            int iter = 0, noImp = 0;
            var curUncov = new List<int>(512);
            int[] uPos = new int[U];
            for (int u = 0; u < U; u++) uPos[u] = -1;

            Action<int> markUncov = delegate (int u)
            {
                uPos[u] = curUncov.Count;
                curUncov.Add(u);
                int w = ewt[u];
                int[] eo = elemToOrbs[u];
                for (int k = 0; k < eo.Length; k++) wgain[eo[k]] += w;
            };
            Action<int> markCov = delegate (int u)
            {
                int p = uPos[u];
                int last = curUncov[curUncov.Count - 1];
                curUncov[p] = last;
                uPos[last] = p;
                curUncov.RemoveAt(curUncov.Count - 1);
                uPos[u] = -1;
                int w = ewt[u];
                int[] eo = elemToOrbs[u];
                for (int k = 0; k < eo.Length; k++) wgain[eo[k]] -= w;
            };

            while (wscSw.Elapsed.TotalSeconds < wscSec)
            {
                iter++;
                if (curSol.Count <= 1) break;
                if (noImp > 800)
                {
                    curSol = new List<int>(bestSol);
                    curCost = bestCost;
                    Array.Clear(inSol, 0, nC);
                    Array.Clear(ec, 0, U);
                    Array.Clear(wgain, 0, nC);
                    for (int i = 0; i < curUncov.Count; i++) uPos[curUncov[i]] = -1;
                    curUncov.Clear();
                    foreach (int ci in curSol) { inSol[ci] = true; foreach (int u in cands[ci].Covers) ec[u]++; }
                    noImp = 0;
                }

                int dropK = Math.Min(curSol.Count, 1 + rng.Next(3));
                for (int d = 0; d < dropK; d++)
                {
                    int pickSi = -1;
                    double bestDropSc = -1.0;
                    for (int si = 0; si < curSol.Count; si++)
                    {
                        int ci = curSol[si];
                        int[] covs = cands[ci].Covers;
                        long uw = 0;
                        for (int j = 0; j < covs.Length; j++) if (ec[covs[j]] == 1) uw += ewt[covs[j]];
                        double sc = (double)cands[ci].Cost / (uw + 1.0) * (0.5 + 1.0 * rng.NextDouble());
                        if (sc > bestDropSc) { bestDropSc = sc; pickSi = si; }
                    }
                    int dropCi = curSol[pickSi];
                    curSol.RemoveAt(pickSi);
                    inSol[dropCi] = false;
                    curCost -= cands[dropCi].Cost;
                    tabuAdd[dropCi] = iter + 3 + rng.Next(5);
                    int[] dcovs = cands[dropCi].Covers;
                    for (int j = 0; j < dcovs.Length; j++)
                    {
                        int u = dcovs[j];
                        ec[u]--;
                        if (ec[u] == 0) markUncov(u);
                    }
                }

                while (curUncov.Count > 0)
                {
                    int pickU = curUncov[rng.Next(curUncov.Count)];
                    int[] eorbs = elemToOrbs[pickU];
                    int bestCi = -1, bestNonTabu = -1;
                    double bestSc = -1.0, bestNonTabuSc = -1.0;
                    for (int k = 0; k < eorbs.Length; k++)
                    {
                        int ci = eorbs[k];
                        if (inSol[ci]) continue;
                        double sc = (double)wgain[ci] / cands[ci].Cost;
                        if (curCost + cands[ci].Cost < bestCost) sc *= 1.40;
                        sc *= (0.94 + 0.12 * rng.NextDouble());
                        if (sc > bestSc) { bestSc = sc; bestCi = ci; }
                        if (tabuAdd[ci] < iter && sc > bestNonTabuSc) { bestNonTabuSc = sc; bestNonTabu = ci; }
                    }
                    int addCi = (bestNonTabu >= 0) ? bestNonTabu : bestCi;
                    if (addCi < 0) break;
                    inSol[addCi] = true;
                    curSol.Add(addCi);
                    curCost += cands[addCi].Cost;
                    int[] acovs = cands[addCi].Covers;
                    for (int j = 0; j < acovs.Length; j++)
                    {
                        int u = acovs[j];
                        if (ec[u] == 0) markCov(u);
                        ec[u]++;
                    }
                    if (curCost >= bestCost && curUncov.Count > 0)
                    {
                        for (int i = 0; i < curUncov.Count; i++)
                        {
                            int u = curUncov[i];
                            if (ewt[u] < 10000)
                            {
                                ewt[u]++;
                                int[] eo = elemToOrbs[u];
                                for (int k = 0; k < eo.Length; k++) wgain[eo[k]]++;
                            }
                        }
                    }
                }

                curSol.Sort((a, b) => cands[b].Cost.CompareTo(cands[a].Cost));
                for (int si = 0; si < curSol.Count; )
                {
                    int ci = curSol[si];
                    int[] covs = cands[ci].Covers;
                    bool red = true;
                    for (int j = 0; j < covs.Length; j++) if (ec[covs[j]] <= 1) { red = false; break; }
                    if (red)
                    {
                        for (int j = 0; j < covs.Length; j++) ec[covs[j]]--;
                        curCost -= cands[ci].Cost;
                        inSol[ci] = false;
                        curSol.RemoveAt(si);
                    }
                    else si++;
                }

                if (curCost < bestCost)
                {
                    bestCost = curCost;
                    bestSol = new List<int>(curSol);
                    noImp = 0;
                    Console.WriteLine(string.Format("  [WSC iter={0}] IMPROVED N={1} ({2} orbits, t={3:F2}s)",
                        iter, bestCost, bestSol.Count, wscSw.Elapsed.TotalSeconds));
                }
                else noImp++;

                if ((iter & 511) == 0)
                {
                    for (int u = 0; u < U; u++) if (ewt[u] > 1) ewt[u] = (ewt[u] + 1) >> 1;
                }
            }
            Console.WriteLine(string.Format("[WSC] Done {0} iters -> best N={1} ({2} orbits, {3:F2}s)",
                iter, bestCost, bestSol.Count, wscSw.Elapsed.TotalSeconds));
        }

        // 6. Expand rows & independently verify from scratch
        var outRows = new List<byte[]>(bestCost);
        var dedup = new HashSet<string>();
        foreach (int ci in bestSol)
            foreach (byte[] r in cands[ci].Rows)
                if (dedup.Add(RowKey(r))) outRows.Add(r);

        if (!VerifyExactAll(outRows))
        {
            Console.WriteLine("FATAL: INDEPENDENT EXACT VERIFICATION FAILED!");
            Environment.Exit(1);
        }

        var outSb = new StringBuilder(outRows.Count * (Q * 2 + 1));
        foreach (byte[] r in outRows)
        {
            for (int c = 0; c < Q; c++) { if (c > 0) outSb.Append(' '); outSb.Append(r[c]); }
            outSb.Append('\n');
        }
        byte[] raw = Encoding.ASCII.GetBytes(outSb.ToString());
        File.WriteAllBytes(outPath, raw);
        string sha;
        using (var sha256 = SHA256.Create())
            sha = BitConverter.ToString(sha256.ComputeHash(raw)).Replace("-", "").ToLowerInvariant();
        Console.WriteLine(string.Format("[DONE] VERIFIED NBGQA({0}; t={1}, q={2}, v={3}, tau>={4}) -> {5} ({6} bytes, sha={7}, {8:F2}s)",
            outRows.Count, T, Q, V, TauMin, outPath, raw.Length, sha.Substring(0, 12), totalSw.Elapsed.TotalSeconds));
    }
}
