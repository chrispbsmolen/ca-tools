using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;

// Wave29WeightQuilt.cs - Asymmetric & symmetric binary weight-range quilting solver for powercz-1 (C# 5 / .NET 4.x)
// Covers every binary t-tuple of Hamming weight in [WLo, WHi] on every t-subset of q columns.
// Combines:
//   - Adaptive-density Group-Orbit set cover (G <= AGL(1, q), H = {id, ~} if WLo+WHi==T else {id})
//   - Targeted greedy tail (adaptive density matching remaining uncovered weights!)
//   - PAWS breakout-weighted focused Hamming-1 tabu row-reduction
//   - Independent from-scratch exhaustive verification over all C(q, t) t-subsets.
class Wave29WeightQuilt
{
    static int T, Q, WLo, WHi, Vpow;
    static bool[] Need;
    static int[] Popcnt;
    static int NeedPerSet;

    // GF(q) arithmetic
    static int P, M_deg;
    static int[,] FAdd, FMul;

    static void InitField(int q)
    {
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
        var mods = new Dictionary<int, int[]> {
            {4, new[]{1,1,1}}, {8, new[]{1,1,0,1}}, {9, new[]{1,0,1}},
            {16, new[]{1,1,0,0,1}}, {25, new[]{2,0,1}}, {27, new[]{1,2,0,1}},
            {32, new[]{1,0,1,0,0,1}}, {49, new[]{3,0,1}}, {64, new[]{1,1,0,0,0,0,1}}
        };
        int[] modPoly = mods[q];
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
                        prod[d - m + i] = (prod[d - m + i] - c * modPoly[i] % p + p) % p;
                }
                int pr = 0; pw = 1;
                for (int i = 0; i < m; i++) { pr += prod[i] * pw; pw *= p; }
                FMul[a, b] = pr;
            }
        }
    }

    static List<int[]> BuildColGroup(int multDiv)
    {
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
            for (int b = 0; b < Q; b++)
            {
                int[] perm = new int[Q];
                for (int x = 0; x < Q; x++) perm[x] = FAdd[FMul[a, x], b];
                G.Add(perm);
            }
        return G;
    }

    static int NumAllSets;
    static int[] AllSetCols;
    static int[][] ColSets;
    static byte[][] ColPos;
    static int[] ColSetLen;

    static int genIdx;
    static int[] genCur;
    static int[] genTmpCounts;

    static void GenAllSets(int pos, int start)
    {
        if (pos == T)
        {
            int b = genIdx * T;
            for (int i = 0; i < T; i++) { AllSetCols[b + i] = genCur[i]; genTmpCounts[genCur[i]]++; }
            genIdx++;
            return;
        }
        for (int c = start; c <= Q - (T - pos); c++) { genCur[pos] = c; GenAllSets(pos + 1, c + 1); }
    }

    static long PackSet(int[] cols, int off)
    {
        long key = 0;
        for (int i = 0; i < T; i++) key = (key << 6) | (uint)cols[off + i];
        return key;
    }

    static void BuildAllSets(bool needIncidence)
    {
        long comb = 1;
        for (int i = 0; i < T; i++) comb = comb * (Q - i) / (i + 1);
        NumAllSets = (int)comb;
        AllSetCols = new int[NumAllSets * T];
        genIdx = 0; genCur = new int[T]; genTmpCounts = new int[Q];
        GenAllSets(0, 0);

        if (needIncidence)
        {
            ColSets = new int[Q][];
            ColPos = new byte[Q][];
            ColSetLen = new int[Q];
            for (int c = 0; c < Q; c++)
            {
                ColSets[c] = new int[genTmpCounts[c]];
                ColPos[c] = new byte[genTmpCounts[c]];
            }
            int[] fill = new int[Q];
            for (int m = 0; m < NumAllSets; m++)
            {
                int b = m * T;
                for (int p = 0; p < T; p++)
                {
                    int c = AllSetCols[b + p];
                    int k = fill[c]++;
                    ColSets[c][k] = m;
                    ColPos[c][k] = (byte)p;
                }
            }
            for (int c = 0; c < Q; c++) ColSetLen[c] = fill[c];
        }
    }

    static byte[] MakeWeightRow(Random rng, int ones)
    {
        if (ones < 1) ones = 1;
        if (ones > Q - 1) ones = Q - 1;
        byte[] r = new byte[Q];
        for (int c = 0; c < ones; c++) r[c] = 1;
        for (int c = Q - 1; c > 0; c--)
        {
            int j = rng.Next(c + 1);
            byte tmp = r[c]; r[c] = r[j]; r[j] = tmp;
        }
        return r;
    }

    // Build orbit-based initial solution using adaptive row weights across [WLo, WHi]
    static List<byte[]> OrbitBuild(int multDiv, bool useComp, int candsPerStep, int tailThresh, int seed)
    {
        var sw = Stopwatch.StartNew();
        var G = BuildColGroup(multDiv);

        // Build G-orbit reps of t-subsets
        var keyToIdx = new Dictionary<long, int>(NumAllSets);
        for (int m = 0; m < NumAllSets; m++) keyToIdx[PackSet(AllSetCols, m * T)] = m;
        bool[] visited = new bool[NumAllSets];
        var reps = new List<int[]>();
        int[] img = new int[T];
        for (int m = 0; m < NumAllSets; m++)
        {
            if (visited[m]) continue;
            int[] rep = new int[T];
            for (int i = 0; i < T; i++) rep[i] = AllSetCols[m * T + i];
            foreach (var g in G)
            {
                for (int i = 0; i < T; i++) img[i] = g[rep[i]];
                Array.Sort(img);
                visited[keyToIdx[PackSet(img, 0)]] = true;
            }
            reps.Add(rep);
        }
        int nReps = reps.Count;
        int[] repFlat = new int[nReps * T];
        for (int i = 0; i < nReps; i++)
            for (int p = 0; p < T; p++) repFlat[i * T + p] = reps[i][p];

        // Tuple orbits under H = {id} or {id, complement} (ONLY valid if WLo + WHi == T!)
        if (useComp && (WLo + WHi != T)) useComp = false;
        int[] codeToOrb = new int[Vpow];
        for (int c = 0; c < Vpow; c++) codeToOrb[c] = -1;
        int nTO = 0;
        int maskAll = Vpow - 1;
        for (int c = 0; c < Vpow; c++)
        {
            if (!Need[c] || codeToOrb[c] != -1) continue;
            codeToOrb[c] = nTO;
            if (useComp) codeToOrb[c ^ maskAll] = nTO;
            nTO++;
        }

        int totalOrbTargets = nReps * nTO;
        int orbSize = G.Count * (useComp ? 2 : 1);
        Console.WriteLine(string.Format("[ORBIT] t={0} q={1} wt=[{2},{3}] | |G|={4} comp={5} (orb<={6}) | reps={7}/{8} tupleOrbs={9}/{10} targets={11:N0}",
            T, Q, WLo, WHi, G.Count, useComp ? 1 : 0, orbSize, nReps, NumAllSets, nTO, NeedPerSet, totalOrbTargets));

        byte[] orbCov = new byte[totalOrbTargets];
        int orbUncov = totalOrbTargets;
        var starters = new List<byte[]>();
        var masterRng = new Random(seed);

        // Candidate row weights (number of 1s in Q): span from round(Q*WLo/T) to round(Q*WHi/T)
        int minOnes = Math.Max(1, (int)Math.Floor((double)Q * WLo / T));
        int maxOnes = Math.Min(Q - 1, (int)Math.Ceiling((double)Q * WHi / T));
        if (useComp) maxOnes = Math.Min(maxOnes, Q / 2);
        if (minOnes > maxOnes) minOnes = maxOnes;

        while (orbUncov > 0)
        {
            long approxFullUncov = (long)orbUncov * orbSize;
            if (tailThresh > 0 && approxFullUncov <= tailThresh) break;

            byte[][] pool = new byte[candsPerStep][];
            int[] gains = new int[candsPerStep];
            int[] seeds = new int[candsPerStep];
            for (int i = 0; i < candsPerStep; i++) seeds[i] = masterRng.Next();

            Parallel.For(0, candsPerStep, () => new int[totalOrbTargets], (ci, stState, scratch) =>
            {
                var rng = new Random(seeds[ci]);
                // Cycle across all useful densities [minOnes .. maxOnes]!
                int ones = minOnes + (ci % (maxOnes - minOnes + 1));
                byte[] st = MakeWeightRow(rng, ones);
                pool[ci] = st;
                int gGain = 0;
                int stamp = ci + 1;
                for (int ri = 0; ri < nReps; ri++)
                {
                    int rb = ri * T;
                    int bo = ri * nTO;
                    for (int gi = 0; gi < G.Count; gi++)
                    {
                        int[] g = G[gi];
                        int code = 0;
                        for (int p = 0; p < T; p++) code = (code << 1) | st[g[repFlat[rb + p]]];
                        int oid = codeToOrb[code];
                        if (oid >= 0)
                        {
                            int sl = bo + oid;
                            if (orbCov[sl] == 0 && scratch[sl] != stamp) { scratch[sl] = stamp; gGain++; }
                        }
                    }
                }
                gains[ci] = gGain;
                return scratch;
            }, _ => { });

            int bestCi = 0;
            for (int ci = 1; ci < candsPerStep; ci++) if (gains[ci] > gains[bestCi]) bestCi = ci;
            byte[] bestSt = (byte[])pool[bestCi].Clone();
            int bestG = gains[bestCi];

            // Coordinate ascent polish on winning starter (2 passes)
            int[] pScratch = new int[totalOrbTargets];
            int pStamp = 1;
            for (int pass = 0; pass < 2; pass++)
            {
                bool imp = false;
                for (int col = 0; col < Q; col++)
                {
                    bestSt[col] ^= 1;
                    int gGain = 0;
                    int stp = ++pStamp;
                    for (int ri = 0; ri < nReps; ri++)
                    {
                        int rb = ri * T;
                        int bo = ri * nTO;
                        for (int gi = 0; gi < G.Count; gi++)
                        {
                            int[] g = G[gi];
                            int code = 0;
                            for (int p = 0; p < T; p++) code = (code << 1) | bestSt[g[repFlat[rb + p]]];
                            int oid = codeToOrb[code];
                            if (oid >= 0)
                            {
                                int sl = bo + oid;
                                if (orbCov[sl] == 0 && pScratch[sl] != stp) { pScratch[sl] = stp; gGain++; }
                            }
                        }
                    }
                    if (gGain > bestG) { bestG = gGain; imp = true; }
                    else bestSt[col] ^= 1;
                }
                if (!imp) break;
            }
            if (bestG == 0) break;

            starters.Add(bestSt);
            for (int ri = 0; ri < nReps; ri++)
            {
                int rb = ri * T;
                int bo = ri * nTO;
                for (int gi = 0; gi < G.Count; gi++)
                {
                    int[] g = G[gi];
                    int code = 0;
                    for (int p = 0; p < T; p++) code = (code << 1) | bestSt[g[repFlat[rb + p]]];
                    int oid = codeToOrb[code];
                    if (oid >= 0 && orbCov[bo + oid] == 0) { orbCov[bo + oid] = 1; orbUncov--; }
                }
            }
        }

        // Expand deduplicated rows
        var rows = new List<byte[]>(starters.Count * orbSize);
        var seen = new HashSet<ulong>();
        foreach (var st in starters)
        {
            foreach (var g in G)
            {
                for (int fl = 0; fl < (useComp ? 2 : 1); fl++)
                {
                    ulong key = 0;
                    byte[] row = new byte[Q];
                    for (int c = 0; c < Q; c++)
                    {
                        byte v = (byte)(st[g[c]] ^ fl);
                        row[c] = v;
                        if (v != 0) key |= (1UL << c);
                    }
                    if (seen.Add(key)) rows.Add(row);
                }
            }
        }
        Console.WriteLine(string.Format("  [ORBIT] {0} starters -> {1} rows (orbUncov={2}, {3:F2}s)",
            starters.Count, rows.Count, orbUncov, sw.Elapsed.TotalSeconds));

        if (orbUncov > 0)
            FinishTailGreedy(rows, seed);
        return rows;
    }

    static void FinishTailGreedy(List<byte[]> rows, int seed)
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
                for (int p = 0; p < T; p++) code = (code << 1) | row[AllSetCols[b + p]];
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
        if (uncov.Count == 0) return;

        var masterRng = new Random(seed ^ 0x7654321);
        int added = 0;
        while (uncov.Count > 0)
        {
            // Compute average weight of remaining uncovered tuples for smart fill!
            int sumW = 0;
            int sample = Math.Min(uncov.Count, 200);
            for (int i = 0; i < sample; i++) sumW += Popcnt[(int)(uncov[i] % Vpow)];
            double avgP = (double)sumW / (sample * T);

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
                    for (int p = 0; p < T; p++)
                    {
                        int val = (code >> (T - 1 - p)) & 1;
                        sbyte cur = assign[AllSetCols[b + p]];
                        if (cur != -1 && cur != val) { ok = false; break; }
                    }
                    if (ok)
                    {
                        for (int p = 0; p < T; p++)
                            assign[AllSetCols[b + p]] = (sbyte)((code >> (T - 1 - p)) & 1);
                        planted++;
                        if (planted >= Q / T + 4) break;
                    }
                }
                byte[] row = new byte[Q];
                for (int c = 0; c < Q; c++)
                    row[c] = assign[c] >= 0 ? (byte)assign[c] : (byte)(rng.NextDouble() < avgP ? 1 : 0);
                int g = 0;
                for (int i = 0; i < uncov.Count; i++)
                {
                    long slot = uncov[i];
                    int m = (int)(slot / Vpow);
                    int code = (int)(slot % Vpow);
                    int b = m * T;
                    int rc = 0;
                    for (int p = 0; p < T; p++) rc = (rc << 1) | row[AllSetCols[b + p]];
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
                for (int p = 0; p < T; p++) rc = (rc << 1) | bestR[AllSetCols[b + p]];
                if (rc != code) uncov[w++] = slot;
            }
            uncov.RemoveRange(w, uncov.Count - w);
        }
        Console.WriteLine(string.Format("  [TAIL] Added {0} targeted rows -> N={1}", added, rows.Count));
    }

    static void AddUncov(List<long> uncovList, Dictionary<long, int> uncovPos, long slot)
    {
        if (!uncovPos.ContainsKey(slot)) { uncovPos[slot] = uncovList.Count; uncovList.Add(slot); }
    }
    static void RemUncov(List<long> uncovList, Dictionary<long, int> uncovPos, long slot)
    {
        int pos;
        if (uncovPos.TryGetValue(slot, out pos))
        {
            int last = uncovList.Count - 1;
            long lastSlot = uncovList[last];
            uncovList[pos] = lastSlot;
            uncovPos[lastSlot] = pos;
            uncovList.RemoveAt(last);
            uncovPos.Remove(slot);
        }
    }

    // PAWS breakout-weighted focused binary Hamming-1 tabu row-reduction!
    static List<byte[]> PawsReduce(List<byte[]> initRows, int seed, double budgetSec)
    {
        if (budgetSec <= 0.1) return initRows;
        var sw = Stopwatch.StartNew();
        var rng = new Random(seed ^ 0x5f3759df);

        List<byte[]> best = new List<byte[]>(initRows.Count);
        foreach (var r in initRows) best.Add((byte[])r.Clone());

        int N = best.Count;
        long totalSlots = (long)NumAllSets * Vpow;
        ushort[] cov = new ushort[totalSlots];
        ushort[] wt = new ushort[totalSlots];
        var cur = new List<byte[]>(N);
        var curCodes = new List<ushort[]>(N);

        for (int r = 0; r < N; r++)
        {
            cur.Add((byte[])best[r].Clone());
            ushort[] rc = new ushort[NumAllSets];
            byte[] row = best[r];
            for (int m = 0; m < NumAllSets; m++)
            {
                int b = m * T;
                int code = 0;
                for (int p = 0; p < T; p++) code = (code << 1) | row[AllSetCols[b + p]];
                rc[m] = (ushort)code;
                if (Need[code]) cov[(long)m * Vpow + code]++;
            }
            curCodes.Add(rc);
        }

        // Drop 0-unique rows immediately (preferring rows covering the fewest Need tuples!)
        int pruned = 0;
        while (cur.Count > 1)
        {
            int minR = -1, minHits = int.MaxValue;
            for (int r = 0; r < cur.Count; r++)
            {
                ushort[] rc = curCodes[r];
                bool hasU = false;
                int hits = 0;
                for (int m = 0; m < NumAllSets; m++)
                {
                    int code = rc[m];
                    if (Need[code])
                    {
                        if (cov[(long)m * Vpow + code] == 1) { hasU = true; break; }
                        hits++;
                    }
                }
                if (!hasU && hits < minHits) { minHits = hits; minR = r; }
            }
            if (minR >= 0)
            {
                ushort[] rc = curCodes[minR];
                for (int m = 0; m < NumAllSets; m++) { int c = rc[m]; if (Need[c]) cov[(long)m * Vpow + c]--; }
                cur.RemoveAt(minR); curCodes.RemoveAt(minR); pruned++;
            }
            else break;
        }
        if (pruned > 0)
        {
            best = new List<byte[]>(cur.Count);
            foreach (var r in cur) best.Add((byte[])r.Clone());
            Console.WriteLine(string.Format("  [PRUNE] Dropped {0} zero-unique rows -> N={1}", pruned, best.Count));
        }

        var uncovList = new List<long>(1024);
        var uncovPos = new Dictionary<long, int>(1024);
        var bumpedSlots = new List<long>(4096);
        int avgColDeg = ColSetLen[0];
        int maxStepsPerDel = Math.Max(4000, Math.Min(300000, 120000000 / Math.Max(1, avgColDeg)));
        int tabuTenure = 6;

        while (sw.Elapsed.TotalSeconds < budgetSec && cur.Count > 2)
        {
            for (int i = 0; i < bumpedSlots.Count; i++) wt[bumpedSlots[i]] = 0;
            bumpedSlots.Clear();

            int minR = 0, minU = int.MaxValue, ties = 0;
            for (int r = 0; r < cur.Count; r++)
            {
                ushort[] rc = curCodes[r];
                int u = 0;
                for (int m = 0; m < NumAllSets; m++)
                {
                    int c = rc[m];
                    if (Need[c] && cov[(long)m * Vpow + c] == 1) { u++; if (u > minU) break; }
                }
                if (u < minU) { minU = u; minR = r; ties = 1; }
                else if (u == minU) { ties++; if (rng.Next(ties) == 0) minR = r; }
            }

            uncovList.Clear(); uncovPos.Clear();
            {
                ushort[] rc = curCodes[minR];
                for (int m = 0; m < NumAllSets; m++)
                {
                    int c = rc[m];
                    if (Need[c])
                    {
                        long sl = (long)m * Vpow + c;
                        cov[sl]--;
                        if (cov[sl] == 0) AddUncov(uncovList, uncovPos, sl);
                    }
                }
            }
            cur.RemoveAt(minR); curCodes.RemoveAt(minR);
            int curN = cur.Count;
            if (uncovList.Count == 0)
            {
                best = new List<byte[]>(curN);
                foreach (var r in cur) best.Add((byte[])r.Clone());
                continue;
            }

            int[] tabu = new int[curN * Q];
            int bestMiss = uncovList.Count;
            bool solved = false;
            int bumps = 0;

            for (int step = 1; step <= maxStepsPerDel; step++)
            {
                if ((step & 63) == 0 && sw.Elapsed.TotalSeconds >= budgetSec) break;
                int miss = uncovList.Count;
                if (miss == 0) { solved = true; break; }

                long pickSlot = uncovList[rng.Next(miss)];
                int pm = (int)(pickSlot / Vpow);
                int pcode = (int)(pickSlot % Vpow);
                int pb = pm * T;

                int bestMoveR = -1, bestMoveC = -1;
                long bestWDelta = long.MaxValue;
                int bestRawDelta = int.MaxValue;
                int bestNonTabuR = -1, bestNonTabuC = -1;
                long bestNonTabuWDelta = long.MaxValue;
                int evalCount = 0;
                int minDist = T + 1, fbR = -1, fbC = -1;

                for (int r = 0; r < curN; r++)
                {
                    int curC = curCodes[r][pm];
                    int xdiff = curC ^ pcode;
                    // Check if xdiff is a power of 2 (Hamming distance 1!)
                    if ((xdiff & (xdiff - 1)) == 0 && xdiff != 0)
                    {
                        // Find bit position
                        int bit = 0;
                        int tmp = xdiff;
                        while (tmp > 1) { tmp >>= 1; bit++; }
                        int diffPos = T - 1 - bit;
                        int c = AllSetCols[pb + diffPos];

                        long wDelta = 0;
                        int rawDelta = 0;
                        int[] csets = ColSets[c];
                        byte[] cpos = ColPos[c];
                        int clen = ColSetLen[c];
                        ushort[] rc = curCodes[r];
                        for (int k = 0; k < clen; k++)
                        {
                            int m = csets[k];
                            int oldCode = rc[m];
                            int newCode = oldCode ^ (1 << (T - 1 - cpos[k]));
                            long bo = (long)m * Vpow;
                            if (Need[oldCode] && cov[bo + oldCode] == 1) { rawDelta++; wDelta += (wt[bo + oldCode] + 1); }
                            if (Need[newCode] && cov[bo + newCode] == 0) { rawDelta--; wDelta -= (wt[bo + newCode] + 1); }
                        }
                        evalCount++;

                        if (miss + rawDelta == 0)
                        {
                            bestMoveR = r; bestMoveC = c; bestRawDelta = rawDelta; bestWDelta = wDelta;
                            break;
                        }
                        bool isTabu = tabu[r * Q + c] >= step;
                        if (!isTabu)
                        {
                            if (wDelta < bestNonTabuWDelta || (wDelta == bestNonTabuWDelta && rng.Next(2) == 0))
                            {
                                bestNonTabuWDelta = wDelta; bestNonTabuR = r; bestNonTabuC = c;
                            }
                        }
                        if (wDelta < bestWDelta || (wDelta == bestWDelta && rng.Next(2) == 0))
                        {
                            bestWDelta = wDelta; bestRawDelta = rawDelta; bestMoveR = r; bestMoveC = c;
                        }
                    }
                    else if (evalCount == 0)
                    {
                        int d2 = Popcnt[xdiff];
                        if (d2 < minDist)
                        {
                            minDist = d2;
                            for (int p = 0; p < T; p++)
                                if (((xdiff >> (T - 1 - p)) & 1) != 0) { fbR = r; fbC = AllSetCols[pb + p]; break; }
                        }
                    }
                }

                if (bestMoveR >= 0 && miss + bestRawDelta == 0)
                {
                    int mr2 = bestMoveR, mc2 = bestMoveC;
                    cur[mr2][mc2] ^= 1;
                    int[] msets2 = ColSets[mc2]; byte[] mpos2 = ColPos[mc2]; int mlen2 = ColSetLen[mc2]; ushort[] mrc2 = curCodes[mr2];
                    for (int k = 0; k < mlen2; k++)
                    {
                        int m = msets2[k]; int oc = mrc2[m]; int nc = oc ^ (1 << (T - 1 - mpos2[k])); mrc2[m] = (ushort)nc;
                        long bo = (long)m * Vpow;
                        if (Need[oc]) { long so = bo + oc; cov[so]--; if (cov[so] == 0) AddUncov(uncovList, uncovPos, so); }
                        if (Need[nc]) { long sn = bo + nc; if (cov[sn] == 0) RemUncov(uncovList, uncovPos, sn); cov[sn]++; }
                    }
                    solved = true;
                    break;
                }

                if (bestNonTabuR >= 0 && bestNonTabuWDelta > 0 && rng.Next(100) < 70)
                {
                    for (int i = 0; i < uncovList.Count; i++)
                    {
                        long sl = uncovList[i];
                        if (wt[sl] == 0) bumpedSlots.Add(sl);
                        if (wt[sl] < 60000) wt[sl]++;
                    }
                    bumps++;
                    if ((bumps & 31) == 0)
                    {
                        int nw = 0;
                        for (int i = 0; i < bumpedSlots.Count; i++)
                        {
                            long sl = bumpedSlots[i];
                            if (wt[sl] > 0) wt[sl]--;
                            if (wt[sl] > 0) bumpedSlots[nw++] = sl;
                        }
                        bumpedSlots.RemoveRange(nw, bumpedSlots.Count - nw);
                    }
                }

                int mr, mc;
                if (bestNonTabuR >= 0) { mr = bestNonTabuR; mc = bestNonTabuC; }
                else if (bestMoveR >= 0) { mr = bestMoveR; mc = bestMoveC; }
                else { mr = fbR; mc = fbC; }

                tabu[mr * Q + mc] = step + tabuTenure + rng.Next(5);
                cur[mr][mc] ^= 1;
                int[] msets = ColSets[mc]; byte[] mpos = ColPos[mc]; int mlen = ColSetLen[mc]; ushort[] mrc = curCodes[mr];
                for (int k = 0; k < mlen; k++)
                {
                    int m = msets[k]; int oc = mrc[m]; int nc = oc ^ (1 << (T - 1 - mpos[k])); mrc[m] = (ushort)nc;
                    long bo = (long)m * Vpow;
                    if (Need[oc]) { long so = bo + oc; cov[so]--; if (cov[so] == 0) AddUncov(uncovList, uncovPos, so); }
                    if (Need[nc]) { long sn = bo + nc; if (cov[sn] == 0) RemUncov(uncovList, uncovPos, sn); cov[sn]++; }
                }

                if (uncovList.Count == 0) { solved = true; break; }
                if (uncovList.Count < bestMiss) bestMiss = uncovList.Count;
            }

            if (solved)
            {
                best = new List<byte[]>(curN);
                foreach (var r in cur) best.Add((byte[])r.Clone());
                if ((initRows.Count - best.Count) <= 5 || best.Count % 15 == 0)
                    Console.WriteLine(string.Format("  [PAWS] SOLVED N={0} (start={1}, minU={2}, t={3:F1}s)",
                        best.Count, initRows.Count, minU, sw.Elapsed.TotalSeconds));
            }
            else
            {
                Console.WriteLine(string.Format("  [PAWS] Stopped at N={0} (tried N={1}, bestMiss={2}, t={3:F1}s)",
                    best.Count, curN, bestMiss, sw.Elapsed.TotalSeconds));
                break;
            }
        }
        return best;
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
                for (int p = 0; p < T; p++) code = (code << 1) | row[AllSetCols[b + p]];
                seen[code] = true;
                touched[r] = code;
            }
            for (int code = 0; code < Vpow; code++)
                if (Need[code] && !seen[code]) return false;
            for (int r = 0; r < N; r++) seen[touched[r]] = false;
        }
        return true;
    }

    static List<byte[]> LoadSeedRows(string path)
    {
        var rows = new List<byte[]>();
        foreach (string line in File.ReadAllLines(path))
        {
            string s = line.Trim();
            if (s.Length == 0) continue;
            string[] parts = s.Split((char[])null, StringSplitOptions.RemoveEmptyEntries);
            if (parts.Length < Q) throw new Exception("Seed row has fewer than Q columns");
            byte[] r = new byte[Q];
            int ones = 0;
            for (int c = 0; c < Q; c++) { r[c] = (byte)int.Parse(parts[c]); ones += r[c]; }
            if (ones == 0 && WLo > 0) continue;
            if (ones == Q && WHi < T) continue;
            rows.Add(r);
        }
        Console.WriteLine(string.Format("[SEED] Loaded {0} non-trivial rows from {1}", rows.Count, path));
        return rows;
    }

    static void Main(string[] args)
    {
        // Args: t q wLo wHi multDiv useComp(0|1) outPath [pawsSec=10] [cands=128] [tailThresh=800] [seed=42] [seedFile=-]
        if (args.Length < 7)
        {
            Console.WriteLine("Usage: Wave29WeightQuilt.exe t q wLo wHi multDiv useComp outPath [pawsSec] [cands] [tailThresh] [seed] [seedFile]");
            Environment.Exit(2);
        }
        T = int.Parse(args[0]);
        Q = int.Parse(args[1]);
        WLo = int.Parse(args[2]);
        WHi = int.Parse(args[3]);
        int multDiv = int.Parse(args[4]);
        bool useComp = args[5] == "1";
        string outPath = args[6];
        double pawsSec = args.Length > 7 ? double.Parse(args[7]) : 10.0;
        int cands = args.Length > 8 ? int.Parse(args[8]) : 128;
        int tailThresh = args.Length > 9 ? int.Parse(args[9]) : 800;
        int seed = args.Length > 10 ? int.Parse(args[10]) : 42;
        string seedFile = args.Length > 11 ? args[11] : "-";

        var totalSw = Stopwatch.StartNew();
        InitField(Q);
        Vpow = 1 << T;
        Popcnt = new int[Vpow];
        Need = new bool[Vpow];
        NeedPerSet = 0;
        for (int c = 0; c < Vpow; c++)
        {
            int pc = 0, x = c;
            while (x > 0) { pc += x & 1; x >>= 1; }
            Popcnt[c] = pc;
            if (pc >= WLo && pc <= WHi) { Need[c] = true; NeedPerSet++; }
        }

        BuildAllSets(pawsSec > 0.1);
        List<byte[]> rows;
        if (seedFile != "-" && File.Exists(seedFile))
        {
            rows = LoadSeedRows(seedFile);
            FinishTailGreedy(rows, seed);
        }
        else
        {
            rows = OrbitBuild(multDiv, useComp, cands, tailThresh, seed);
        }
        if (pawsSec > 0.1)
            rows = PawsReduce(rows, seed, pawsSec);

        if (!VerifyExactAll(rows))
        {
            Console.WriteLine("FATAL: EXACT VERIFICATION FAILED!");
            Environment.Exit(1);
        }

        var sb = new StringBuilder(rows.Count * (Q * 2 + 1));
        foreach (var r in rows)
        {
            for (int c = 0; c < Q; c++) { if (c > 0) sb.Append(' '); sb.Append(r[c]); }
            sb.Append('\n');
        }
        byte[] raw = Encoding.ASCII.GetBytes(sb.ToString());
        File.WriteAllBytes(outPath, raw);
        string sha;
        using (var sha256 = SHA256.Create())
            sha = BitConverter.ToString(sha256.ComputeHash(raw)).Replace("-", "").ToLowerInvariant();
        Console.WriteLine(string.Format("[DONE] VERIFIED WQA({0}; t={1}, q={2}, wt=[{3},{4}]) -> {5} ({6} bytes, sha={7}, {8:F2}s)",
            rows.Count, T, Q, WLo, WHi, outPath, raw.Length, sha.Substring(0, 12), totalSw.Elapsed.TotalSeconds));
    }
}
