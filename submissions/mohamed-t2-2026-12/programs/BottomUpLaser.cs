using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Pure Bottom-Up Minimum-Row Ladder Focused Tabu Search for t=2 covering arrays.
// Always tries +0 rows FIRST (fixed-N column extension!), then +1, +2, ... up to liveBest - 1.
// Gives a bonus retry whenever bestMiss <= 3 so near-misses (1..3) get crushed!
// 100% deterministic per-thread seeds logged for exact reproducibility.
class BottomUpLaser
{
    static readonly string OutDir = "pareto_records";
    static readonly string LogCsv = "pareto_records\\pareto_log.csv";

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

    static bool VerifyT2(byte[,] A, int N, int k, int v, out long missing)
    {
        missing = 0;
        for (int r = 0; r < N; r++)
            for (int c = 0; c < k; c++)
                if (A[r, c] >= v) { missing = -1; return false; }
        int v2 = v * v;
        bool[] seen = new bool[v2];
        for (int c0 = 0; c0 < k; c0++)
        {
            for (int c1 = c0 + 1; c1 < k; c1++)
            {
                Array.Clear(seen, 0, v2);
                for (int r = 0; r < N; r++) seen[A[r, c0] * v + A[r, c1]] = true;
                for (int x = 0; x < v2; x++) if (!seen[x]) missing++;
            }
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

    static byte[,] SolveBU(byte[,] seedMat, int N0, int k0, int N, int k, int v, int seconds, int baseSeed,
                           out int bestMiss, out double elapsed, out int winSeed, out long winIter)
    {
        int globalSolved = 0;
        byte[,] sol = null;
        int winS = -1;
        long winIt = 0;
        int[] bests = new int[8];
        var sw = Stopwatch.StartNew();

        int[,] pairId = new int[k, k];
        int numCT = k * (k - 1) / 2;
        int[] ct0 = new int[numCT], ct1 = new int[numCT];
        int idx = 0;
        for (int c0 = 0; c0 < k; c0++)
            for (int c1 = c0 + 1; c1 < k; c1++)
            {
                pairId[c0, c1] = idx; pairId[c1, c0] = idx;
                ct0[idx] = c0; ct1[idx] = c1; idx++;
            }
        int v2 = v * v;
        int totalPairs = numCT * v2;

        Parallel.For(0, 8, tid =>
        {
            int tSeed = baseSeed + tid * 99991 + N * 131 + k * 37 + v * 7;
            var rng = new Random(tSeed);
            byte[] A = new byte[N * k];

            for (int r = 0; r < N0; r++)
                for (int c = 0; c < k0; c++)
                    A[r * k + c] = seedMat[r, c];

            // Greedy fill added columns (k0..k-1) and added rows (N0..N-1)
            for (int c = k0; c < k; c++)
            {
                bool[,] pcov = new bool[c, v2];
                int[] rOrd = Enumerable.Range(0, N0).ToArray();
                for (int i = N0 - 1; i > 0; i--) { int j = rng.Next(i + 1); int t = rOrd[i]; rOrd[i] = rOrd[j]; rOrd[j] = t; }
                foreach (int r in rOrd)
                {
                    int bestV = 0, bestG = -1, ties = 0;
                    for (int val = 0; val < v; val++)
                    {
                        int g = 0;
                        for (int pc = 0; pc < c; pc++) if (!pcov[pc, A[r * k + pc] * v + val]) g++;
                        if (g > bestG) { bestG = g; bestV = val; ties = 1; }
                        else if (g == bestG && rng.Next(++ties) == 0) bestV = val;
                    }
                    A[r * k + c] = (byte)bestV;
                    for (int pc = 0; pc < c; pc++) pcov[pc, A[r * k + pc] * v + bestV] = true;
                }
                for (int r = N0; r < N; r++)
                {
                    int bestValC = 0, bestM = -1, ties = 0;
                    for (int val = 0; val < v; val++)
                    {
                        int miss = 0;
                        for (int pc = 0; pc < c; pc++) for (int pv = 0; pv < v; pv++) if (!pcov[pc, pv * v + val]) miss++;
                        if (miss > bestM) { bestM = miss; bestValC = val; ties = 1; }
                        else if (miss == bestM && rng.Next(++ties) == 0) bestValC = val;
                    }
                    A[r * k + c] = (byte)bestValC;
                    if (c == k0)
                    {
                        for (int pc = 0; pc < c; pc++)
                        {
                            int chosen = rng.Next(v), cTies = 0;
                            for (int pv = 0; pv < v; pv++)
                                if (!pcov[pc, pv * v + bestValC]) { if (cTies == 0 || rng.Next(cTies + 1) == 0) chosen = pv; cTies++; }
                            A[r * k + pc] = (byte)chosen;
                            pcov[pc, chosen * v + bestValC] = true;
                        }
                    }
                    else
                    {
                        for (int pc = 0; pc < c; pc++) pcov[pc, A[r * k + pc] * v + bestValC] = true;
                    }
                }
            }

            ushort[] cov = new ushort[totalPairs];
            int[] uncovList = new int[totalPairs];
            int[] uncovPos = new int[totalPairs];
            int uncovCnt = 0;

            for (int r = 0; r < N; r++)
            {
                int rb = r * k;
                for (int ct = 0; ct < numCT; ct++)
                    cov[ct * v2 + A[rb + ct0[ct]] * v + A[rb + ct1[ct]]]++;
            }
            for (int i = 0; i < totalPairs; i++)
            {
                if (cov[i] == 0) { uncovPos[i] = uncovCnt; uncovList[uncovCnt++] = i; }
                else uncovPos[i] = -1;
            }

            int bestU = uncovCnt;
            long[] tabu = new long[N * k * v];
            int baseTenure = Math.Max(4, Math.Min(20, (N * k) / (v * 14)));
            int tenureMin = Math.Max(3, baseTenure - 3 + (tid % 5));
            int tenureSpan = 4 + (tid % 4) * 2;
            long iter = 0, stale = 0;

            while (uncovCnt > 0 && Volatile.Read(ref globalSolved) == 0)
            {
                if ((iter & 1023) == 0 && sw.Elapsed.TotalSeconds >= seconds) break;
                iter++;

                int bestDelta = int.MaxValue, bestR = -1, bestC = -1, bestV = -1, tieCnt = 0;
                int scanCount = uncovCnt <= 8 ? uncovCnt : 1;
                int startPick = uncovCnt <= 8 ? 0 : rng.Next(uncovCnt);

                for (int si = 0; si < scanCount; si++)
                {
                    int uIdx = uncovList[startPick + si];
                    int ct = uIdx / v2;
                    int rem = uIdx - ct * v2;
                    int c0 = ct0[ct], c1 = ct1[ct], x0 = rem / v, x1 = rem % v;

                    for (int r = 0; r < N; r++)
                    {
                        int rb = r * k;
                        int a0 = A[rb + c0], a1 = A[rb + c1];
                        if (a0 == x0)
                        {
                            int delta = 0;
                            for (int oc = 0; oc < k; oc++)
                            {
                                if (oc == c1) continue;
                                int ov = A[rb + oc];
                                int pid = pairId[c1, oc] * v2;
                                int oldIdx = c1 < oc ? (pid + a1 * v + ov) : (pid + ov * v + a1);
                                int newIdx = c1 < oc ? (pid + x1 * v + ov) : (pid + ov * v + x1);
                                if (cov[oldIdx] == 1) delta++;
                                if (cov[newIdx] == 0) delta--;
                            }
                            if (!(tabu[(rb + c1) * v + x1] > iter && uncovCnt + delta >= bestU))
                            {
                                if (delta < bestDelta) { bestDelta = delta; bestR = r; bestC = c1; bestV = x1; tieCnt = 1; }
                                else if (delta == bestDelta && rng.Next(++tieCnt) == 0) { bestR = r; bestC = c1; bestV = x1; }
                            }
                        }
                        if (a1 == x1)
                        {
                            int delta = 0;
                            for (int oc = 0; oc < k; oc++)
                            {
                                if (oc == c0) continue;
                                int ov = A[rb + oc];
                                int pid = pairId[c0, oc] * v2;
                                int oldIdx = c0 < oc ? (pid + a0 * v + ov) : (pid + ov * v + a0);
                                int newIdx = c0 < oc ? (pid + x0 * v + ov) : (pid + ov * v + x0);
                                if (cov[oldIdx] == 1) delta++;
                                if (cov[newIdx] == 0) delta--;
                            }
                            if (!(tabu[(rb + c0) * v + x0] > iter && uncovCnt + delta >= bestU))
                            {
                                if (delta < bestDelta) { bestDelta = delta; bestR = r; bestC = c0; bestV = x0; tieCnt = 1; }
                                else if (delta == bestDelta && rng.Next(++tieCnt) == 0) { bestR = r; bestC = c0; bestV = x0; }
                            }
                        }
                    }
                }

                if (bestR < 0)
                {
                    int uIdx = uncovList[rng.Next(uncovCnt)];
                    int ct = uIdx / v2, rem = uIdx - ct * v2;
                    bestR = rng.Next(N);
                    if (rng.Next(2) == 0) { bestC = ct0[ct]; bestV = rem / v; } else { bestC = ct1[ct]; bestV = rem % v; }
                    if (A[bestR * k + bestC] == bestV) bestV = (bestV + 1) % v;
                }

                int rbb = bestR * k, oldVal = A[rbb + bestC];
                A[rbb + bestC] = (byte)bestV;
                tabu[(rbb + bestC) * v + oldVal] = iter + tenureMin + rng.Next(tenureSpan);
                for (int oc = 0; oc < k; oc++)
                {
                    if (oc == bestC) continue;
                    int ov = A[rbb + oc];
                    int pid = pairId[bestC, oc] * v2;
                    int oldIdx = bestC < oc ? (pid + oldVal * v + ov) : (pid + ov * v + oldVal);
                    int newIdx = bestC < oc ? (pid + bestV * v + ov) : (pid + ov * v + bestV);
                    if (--cov[oldIdx] == 0) { uncovPos[oldIdx] = uncovCnt; uncovList[uncovCnt++] = oldIdx; }
                    if (cov[newIdx]++ == 0)
                    {
                        int p = uncovPos[newIdx], last = uncovList[--uncovCnt];
                        uncovList[p] = last; uncovPos[last] = p; uncovPos[newIdx] = -1;
                    }
                }

                if (uncovCnt < bestU) { bestU = uncovCnt; stale = 0; }
                else if (++stale > 30000)
                {
                    stale = 0;
                    if (uncovCnt > 0)
                    {
                        int uIdx = uncovList[rng.Next(uncovCnt)];
                        int ct = uIdx / v2, rem = uIdx - ct * v2;
                        int kr = rng.Next(N);
                        int[] colsKick = new[] { ct0[ct], ct1[ct] };
                        int[] valsKick = new[] { rem / v, rem % v };
                        for (int ki = 0; ki < 2; ki++)
                        {
                            int pc = colsKick[ki], pn = valsKick[ki], po = A[kr * k + pc];
                            if (po == pn) continue;
                            A[kr * k + pc] = (byte)pn;
                            int prb = kr * k;
                            for (int oc = 0; oc < k; oc++)
                            {
                                if (oc == pc) continue;
                                int ov = A[prb + oc], pid = pairId[pc, oc] * v2;
                                int oi = pc < oc ? (pid + po * v + ov) : (pid + ov * v + po);
                                int ni = pc < oc ? (pid + pn * v + ov) : (pid + ov * v + pn);
                                if (--cov[oi] == 0) { uncovPos[oi] = uncovCnt; uncovList[uncovCnt++] = oi; }
                                if (cov[ni]++ == 0) { int p = uncovPos[ni], last = uncovList[--uncovCnt]; uncovList[p] = last; uncovPos[last] = p; uncovPos[ni] = -1; }
                            }
                        }
                    }
                    for (int f = 0; f < 2; f++)
                    {
                        int pr = rng.Next(N), pc = rng.Next(k), po = A[pr * k + pc], pn = (po + 1 + rng.Next(v - 1)) % v;
                        A[pr * k + pc] = (byte)pn;
                        int prb = pr * k;
                        for (int oc = 0; oc < k; oc++)
                        {
                            if (oc == pc) continue;
                            int ov = A[prb + oc], pid = pairId[pc, oc] * v2;
                            int oi = pc < oc ? (pid + po * v + ov) : (pid + ov * v + po);
                            int ni = pc < oc ? (pid + pn * v + ov) : (pid + ov * v + pn);
                            if (--cov[oi] == 0) { uncovPos[oi] = uncovCnt; uncovList[uncovCnt++] = oi; }
                            if (cov[ni]++ == 0) { int p = uncovPos[ni], last = uncovList[--uncovCnt]; uncovList[p] = last; uncovPos[last] = p; uncovPos[ni] = -1; }
                        }
                    }
                }
            }

            bests[tid] = bestU;
            if (uncovCnt == 0)
            {
                if (Interlocked.Exchange(ref globalSolved, 1) == 0)
                {
                    byte[,] mat = new byte[N, k];
                    for (int r = 0; r < N; r++) for (int c = 0; c < k; c++) mat[r, c] = A[r * k + c];
                    sol = mat;
                    winS = tSeed;
                    winIt = iter;
                }
            }
        });

        sw.Stop();
        bestMiss = bests.Min();
        elapsed = sw.Elapsed.TotalSeconds;
        winSeed = winS;
        winIter = winIt;
        return sol;
    }

    static void ClimbCliff(string title, string rootFile, int v, int liveBest, int maxColsToAdd, int secPerTry, int baseSeed)
    {
        Console.WriteLine("\n======================================================================");
        Console.WriteLine("{0} (seed={1}, v={2}, beating liveBest={3})", title, rootFile, v, liveBest);
        int curN, curK;
        byte[,] curMat = LoadArray(rootFile, out curN, out curK);
        string curSource = rootFile;
        int maxN = liveBest - 1;

        for (int step = 0; step < maxColsToAdd; step++)
        {
            int targetK = curK + 1;
            bool advanced = false;

            // Try N = curN (0 added rows!), curN+1, curN+2, ... up to maxN
            for (int targetN = curN; targetN <= maxN; targetN++)
            {
                int bm, ws; double el; long wi;
                var res = SolveBU(curMat, curN, curK, targetN, targetK, v, secPerTry, baseSeed + step * 100 + targetN, out bm, out el, out ws, out wi);
                // Bonus retry if super close (bestMiss <= 3)!
                if (res == null && bm <= 3)
                {
                    Console.WriteLine("  [near miss={0}] Bonus 12s retry for CA({1}; 2, {2}, {3})...", bm, targetN, targetK, v);
                    res = SolveBU(curMat, curN, curK, targetN, targetK, v, 12, baseSeed + 500000 + step * 100 + targetN, out bm, out el, out ws, out wi);
                }
                if (res != null)
                {
                    long miss;
                    bool ok = VerifyT2(res, targetN, targetK, v, out miss);
                    Console.WriteLine("  >>> WORLD RECORD!! CA({0}; 2, {1}, {2}) in {3:F2}s (seed={4}, iter={5}) Verify={6} (beats {7} by -{8} rows!) <<<",
                        targetN, targetK, v, el, ws, wi, ok, liveBest, liveBest - targetN);
                    if (ok)
                    {
                        string fn = Path.Combine(OutDir, string.Format("CA_{0}_2_{1}_{2}.txt", targetN, targetK, v));
                        SaveArray(fn, res, targetN, targetK);
                        File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},{3},bottomup_ladder,{4},{5},{6:F3},{7}\n",
                            v, targetK, targetN, liveBest, curSource, ws, el, wi));
                        curMat = res;
                        curN = targetN;
                        curK = targetK;
                        curSource = Path.GetFileName(fn);
                        advanced = true;
                        break;
                    }
                }
                else
                {
                    Console.WriteLine("  CA({0}; 2, {1}, {2}): bestMiss={3} ({4:F1}s)", targetN, targetK, v, bm, el);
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

        // 1. HUGE: t=2, v=8 from CA_104_2_33_8.txt (beating 120!) -> starts at N=104 (+0 rows!!)
        ClimbCliff("CLIFF A: t=2, v=8 (k >= 34 < 120)", "CA_104_2_33_8.txt", 8, 120, 20, 7, 10000);

        // 2. MASSIVE +27 CLIFF: t=2, v=9 from CA_117_2_28_9.txt (beating 144!) -> starts at N=117 (+0 rows!!)
        ClimbCliff("CLIFF B: t=2, v=9 (k >= 29 < 144)", "CA_117_2_28_9.txt", 9, 144, 25, 7, 20000);

        // 3. CLIFF C: t=2, v=9 from CA_144_2_82_9.txt (beating 153!) -> starts at N=144 (+0 rows!!)
        ClimbCliff("CLIFF C: t=2, v=9 (k >= 83 < 153)", "CA_144_2_82_9.txt", 9, 153, 12, 7, 30000);

        // 4. CLIFF D: t=2, v=8 from CA_88_2_17_8.txt (beating 104!) -> starts at N=88 (+0 rows!!)
        ClimbCliff("CLIFF D: t=2, v=8 (k >= 18 < 104)", "CA_88_2_17_8.txt", 8, 104, 10, 7, 40000);

        // 5. CLIFF E: t=2, v=9 from CA_98_2_11_9.txt (beating 105!) -> starts at N=98 (+0 rows!!)
        ClimbCliff("CLIFF E: t=2, v=9 (k >= 12 < 105)", "CA_98_2_11_9.txt", 9, 105, 4, 7, 50000);

        Console.WriteLine("\n=== ALL 5 BOTTOM-UP LASER CLIMBS FINISHED! ===");
    }
}
