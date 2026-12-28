using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// High-v (v=15..25) & Wide-k (v=8,10) Dec 28 Monster-Cliff Solver.
// Gives 30s per try on v>=20 so Tabu has ample time to drive initial ~2000 missing pairs all the way to 0!
class Dec28HighV
{
    static readonly string OutDir = "dec28_records";
    static readonly string LogCsv = "dec28_records\\dec28_log.csv";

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
            for (int c1 = c0 + 1; c1 < k; c1++)
            {
                Array.Clear(seen, 0, v2);
                for (int r = 0; r < N; r++) seen[A[r, c0] * v + A[r, c1]] = true;
                for (int x = 0; x < v2; x++) if (!seen[x]) missing++;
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
                           out int initMiss, out int bestMiss, out double elapsed, out int winSeed, out int winIter, out int maxIterDone)
    {
        int globalSolved = 0;
        byte[,] sol = null;
        int winS = -1, winIt = 0;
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
        int nThreads = totalPairs > 12000000 ? 4 : 8;
        int[] bests = new int[nThreads];
        int[] inits = new int[nThreads];
        int[] iters = new int[nThreads];

        Parallel.For(0, nThreads, tid =>
        {
            int tSeed = baseSeed + tid * 99991 + N * 131 + k * 37 + v * 7;
            var rng = new Random(tSeed);
            byte[] A = new byte[N * k];

            for (int r = 0; r < N0; r++)
                for (int c = 0; c < k0; c++)
                    A[r * k + c] = seedMat[r, c];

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
            int[] uncovList = new int[65536];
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
                if ((iter & 127) == 0 && sw.Elapsed.TotalSeconds >= seconds) break;
                iter++;

                int bestDelta = int.MaxValue, bestR = -1, bestC = -1, bestV = -1, tieCnt = 0;
                int scanLimit = (N <= 500 && k <= 200) ? 6 : 3;
                int scanCount = uncovCnt <= scanLimit ? uncovCnt : 1;
                int startPick = uncovCnt <= scanLimit ? 0 : rng.Next(uncovCnt);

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
                    if (--cov[oldIdx] == 0)
                    {
                        if (uncovCnt >= uncovList.Length) Array.Resize(ref uncovList, uncovList.Length * 2);
                        uncovPos[oldIdx] = uncovCnt; uncovList[uncovCnt++] = oldIdx;
                    }
                    if (cov[newIdx]++ == 0)
                    {
                        int p = uncovPos[newIdx], last = uncovList[--uncovCnt];
                        uncovList[p] = last; uncovPos[last] = p; uncovPos[newIdx] = -1;
                    }
                }

                if (uncovCnt < bestU) { bestU = uncovCnt; stale = 0; }
                else if (++stale > 20000)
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
                                if (--cov[oi] == 0)
                                {
                                    if (uncovCnt >= uncovList.Length) Array.Resize(ref uncovList, uncovList.Length * 2);
                                    uncovPos[oi] = uncovCnt; uncovList[uncovCnt++] = oi;
                                }
                                if (cov[ni]++ == 0) { int p = uncovPos[ni], last = uncovList[--uncovCnt]; uncovList[p] = last; uncovPos[last] = p; uncovPos[ni] = -1; }
                            }
                        }
                    }
                }
            }

            bests[tid] = bestU;
            iters[tid] = iter;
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
        maxIterDone = iters.Max();
        elapsed = sw.Elapsed.TotalSeconds;
        winSeed = winS;
        winIter = winIt;
        return sol;
    }

    static void ClimbCliff(string title, string rootFile, int v, int liveBest, int maxColsToAdd, int secPerTry, int baseSeed, int maxTriesPerCol)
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
            int tries = 0;

            for (int targetN = curN; targetN <= maxN && tries < maxTriesPerCol; targetN++)
            {
                tries++;
                int im, bm, ws, wi, mi; double el;
                var res = SolveBU(curMat, curN, curK, targetN, targetK, v, secPerTry, baseSeed + step * 100 + targetN, out im, out bm, out el, out ws, out wi, out mi);
                if (res != null)
                {
                    long miss;
                    bool ok = VerifyT2(res, targetN, targetK, v, out miss);
                    Console.WriteLine("  >>> WORLD RECORD!! CA({0}; 2, {1}, {2}) in {3:F2}s (init={4}, seed={5}, iter={6}) Verify={7} (beats {8} by -{9} rows!) <<<",
                        targetN, targetK, v, el, im, ws, wi, ok, liveBest, liveBest - targetN);
                    if (ok)
                    {
                        string fn = Path.Combine(OutDir, string.Format("CA_{0}_2_{1}_{2}.txt", targetN, targetK, v));
                        SaveArray(fn, res, targetN, targetK);
                        File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},{3},highv_ladder,{4},{5},{6:F3},{7}\n",
                            v, targetK, targetN, liveBest, curSource, ws, el, wi));
                        curMat = res; curN = targetN; curK = targetK; curSource = Path.GetFileName(fn);
                        advanced = true;
                        break;
                    }
                }
                else
                {
                    Console.WriteLine("  CA({0}; 2, {1}, {2}): init={3} -> bestMiss={4} ({5:F1}s, iters={6})", targetN, targetK, v, im, bm, el, mi);
                    // On huge cliffs (v>=21), jump faster when far from 0 so we hit a huge record quickly!
                    int gap = maxN - targetN;
                    if (v >= 21 && gap > 25)
                    {
                        if (bm > 40) targetN += 14;
                        else if (bm > 15) targetN += 5;
                        else if (bm > 5) targetN += 2;
                    }
                    else if (gap > 10 && bm > 20) targetN += 2;
                }
            }
            if (!advanced) break;
        }
    }

    static void Main()
    {
        Directory.CreateDirectory(OutDir);

        // First knock out the super-fast medium cliffs M9, M10, M7, M8!
        ClimbCliff("M9:  t=2, v=8  (k >= 304 < 166)", "CA_160_2_303_8.txt",  8,  166, 8,  7, 290000, 8);
        ClimbCliff("M10: t=2, v=10 (k >= 177 < 237)", "CA_232_2_176_10.txt", 10, 237, 6,  7, 300000, 6);
        ClimbCliff("M7:  t=2, v=16 (k >= 70  < 496)", "CA_482_2_69_16.txt",  16, 496, 6, 12, 270000, 10);
        ClimbCliff("M8:  t=2, v=15 (k >= 69  < 450)", "CA_443_2_68_15.txt",  15, 450, 5, 12, 280000, 8);

        // Now give 25-30s per try to the MONSTER +21..+206 row cliffs at v=21..25!!
        ClimbCliff("M2:  t=2, v=25 (k >= 127 < 1125)", "CA_925_2_126_25.txt", 25, 1125, 4, 28, 320000, 6);
        ClimbCliff("M3:  t=2, v=24 (k >= 127 < 1123)", "CA_917_2_126_24.txt", 24, 1123, 4, 28, 330000, 6);
        ClimbCliff("M4:  t=2, v=23 (k >= 127 < 1035)", "CA_904_2_126_23.txt", 23, 1035, 4, 28, 340000, 6);
        ClimbCliff("M5:  t=2, v=22 (k >= 128 < 972)",  "CA_905_2_127_22.txt", 22, 972,  4, 25, 350000, 5);
        ClimbCliff("M6:  t=2, v=21 (k >= 128 < 902)",  "CA_881_2_127_21.txt", 21, 902,  3, 25, 360000, 5);

        Console.WriteLine("\n=== ALL HIGH-V & WIDE-K MONSTER CLIFFS FINISHED! ===");
    }
}
