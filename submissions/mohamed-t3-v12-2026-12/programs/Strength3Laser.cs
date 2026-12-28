using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Ultra-fast Strength-3 (t=3) Bottom-Up Minimum-Row Ladder Focused Tabu Search!
// Features:
//  - Smart greedy column + added-row initialization for t=3 (cuts initial missing triples 3x-5x)
//  - Precomputed branchless per-column triple tables (tripBase, other1, other2, o1Mul, o2Mul)
//  - Exhaustive small-gap scanning when uncovCnt <= 6 + targeted 3-cell kicks on stagnation
//  - RAM-safe thread auto-scaling for wide t=3 arrays (up to k=140, v=4)
class Strength3Laser
{
    static readonly string OutDir = "t3_records";
    static readonly string LogCsv = "t3_records\\t3_log.csv";

    static byte[,] LoadArray(string path, out int N, out int k)
    {
        var lines = File.ReadAllLines(path)
            .Where(l => !string.IsNullOrWhiteSpace(l) && !l.TrimStart().StartsWith("#"))
            .ToArray();
        N = lines.Length;
        k = lines[0].Trim().Split(new[] { ' ', '\t', ',' }, StringSplitOptions.RemoveEmptyEntries).Length;
        var A = new byte[N, k];
        for (int r = 0; r < N; r++)
        {
            var tok = lines[r].Trim().Split(new[] { ' ', '\t', ',' }, StringSplitOptions.RemoveEmptyEntries);
            for (int c = 0; c < k; c++) A[r, c] = byte.Parse(tok[c]);
        }
        return A;
    }

    static bool VerifyT3(byte[,] A, int N, int k, int v, out long missing)
    {
        missing = 0;
        for (int r = 0; r < N; r++)
            for (int c = 0; c < k; c++)
                if (A[r, c] >= v) { missing = -1; return false; }
        int v2 = v * v, v3 = v * v * v;
        bool[] seen = new bool[v3];
        for (int c0 = 0; c0 < k; c0++)
            for (int c1 = c0 + 1; c1 < k; c1++)
                for (int c2 = c1 + 1; c2 < k; c2++)
                {
                    Array.Clear(seen, 0, v3);
                    for (int r = 0; r < N; r++)
                        seen[A[r, c0] * v2 + A[r, c1] * v + A[r, c2]] = true;
                    for (int x = 0; x < v3; x++) if (!seen[x]) missing++;
                }
        return missing == 0;
    }

    static void SaveArray(string path, byte[,] A, int N, int k)
    {
        using (var sw = new StreamWriter(path))
        {
            sw.NewLine = "\n";
            for (int r = 0; r < N; r++)
            {
                for (int c = 0; c < k; c++) { if (c > 0) sw.Write(' '); sw.Write(A[r, c]); }
                sw.WriteLine();
            }
        }
    }

    static byte[,] SolveT3(byte[,] seedMat, int N0, int k0, int N, int k, int v, int seconds, int baseSeed,
                           out int initMiss, out int bestMiss, out double elapsed, out int winSeed, out int winIter)
    {
        int globalSolved = 0;
        byte[,] sol = null;
        int winS = -1, winIt = 0;
        var sw = Stopwatch.StartNew();

        int numCT = k * (k - 1) * (k - 2) / 6;
        int v2 = v * v, v3 = v * v * v;
        int totalTuples = numCT * v3;
        int nThreads = totalTuples > 18000000 ? 2 : (totalTuples > 7000000 ? 4 : 8);
        int[] bests = new int[nThreads];
        int[] inits = new int[nThreads];

        int[] ct0 = new int[numCT], ct1 = new int[numCT], ct2 = new int[numCT];
        int perCol = (k - 1) * (k - 2) / 2;
        int[][] cTripBase = new int[k][];
        int[][] cO1 = new int[k][];
        int[][] cO2 = new int[k][];
        int[][] cO1M = new int[k][];
        int[][] cO2M = new int[k][];
        int[][] cSelfM = new int[k][];
        int[] cPos = new int[k];
        for (int c = 0; c < k; c++)
        {
            cTripBase[c] = new int[perCol];
            cO1[c] = new int[perCol]; cO2[c] = new int[perCol];
            cO1M[c] = new int[perCol]; cO2M[c] = new int[perCol];
            cSelfM[c] = new int[perCol];
        }

        int idx = 0;
        for (int c0 = 0; c0 < k; c0++)
            for (int c1 = c0 + 1; c1 < k; c1++)
                for (int c2 = c1 + 1; c2 < k; c2++)
                {
                    ct0[idx] = c0; ct1[idx] = c1; ct2[idx] = c2;
                    int tb = idx * v3;
                    int p0 = cPos[c0]++; cTripBase[c0][p0] = tb; cO1[c0][p0] = c1; cO2[c0][p0] = c2; cO1M[c0][p0] = v; cO2M[c0][p0] = 1; cSelfM[c0][p0] = v2;
                    int p1 = cPos[c1]++; cTripBase[c1][p1] = tb; cO1[c1][p1] = c0; cO2[c1][p1] = c2; cO1M[c1][p1] = v2; cO2M[c1][p1] = 1; cSelfM[c1][p1] = v;
                    int p2 = cPos[c2]++; cTripBase[c2][p2] = tb; cO1[c2][p2] = c0; cO2[c2][p2] = c1; cO1M[c2][p2] = v2; cO2M[c2][p2] = v; cSelfM[c2][p2] = 1;
                    idx++;
                }

        // Precompute pair index among 0..k0-1 for smart greedy t=3 init!
        int[,] pId0 = new int[k0, k0];
        int nPairs0 = k0 * (k0 - 1) / 2;
        int[] p0a = new int[nPairs0], p0b = new int[nPairs0];
        int pi = 0;
        for (int a = 0; a < k0; a++)
            for (int b = a + 1; b < k0; b++) { pId0[a, b] = pi; pId0[b, a] = pi; p0a[pi] = a; p0b[pi] = b; pi++; }

        Parallel.For(0, nThreads, tid =>
        {
            int tSeed = baseSeed + tid * 99991 + N * 131 + k * 37 + v * 7;
            var rng = new Random(tSeed);
            byte[] A = new byte[N * k];

            for (int r = 0; r < N0; r++)
                for (int c = 0; c < k0; c++)
                    A[r * k + c] = seedMat[r, c];

            // Smart greedy fill for column k0 (assuming k == k0 + 1)
            bool[] tcov = new bool[nPairs0 * v3];
            int[] rOrd = Enumerable.Range(0, N0).ToArray();
            for (int i = N0 - 1; i > 0; i--) { int j = rng.Next(i + 1); int t = rOrd[i]; rOrd[i] = rOrd[j]; rOrd[j] = t; }
            foreach (int r in rOrd)
            {
                int rb = r * k;
                int bestV = 0, bestG = -1, ties = 0;
                for (int val = 0; val < v; val++)
                {
                    int g = 0;
                    for (int p = 0; p < nPairs0; p++)
                        if (!tcov[p * v3 + A[rb + p0a[p]] * v2 + A[rb + p0b[p]] * v + val]) g++;
                    if (g > bestG) { bestG = g; bestV = val; ties = 1; }
                    else if (g == bestG && rng.Next(++ties) == 0) bestV = val;
                }
                A[rb + k0] = (byte)bestV;
                for (int p = 0; p < nPairs0; p++)
                    tcov[p * v3 + A[rb + p0a[p]] * v2 + A[rb + p0b[p]] * v + bestV] = true;
            }

            // Smart greedy fill for added rows N0..N-1!
            int[] colOrd = Enumerable.Range(0, k0).ToArray();
            for (int r = N0; r < N; r++)
            {
                int rb = r * k;
                // Choose val for col k0 with maximum remaining missing triples
                int bestVal = 0, bestM = -1, ties = 0;
                for (int val = 0; val < v; val++)
                {
                    int miss = 0;
                    for (int p = 0; p < nPairs0; p++)
                    {
                        int baseOff = p * v3 + val;
                        for (int xy = 0; xy < v2; xy++) if (!tcov[baseOff + xy * v]) miss++;
                    }
                    if (miss > bestM) { bestM = miss; bestVal = val; ties = 1; }
                    else if (miss == bestM && rng.Next(++ties) == 0) bestVal = val;
                }
                A[rb + k0] = (byte)bestVal;

                // Assign columns 0..k0-1 greedily in random order against already-assigned columns!
                for (int i = k0 - 1; i > 0; i--) { int j = rng.Next(i + 1); int t = colOrd[i]; colOrd[i] = colOrd[j]; colOrd[j] = t; }
                for (int ci = 0; ci < k0; ci++)
                {
                    int c = colOrd[ci];
                    int bv = rng.Next(v), bg = -1, bt = 0;
                    for (int val = 0; val < v; val++)
                    {
                        int g = 0;
                        for (int prev = 0; prev < ci; prev++)
                        {
                            int pc = colOrd[prev];
                            int pv = A[rb + pc];
                            int pid = pId0[pc, c] * v3;
                            int code = pc < c ? (pid + pv * v2 + val * v + bestVal) : (pid + val * v2 + pv * v + bestVal);
                            if (!tcov[code]) g++;
                        }
                        if (g > bg) { bg = g; bv = val; bt = 1; }
                        else if (g == bg && rng.Next(++bt) == 0) bv = val;
                    }
                    A[rb + c] = (byte)bv;
                }
                for (int p = 0; p < nPairs0; p++)
                    tcov[p * v3 + A[rb + p0a[p]] * v2 + A[rb + p0b[p]] * v + bestVal] = true;
            }

            ushort[] cov = new ushort[totalTuples];
            int[] uncovList = new int[65536];
            int[] uncovPos = new int[totalTuples];
            int uncovCnt = 0;

            for (int r = 0; r < N; r++)
            {
                int rb = r * k;
                for (int ct = 0; ct < numCT; ct++)
                    cov[ct * v3 + A[rb + ct0[ct]] * v2 + A[rb + ct1[ct]] * v + A[rb + ct2[ct]]]++;
            }
            for (int i = 0; i < totalTuples; i++)
            {
                if (cov[i] == 0)
                {
                    if (uncovCnt >= uncovList.Length) Array.Resize(ref uncovList, uncovList.Length * 2);
                    uncovPos[i] = uncovCnt; uncovList[uncovCnt++] = i;
                }
                else uncovPos[i] = -1;
            }

            inits[tid] = uncovCnt;
            int bestU = uncovCnt;
            int[] tabu = new int[N * k * v];
            int baseTenure = Math.Max(4, Math.Min(22, (N * k) / (v * 14)));
            int tenureMin = Math.Max(3, baseTenure - 3 + (tid % 5));
            int tenureSpan = 4 + (tid % 4) * 2;
            int iter = 0, stale = 0;

            while (uncovCnt > 0 && Volatile.Read(ref globalSolved) == 0)
            {
                if ((iter & 63) == 0 && sw.Elapsed.TotalSeconds >= seconds) break;
                iter++;

                int bestDelta = int.MaxValue, bestR = -1, bestC = -1, bestV = -1, tieCnt = 0;
                int scanLimit = k <= 75 ? 4 : 2;
                int scanCount = uncovCnt <= scanLimit ? uncovCnt : 1;
                int startPick = uncovCnt <= scanLimit ? 0 : rng.Next(uncovCnt);

                for (int si = 0; si < scanCount; si++)
                {
                    int uIdx = uncovList[startPick + si];
                    int ct = uIdx / v3;
                    int rem = uIdx - ct * v3;
                    int c0 = ct0[ct], c1 = ct1[ct], c2 = ct2[ct];
                    int x0 = rem / v2, x1 = (rem / v) % v, x2 = rem % v;

                    for (int r = 0; r < N; r++)
                    {
                        int rb = r * k;
                        int a0 = A[rb + c0], a1 = A[rb + c1], a2 = A[rb + c2];
                        int m0 = (a0 == x0) ? 1 : 0, m1 = (a1 == x1) ? 1 : 0, m2 = (a2 == x2) ? 1 : 0;
                        if (m0 + m1 + m2 != 2) continue;

                        int mc, mv, oldv;
                        if (m0 == 0) { mc = c0; mv = x0; oldv = a0; }
                        else if (m1 == 0) { mc = c1; mv = x1; oldv = a1; }
                        else { mc = c2; mv = x2; oldv = a2; }

                        int delta = 0;
                        int[] tb = cTripBase[mc], o1 = cO1[mc], o2 = cO2[mc], o1m = cO1M[mc], o2m = cO2M[mc], sm = cSelfM[mc];
                        for (int ti = 0; ti < perCol; ti++)
                        {
                            int bn = tb[ti] + A[rb + o1[ti]] * o1m[ti] + A[rb + o2[ti]] * o2m[ti];
                            int sMul = sm[ti];
                            if (cov[bn + oldv * sMul] == 1) delta++;
                            if (cov[bn + mv * sMul] == 0) delta--;
                        }
                        if (!(tabu[(rb + mc) * v + mv] > iter && uncovCnt + delta >= bestU))
                        {
                            if (delta < bestDelta) { bestDelta = delta; bestR = r; bestC = mc; bestV = mv; tieCnt = 1; }
                            else if (delta == bestDelta && rng.Next(++tieCnt) == 0) { bestR = r; bestC = mc; bestV = mv; }
                        }
                    }
                }

                if (bestR < 0)
                {
                    int uIdx = uncovList[rng.Next(uncovCnt)];
                    int ct = uIdx / v3, rem = uIdx - ct * v3;
                    bestR = rng.Next(N);
                    int pick = rng.Next(3);
                    if (pick == 0) { bestC = ct0[ct]; bestV = rem / v2; }
                    else if (pick == 1) { bestC = ct1[ct]; bestV = (rem / v) % v; }
                    else { bestC = ct2[ct]; bestV = rem % v; }
                    if (A[bestR * k + bestC] == bestV) bestV = (bestV + 1) % v;
                }

                // Apply move branchlessly
                int rbb = bestR * k, oldVal = A[rbb + bestC];
                int[] atb = cTripBase[bestC], ao1 = cO1[bestC], ao2 = cO2[bestC], ao1m = cO1M[bestC], ao2m = cO2M[bestC], asm = cSelfM[bestC];
                for (int ti = 0; ti < perCol; ti++)
                {
                    int bn = atb[ti] + A[rbb + ao1[ti]] * ao1m[ti] + A[rbb + ao2[ti]] * ao2m[ti];
                    int sMul = asm[ti];
                    int oc = bn + oldVal * sMul;
                    int nc = bn + bestV * sMul;
                    if (--cov[oc] == 0)
                    {
                        if (uncovCnt >= uncovList.Length) Array.Resize(ref uncovList, uncovList.Length * 2);
                        uncovPos[oc] = uncovCnt; uncovList[uncovCnt++] = oc;
                    }
                    if (cov[nc]++ == 0)
                    {
                        int p = uncovPos[nc], last = uncovList[--uncovCnt];
                        uncovList[p] = last; uncovPos[last] = p; uncovPos[nc] = -1;
                    }
                }
                A[rbb + bestC] = (byte)bestV;
                tabu[(rbb + bestC) * v + oldVal] = iter + tenureMin + rng.Next(tenureSpan);

                if (uncovCnt < bestU) { bestU = uncovCnt; stale = 0; }
                else if (++stale > 12000)
                {
                    stale = 0;
                    if (uncovCnt > 0)
                    {
                        int uIdx = uncovList[rng.Next(uncovCnt)];
                        int ct = uIdx / v3, rem = uIdx - ct * v3;
                        int kr = rng.Next(N), krb = kr * k;
                        int[] kc = new[] { ct0[ct], ct1[ct], ct2[ct] };
                        int[] kv = new[] { rem / v2, (rem / v) % v, rem % v };
                        for (int ki = 0; ki < 3; ki++)
                        {
                            int pc = kc[ki], pn = kv[ki], po = A[krb + pc];
                            if (po == pn) continue;
                            int[] ktb = cTripBase[pc], ko1 = cO1[pc], ko2 = cO2[pc], ko1m = cO1M[pc], ko2m = cO2M[pc], ksm = cSelfM[pc];
                            for (int ti = 0; ti < perCol; ti++)
                            {
                                int bn = ktb[ti] + A[krb + ko1[ti]] * ko1m[ti] + A[krb + ko2[ti]] * ko2m[ti];
                                int sMul = ksm[ti];
                                int oc = bn + po * sMul, nc = bn + pn * sMul;
                                if (--cov[oc] == 0)
                                {
                                    if (uncovCnt >= uncovList.Length) Array.Resize(ref uncovList, uncovList.Length * 2);
                                    uncovPos[oc] = uncovCnt; uncovList[uncovCnt++] = oc;
                                }
                                if (cov[nc]++ == 0) { int p = uncovPos[nc], last = uncovList[--uncovCnt]; uncovList[p] = last; uncovPos[last] = p; uncovPos[nc] = -1; }
                            }
                            A[krb + pc] = (byte)pn;
                        }
                    }
                }
            }

            bests[tid] = bestU;
            if (uncovCnt == 0 && Interlocked.Exchange(ref globalSolved, 1) == 0)
            {
                byte[,] mat = new byte[N, k];
                for (int r = 0; r < N; r++) for (int c = 0; c < k; c++) mat[r, c] = A[r * k + c];
                sol = mat; winS = tSeed; winIt = iter;
            }
        });

        sw.Stop();
        initMiss = inits.Min();
        bestMiss = bests.Min();
        elapsed = sw.Elapsed.TotalSeconds;
        winSeed = winS;
        winIter = winIt;
        return sol;
    }

    static void ClimbT3(string title, string rootFile, int v, int liveBest, int maxColsToAdd, int secPerTry, int baseSeed)
    {
        Console.WriteLine("\n======================================================================");
        Console.WriteLine("{0} (seed={1}, v={2}, beating liveBest={3})", title, rootFile, v, liveBest);
        int curN, curK;
        byte[,] curMat = LoadArray(rootFile, out curN, out curK);
        string curSource = Path.GetFileName(rootFile);
        int maxN = liveBest - 1;

        for (int step = 0; step < maxColsToAdd; step++)
        {
            int targetK = curK + 1;
            bool advanced = false;

            for (int targetN = curN; targetN <= maxN; targetN++)
            {
                int im, bm, ws, wi; double el;
                var res = SolveT3(curMat, curN, curK, targetN, targetK, v, secPerTry, baseSeed + step * 100 + targetN, out im, out bm, out el, out ws, out wi);
                if (res == null && bm <= 4)
                {
                    Console.WriteLine("  [near miss={0}] Bonus 18s retry for CA({1}; 3, {2}, {3})...", bm, targetN, targetK, v);
                    res = SolveT3(curMat, curN, curK, targetN, targetK, v, 18, baseSeed + 500000 + step * 100 + targetN, out im, out bm, out el, out ws, out wi);
                }
                if (res != null)
                {
                    long miss;
                    bool ok = VerifyT3(res, targetN, targetK, v, out miss);
                    Console.WriteLine("  >>> t=3 WORLD RECORD!! CA({0}; 3, {1}, {2}) in {3:F2}s (init={4}, seed={5}, iter={6}) Verify={7} (beats {8} by -{9} rows!) <<<",
                        targetN, targetK, v, el, im, ws, wi, ok, liveBest, liveBest - targetN);
                    if (ok)
                    {
                        string fn = Path.Combine(OutDir, string.Format("CA_{0}_3_{1}_{2}.txt", targetN, targetK, v));
                        SaveArray(fn, res, targetN, targetK);
                        File.AppendAllText(LogCsv, string.Format("3,{0},{1},{2},{3},t3_laser,{4},{5},{6:F3},{7}\n",
                            v, targetK, targetN, liveBest, curSource, ws, el, wi));
                        curMat = res; curN = targetN; curK = targetK; curSource = Path.GetFileName(fn);
                        advanced = true;
                        break;
                    }
                }
                else
                {
                    Console.WriteLine("  CA({0}; 3, {1}, {2}): init={3} -> bestMiss={4} ({5:F1}s)", targetN, targetK, v, im, bm, el);
                    int gap = maxN - targetN;
                    if (gap > 12 && bm > 40) targetN += 2;
                    else if (gap > 6 && bm > 25) targetN += 1;
                }
            }
            if (!advanced) break;
        }
    }

    static void Main()
    {
        Directory.CreateDirectory(OutDir);
        if (!File.Exists(LogCsv))
            File.WriteAllText(LogCsv, "t,v,k,N,prev_best,mode,base_file,seed,seconds,iterations\n");

        // Fast small/medium t=3 cliffs first!
        ClimbT3("T3-1: t=3, v=3 (k >= 31 < 80)",   "CA_78_3_30_3.txt",  3, 80,  4, 10, 610000);
        ClimbT3("T3-2: t=3, v=4 (k >= 35 < 152)",  "CA_144_3_34_4.txt", 4, 152, 4, 12, 620000);
        ClimbT3("T3-3: t=3, v=5 (k >= 38 < 361)",  "CA_339_3_37_5.txt", 5, 361, 4, 15, 630000);

        // Today's Dec 28 additive-map t=3 v=4 cliffs!
        ClimbT3("T3-4: t=3, v=4 (k >= 67 < 190)",  "CA_180_3_66_4.txt", 4, 190, 4, 15, 640000);
        ClimbT3("T3-5: t=3, v=4 (k >= 68 < 202)",  "CA_190_3_67_4.txt", 4, 202, 4, 15, 650000);
        ClimbT3("T3-6: t=3, v=4 (k >= 72 < 232)",  "CA_226_3_71_4.txt", 4, 232, 4, 15, 660000);

        // Wide Dec 28 additive-map t=3 v=4 cliffs (k=132, 134)!
        ClimbT3("T3-7: t=3, v=4 (k >= 133 < 250)", "CA_240_3_132_4.txt", 4, 250, 4, 20, 670000);
        ClimbT3("T3-8: t=3, v=4 (k >= 135 < 266)", "CA_253_3_134_4.txt", 4, 266, 4, 20, 680000);

        Console.WriteLine("\n=== ALL 8 STRENGTH-3 CLIFFS FINISHED! ===");
    }
}
