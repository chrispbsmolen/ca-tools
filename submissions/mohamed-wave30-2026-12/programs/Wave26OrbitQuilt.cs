using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;

// Wave26OrbitQuilt.cs - Group-Orbit Set-Cover + Hybrid Greedy Tail solver for tau-stratified powercz-1 quilting arrays
// Uses G <= AGL(1, q) acting on q = p^m columns and H <= S_v acting on v symbols.
// Because tau(u) is invariant under ALL column and symbol permutations, checking 1 representative per G-orbit
// of t-subsets is 100% exact, giving 20x-500x compression!
// Always runs an independent from-scratch verification over ALL C(q, t) t-subsets before writing output.
class Wave26OrbitQuilt
{
    static int T, V, Q, TauMin, Vpow;
    static int[] PowV;
    static bool[] Need;
    static int NeedPerSet;

    // GF(q) arithmetic for elementary abelian / AGL(1, q)
    static int P, M_deg;
    static int[,] FAdd, FMul;
    static int[] ModPoly;

    static void InitField(int q)
    {
        // Factor q = p^m
        int p = 2;
        while (p * p <= q && q % p != 0) p++;
        if (q % p != 0) p = q;
        int m = 0, x = q;
        while (x % p == 0) { x /= p; m++; }
        if (x != 1) throw new Exception("q must be prime power");
        P = p; M_deg = m;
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
        // Standard irreducible polynomials for common prime powers
        var mods = new Dictionary<int, int[]> {
            {4, new[]{1,1,1}}, {8, new[]{1,1,0,1}}, {9, new[]{1,0,1}},
            {16, new[]{1,1,0,0,1}}, {25, new[]{2,0,1}}, {27, new[]{1,2,0,1}},
            {32, new[]{1,0,1,0,0,1}}, {49, new[]{3,0,1}}, {64, new[]{1,1,0,0,0,0,1}},
            {81, new[]{2,1,0,0,1}}, {121, new[]{2,1,1}}, {125, new[]{2,1,0,1}},
            {128, new[]{1,1,0,0,0,0,0,1}}
        };
        if (!mods.ContainsKey(q)) throw new Exception("Add modulus for q=" + q);
        ModPoly = mods[q];

        int[][] vecs = new int[q][];
        for (int a = 0; a < q; a++)
        {
            vecs[a] = new int[m];
            int tmp = a;
            for (int i = 0; i < m; i++) { vecs[a][i] = tmp % p; tmp /= p; }
        }
        for (int a = 0; a < q; a++)
        {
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
                        prod[d - m + i] = (prod[d - m + i] - c * ModPoly[i] % p + p) % p;
                }
                int pr = 0; pw = 1;
                for (int i = 0; i < m; i++) { pr += prod[i] * pw; pw *= p; }
                FMul[a, b] = pr;
            }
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

    // Build column group G <= AGL(1, q) of order multDiv * q (multDiv divides q - 1)
    static List<int[]> BuildColGroup(int multDiv)
    {
        // Find a primitive element of GF(q)*
        int prim = 1;
        if (multDiv > 1)
        {
            for (int g = 2; g < Q; g++)
            {
                int cur = 1, ord = 0;
                for (int k = 1; k <= Q - 1; k++)
                {
                    cur = FMul[cur, g];
                    if (cur == 1) { ord = k; break; }
                }
                if (ord == Q - 1) { prim = g; break; }
            }
        }
        int step = (Q - 1) / multDiv;
        int gen = 1;
        for (int i = 0; i < step; i++) gen = FMul[gen, prim];

        var mults = new List<int>();
        int curM = 1;
        for (int i = 0; i < multDiv; i++) { mults.Add(curM); curM = FMul[curM, gen]; }

        var G = new List<int[]>(multDiv * Q);
        foreach (int a in mults)
        {
            for (int b = 0; b < Q; b++)
            {
                int[] perm = new int[Q];
                for (int x = 0; x < Q; x++) perm[x] = FAdd[FMul[a, x], b];
                G.Add(perm);
            }
        }
        return G;
    }

    // Build symbol group H <= S_v: hMode = "id" (1), "cyc" (Z_v), "sym" (S_v)
    static List<byte[]> BuildSymGroup(string hMode)
    {
        var H = new List<byte[]>();
        if (hMode == "id")
        {
            byte[] id = new byte[V];
            for (byte i = 0; i < V; i++) id[i] = i;
            H.Add(id);
        }
        else if (hMode == "cyc")
        {
            for (int s = 0; s < V; s++)
            {
                byte[] p = new byte[V];
                for (int i = 0; i < V; i++) p[i] = (byte)((i + s) % V);
                H.Add(p);
            }
        }
        else if (hMode == "sym")
        {
            byte[] cur = new byte[V];
            bool[] used = new bool[V];
            GenPerms(0, cur, used, H);
        }
        else throw new Exception("Unknown hMode: " + hMode);
        return H;
    }

    static void GenPerms(int pos, byte[] cur, bool[] used, List<byte[]> outList)
    {
        if (pos == V) { outList.Add((byte[])cur.Clone()); return; }
        for (byte s = 0; s < V; s++)
        {
            if (used[s]) continue;
            used[s] = true; cur[pos] = s;
            GenPerms(pos + 1, cur, used, outList);
            used[s] = false;
        }
    }

    // Representative t-subsets under G, plus all t-subsets for exact verification / tail
    static int NumAllSets;
    static int[] AllSetCols;
    static List<int[]> RepSets;      // each length T
    static List<int> RepWeights;     // orbit size of each representative t-set

    static int genIdx;
    static int[] genCur;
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

    static long PackSet(int[] cols, int off)
    {
        long key = 0;
        for (int i = 0; i < T; i++) key = (key << 8) | (uint)cols[off + i];
        return key;
    }

    static void BuildOrbitReps(List<int[]> G)
    {
        long comb = 1;
        for (int i = 0; i < T; i++) comb = comb * (Q - i) / (i + 1);
        NumAllSets = (int)comb;
        AllSetCols = new int[NumAllSets * T];
        genIdx = 0; genCur = new int[T];
        GenAllSets(0, 0);

        // Map each t-set key to index 0..NumAllSets-1
        var keyToIdx = new Dictionary<long, int>(NumAllSets);
        for (int m = 0; m < NumAllSets; m++) keyToIdx[PackSet(AllSetCols, m * T)] = m;

        bool[] visited = new bool[NumAllSets];
        RepSets = new List<int[]>();
        RepWeights = new List<int>();
        int[] img = new int[T];

        for (int m = 0; m < NumAllSets; m++)
        {
            if (visited[m]) continue;
            int[] rep = new int[T];
            for (int i = 0; i < T; i++) rep[i] = AllSetCols[m * T + i];
            int orbSz = 0;
            foreach (var g in G)
            {
                for (int i = 0; i < T; i++) img[i] = g[rep[i]];
                Array.Sort(img);
                int idx = keyToIdx[PackSet(img, 0)];
                if (!visited[idx]) { visited[idx] = true; orbSz++; }
            }
            RepSets.Add(rep);
            RepWeights.Add(orbSz);
        }
    }

    // Build H-orbit representative tuples (for symbol compression!)
    static int NumTupleOrbs;
    static int[] CodeToTupleOrb;     // -1 if not needed, else 0..NumTupleOrbs-1
    static int[] TupleOrbWeight;

    static void BuildTupleOrbs(List<byte[]> H)
    {
        CodeToTupleOrb = new int[Vpow];
        for (int c = 0; c < Vpow; c++) CodeToTupleOrb[c] = -1;
        var weights = new List<int>();
        int[] digs = new int[T];
        for (int code = 0; code < Vpow; code++)
        {
            if (!Need[code] || CodeToTupleOrb[code] != -1) continue;
            int tmp = code;
            for (int p = T - 1; p >= 0; p--) { digs[p] = tmp % V; tmp /= V; }
            int oid = weights.Count;
            int w = 0;
            foreach (var h in H)
            {
                int nc = 0;
                for (int p = 0; p < T; p++) nc = nc * V + h[digs[p]];
                if (CodeToTupleOrb[nc] == -1) { CodeToTupleOrb[nc] = oid; w++; }
            }
            weights.Add(w);
        }
        NumTupleOrbs = weights.Count;
        TupleOrbWeight = weights.ToArray();
    }

    static byte[] MakeBalancedStarter(Random rng)
    {
        byte[] r = new byte[Q];
        int shift = (Q % V > 0) ? rng.Next(V) : 0;
        for (int c = 0; c < Q; c++) r[c] = (byte)((c + shift) % V);
        for (int c = Q - 1; c > 0; c--)
        {
            int j = rng.Next(c + 1);
            byte tmp = r[c]; r[c] = r[j]; r[j] = tmp;
        }
        return r;
    }

    // Expand one starter x under G x H (deduplicated rows)
    static List<byte[]> ExpandStarter(byte[] starter, List<int[]> G, List<byte[]> H)
    {
        var seen = new HashSet<string>();
        var outRows = new List<byte[]>(G.Count * H.Count);
        char[] cbuf = new char[Q];
        foreach (var g in G)
        {
            foreach (var h in H)
            {
                byte[] row = new byte[Q];
                for (int c = 0; c < Q; c++)
                {
                    byte val = h[starter[g[c]]];
                    row[c] = val;
                    cbuf[c] = (char)('0' + val);
                }
                string k = new string(cbuf);
                if (seen.Add(k)) outRows.Add(row);
            }
        }
        return outRows;
    }

    // Score a starter directly on orbit targets!
    // Because we test ALL g in G on each rep set, hitting ANY tuple in tuple-orb oid covers the whole H-orbit!
    static int ScoreStarterOnOrbs(byte[] starter, List<int[]> G, byte[] orbCov, int[] repFlat, int nReps, int[] scratchStamp, int stamp)
    {
        int gain = 0;
        int nTO = NumTupleOrbs;
        int[] c2o = CodeToTupleOrb;
        int t = T, v = V;
        int gCnt = G.Count;
        for (int ri = 0; ri < nReps; ri++)
        {
            int rb = ri * t;
            int baseOff = ri * nTO;
            for (int gi = 0; gi < gCnt; gi++)
            {
                int[] g = G[gi];
                int code = 0;
                for (int p = 0; p < t; p++) code = code * v + starter[g[repFlat[rb + p]]];
                int oid = c2o[code];
                if (oid >= 0)
                {
                    int slot = baseOff + oid;
                    if (orbCov[slot] == 0 && scratchStamp[slot] != stamp)
                    {
                        scratchStamp[slot] = stamp;
                        gain++;
                    }
                }
            }
        }
        return gain;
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

    // Finish any tiny remaining uncovered tail (on ALL t-sets!) with targeted individual greedy rows
    static int FinishTailGreedy(List<byte[]> rows, int seed)
    {
        long totalSlots = (long)NumAllSets * Vpow;
        byte[] cov = new byte[totalSlots];
        for (int r = 0; r < rows.Count; r++)
        {
            byte[] row = rows[r];
            for (int m = 0; m < NumAllSets; m++)
            {
                int b = m * T;
                int code = 0;
                for (int p = 0; p < T; p++) code = code * V + row[AllSetCols[b + p]];
                if (Need[code]) cov[(long)m * Vpow + code] = 1;
            }
        }
        var uncov = new List<long>();
        for (int m = 0; m < NumAllSets; m++)
        {
            long bo = (long)m * Vpow;
            for (int code = 0; code < Vpow; code++)
                if (Need[code] && cov[bo + code] == 0) uncov.Add(bo + code);
        }
        if (uncov.Count == 0) return 0;
        Console.WriteLine(string.Format("  [TAIL] {0:N0} uncovered pairs left -> finishing with targeted greedy rows...", uncov.Count));
        var masterRng = new Random(seed ^ 0x1234567);
        int added = 0;
        while (uncov.Count > 0)
        {
            int cands = 64;
            byte[][] pool = new byte[cands][];
            int[] scores = new int[cands];
            int[] seeds = new int[cands];
            for (int i = 0; i < cands; i++) seeds[i] = masterRng.Next();

            Parallel.For(0, cands, ci =>
            {
                var rng = new Random(seeds[ci]);
                sbyte[] assign = new sbyte[Q];
                for (int c = 0; c < Q; c++) assign[c] = -1;
                int planted = 0;
                int tries = Math.Min(uncov.Count, 500);
                int startIdx = rng.Next(uncov.Count);
                for (int k = 0; k < tries; k++)
                {
                    long slot = uncov[(startIdx + k * 7919) % uncov.Count];
                    int m = (int)(slot / Vpow);
                    int code = (int)(slot % Vpow);
                    int b = m * T;
                    bool ok = true;
                    int tmp = code;
                    for (int p = T - 1; p >= 0; p--)
                    {
                        int val = tmp % V; tmp /= V;
                        sbyte cur = assign[AllSetCols[b + p]];
                        if (cur != -1 && cur != val) { ok = false; break; }
                    }
                    if (ok)
                    {
                        tmp = code;
                        for (int p = T - 1; p >= 0; p--)
                        {
                            int val = tmp % V; tmp /= V;
                            assign[AllSetCols[b + p]] = (sbyte)val;
                        }
                        planted++;
                        if (planted >= Q / T + 4) break;
                    }
                }
                int[] symCnt = new int[V];
                for (int c = 0; c < Q; c++) if (assign[c] >= 0) symCnt[assign[c]]++;
                byte[] row = new byte[Q];
                for (int c = 0; c < Q; c++)
                {
                    if (assign[c] >= 0) row[c] = (byte)assign[c];
                    else
                    {
                        int bestS = 0;
                        for (int s = 1; s < V; s++)
                            if (symCnt[s] < symCnt[bestS] || (symCnt[s] == symCnt[bestS] && rng.Next(2) == 0)) bestS = s;
                        row[c] = (byte)bestS; symCnt[bestS]++;
                    }
                }
                int g = 0;
                for (int i = 0; i < uncov.Count; i++)
                {
                    long slot = uncov[i];
                    int m = (int)(slot / Vpow);
                    int code = (int)(slot % Vpow);
                    int b = m * T;
                    int rc = 0;
                    for (int p = 0; p < T; p++) rc = rc * V + row[AllSetCols[b + p]];
                    if (rc == code) g++;
                }
                pool[ci] = row;
                scores[ci] = g;
            });
            int bestG = -1; byte[] bestR = null;
            for (int ci = 0; ci < cands; ci++) if (scores[ci] > bestG) { bestG = scores[ci]; bestR = pool[ci]; }
            rows.Add(bestR);
            added++;
            int w = 0;
            for (int i = 0; i < uncov.Count; i++)
            {
                long slot = uncov[i];
                int m = (int)(slot / Vpow);
                int code = (int)(slot % Vpow);
                int b = m * T;
                int rc = 0;
                for (int p = 0; p < T; p++) rc = rc * V + bestR[AllSetCols[b + p]];
                if (rc != code) uncov[w++] = slot;
            }
            uncov.RemoveRange(w, uncov.Count - w);
        }
        Console.WriteLine(string.Format("  [TAIL] Added {0} targeted rows -> total N={1}", added, rows.Count));
        return added;
    }

    static void Main(string[] args)
    {
        // Args: t v q tauMin multDiv hMode(id|cyc|sym) outPath [candsPerStep=128] [tailThreshOrbits=0] [seed=42]
        // tailThreshOrbits: stop adding orbits when remaining FULL uncovered pairs <= tailThresh (or 0 = pure orbits)
        if (args.Length < 7)
        {
            Console.WriteLine("Usage: Wave26OrbitQuilt.exe t v q tauMin multDiv hMode outPath [candsPerStep] [tailThresh] [seed]");
            Environment.Exit(2);
        }
        T = int.Parse(args[0]);
        V = int.Parse(args[1]);
        Q = int.Parse(args[2]);
        TauMin = int.Parse(args[3]);
        int multDiv = int.Parse(args[4]);
        string hMode = args[5];
        string outPath = args[6];
        int candsPerStep = args.Length > 7 ? int.Parse(args[7]) : 128;
        int tailThresh = args.Length > 8 ? int.Parse(args[8]) : 0;
        int seed = args.Length > 9 ? int.Parse(args[9]) : 42;

        var sw = Stopwatch.StartNew();
        InitField(Q);
        PowV = new int[T]; PowV[T - 1] = 1;
        for (int i = T - 2; i >= 0; i--) PowV[i] = PowV[i + 1] * V;
        Vpow = PowV[0] * V;

        Need = new bool[Vpow]; NeedPerSet = 0;
        for (int c = 0; c < Vpow; c++) if (ComputeTau(c) >= TauMin) { Need[c] = true; NeedPerSet++; }

        var G = BuildColGroup(multDiv);
        var H = BuildSymGroup(hMode);
        BuildOrbitReps(G);
        BuildTupleOrbs(H);

        int nReps = RepSets.Count;
        int[] repFlat = new int[nReps * T];
        for (int i = 0; i < nReps; i++)
            for (int p = 0; p < T; p++) repFlat[i * T + p] = RepSets[i][p];

        int totalOrbTargets = nReps * NumTupleOrbs;
        Console.WriteLine(string.Format("[ORBIT] t={0} v={1} q={2} tau>={3} | |G|={4} |H|={5} (orb<={6}) | reps={7}/{8} tupleOrbs={9}/{10} targets={11:N0}",
            T, V, Q, TauMin, G.Count, H.Count, G.Count * H.Count, nReps, NumAllSets, NumTupleOrbs, NeedPerSet, totalOrbTargets));

        byte[] orbCov = new byte[totalOrbTargets];
        int orbUncov = totalOrbTargets;
        var starters = new List<byte[]>();
        var masterRng = new Random(seed);
        int orbSize = G.Count * H.Count;

        // Greedy selection of orbits, with optional hill-climbing / 1-cell starter polish on the best candidate!
        while (orbUncov > 0)
        {
            // Check tail threshold in terms of approx full uncovered tuples
            long approxFullUncov = (long)orbUncov * orbSize;
            if (tailThresh > 0 && approxFullUncov <= tailThresh)
                break;

            byte[][] pool = new byte[candsPerStep][];
            int[] gains = new int[candsPerStep];
            int[] seeds = new int[candsPerStep];
            for (int i = 0; i < candsPerStep; i++) seeds[i] = masterRng.Next();

            Parallel.For(0, candsPerStep, () => new int[totalOrbTargets], (ci, loopState, scratch) =>
            {
                var rng = new Random(seeds[ci]);
                byte[] st = MakeBalancedStarter(rng);
                pool[ci] = st;
                gains[ci] = ScoreStarterOnOrbs(st, G, orbCov, repFlat, nReps, scratch, ci + 1);
                return scratch;
            }, _ => { });

            int bestCi = 0;
            for (int ci = 1; ci < candsPerStep; ci++) if (gains[ci] > gains[bestCi]) bestCi = ci;
            byte[] bestSt = (byte[])pool[bestCi].Clone();
            int bestG = gains[bestCi];

            // Quick greedy coordinate-ascent polish on the winning starter (tries single-cell mutations!)
            int[] polishScratch = new int[totalOrbTargets];
            int pStamp = 1;
            for (int pass = 0; pass < 2; pass++)
            {
                bool improved = false;
                for (int col = 0; col < Q; col++)
                {
                    byte oldVal = bestSt[col];
                    byte bestVal = oldVal;
                    for (byte nv = 0; nv < V; nv++)
                    {
                        if (nv == oldVal) continue;
                        bestSt[col] = nv;
                        int g = ScoreStarterOnOrbs(bestSt, G, orbCov, repFlat, nReps, polishScratch, ++pStamp);
                        if (g > bestG) { bestG = g; bestVal = nv; improved = true; }
                    }
                    bestSt[col] = bestVal;
                }
                if (!improved) break;
            }

            if (bestG == 0) break;

            // Stop if this orbit covers fewer full tuples than its own row count * 1.5 when tailThresh > 0
            if (tailThresh > 0 && (long)bestG * orbSize <= orbSize * 2 && orbUncov * orbSize <= 80000)
                break;

            starters.Add(bestSt);
            // Apply bestSt to orbCov
            for (int ri = 0; ri < nReps; ri++)
            {
                int rb = ri * T;
                int baseOff = ri * NumTupleOrbs;
                for (int gi = 0; gi < G.Count; gi++)
                {
                    int[] g = G[gi];
                    int code = 0;
                    for (int p = 0; p < T; p++) code = code * V + bestSt[g[repFlat[rb + p]]];
                    int oid = CodeToTupleOrb[code];
                    if (oid >= 0 && orbCov[baseOff + oid] == 0)
                    {
                        orbCov[baseOff + oid] = 1;
                        orbUncov--;
                    }
                }
            }
            if (starters.Count <= 5 || starters.Count % 5 == 0 || orbUncov == 0)
                Console.WriteLine(string.Format("  [STEP] orbits={0} (rows~{1}), gain={2}, orbUncov={3:N0}, t={4:F1}s",
                    starters.Count, starters.Count * orbSize, bestG, orbUncov, sw.Elapsed.TotalSeconds));
        }

        // Expand all chosen starters into deduplicated rows
        var allRows = new List<byte[]>(starters.Count * orbSize);
        var globalSeen = new HashSet<string>();
        char[] cb = new char[Q];
        foreach (var st in starters)
        {
            foreach (var row in ExpandStarter(st, G, H))
            {
                for (int c = 0; c < Q; c++) cb[c] = (char)('0' + row[c]);
                if (globalSeen.Add(new string(cb))) allRows.Add(row);
            }
        }
        Console.WriteLine(string.Format("  [EXPAND] {0} starters -> {1} unique rows (orbUncov={2})", starters.Count, allRows.Count, orbUncov));

        if (orbUncov > 0)
            FinishTailGreedy(allRows, seed);

        if (!VerifyExactAll(allRows))
        {
            Console.WriteLine("FATAL: EXACT VERIFICATION FAILED!");
            Environment.Exit(1);
        }

        var sb = new StringBuilder(allRows.Count * (Q * 2 + 1));
        foreach (var r in allRows)
        {
            for (int c = 0; c < Q; c++) { if (c > 0) sb.Append(' '); sb.Append(r[c]); }
            sb.Append('\n');
        }
        byte[] raw = Encoding.ASCII.GetBytes(sb.ToString());
        File.WriteAllBytes(outPath, raw);
        string sha;
        using (var sha256 = SHA256.Create())
            sha = BitConverter.ToString(sha256.ComputeHash(raw)).Replace("-", "").ToLowerInvariant();
        Console.WriteLine(string.Format("[DONE] VERIFIED ORBIT QA({0}; t={1}, q={2}, v={3}, tau>={4}) -> {5} ({6} bytes, sha={7}, {8:F2}s)",
            allRows.Count, T, Q, V, TauMin, outPath, raw.Length, sha.Substring(0, 12), sw.Elapsed.TotalSeconds));
    }
}
