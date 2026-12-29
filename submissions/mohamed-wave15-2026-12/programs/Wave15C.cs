using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 15C: Ultra-fast incremental-cov (triangular pairId = c1*(c1-1)/2 + c0) t=2 tabu column
// extension for high-slack algebraic products (v = 5, 10, 12, 14, 16) with exact VerifyT2 check.
class Wave15C
{
    static readonly string OutDir = "wave15_records";
    static readonly string LogCsv = "wave15_records\\wave15c_t2_log.csv";

    static byte[,] LoadArray(string path, int v, out int N, out int k, out int dontCares)
    {
        var lines = File.ReadAllLines(path)
            .Where(l => !string.IsNullOrWhiteSpace(l) && !l.TrimStart().StartsWith("#"))
            .ToArray();
        N = lines.Length;
        k = lines[0].Trim().Split(new[] { ' ', '\t', ',' }, StringSplitOptions.RemoveEmptyEntries).Length;
        var A = new byte[N, k];
        dontCares = 0;
        var rng = new Random(12345);
        for (int r = 0; r < N; r++)
        {
            var tok = lines[r].Trim().Split(new[] { ' ', '\t', ',' }, StringSplitOptions.RemoveEmptyEntries);
            for (int c = 0; c < k; c++)
            {
                byte val;
                if (byte.TryParse(tok[c], out val) && val < v) A[r, c] = val;
                else { A[r, c] = (byte)rng.Next(v); dontCares++; }
            }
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

    static long SaveArray(string path, byte[,] A, int N, int k)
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
        return new FileInfo(path).Length;
    }

    static long EstFileBytes(int N, int k, int v)
    {
        if (v <= 10) return (long)N * k * 2;
        return (long)N * k * (10 * 2 + (v - 10) * 3) / v;
    }

    // Triangular indexing: for c0 < c1, pairId = c1*(c1-1)/2 + c0.
    static ushort[] BuildBaseCov(byte[,] A, int N, int k, int v)
    {
        int v2 = v * v;
        int numCT = k * (k - 1) / 2;
        ushort[] cov = new ushort[(long)numCT * v2];
        Parallel.For(1, k, c1 =>
        {
            int ctBase = c1 * (c1 - 1) / 2;
            for (int c0 = 0; c0 < c1; c0++)
            {
                int off = (ctBase + c0) * v2;
                for (int r = 0; r < N; r++)
                    cov[off + A[r, c0] * v + A[r, c1]]++;
            }
        });
        return cov;
    }

    static byte[,] SolveOneFast(byte[,] seedMat, ushort[] baseCov, int N, int k0, int v, int seconds, int baseSeed,
                                out ushort[] winCov, out int initMiss, out int bestMiss, out double elapsed, out int winSeed, out int winIter)
    {
        int k = k0 + 1;
        int v2 = v * v;
        int numCT0 = k0 * (k0 - 1) / 2;
        int numCT = k * (k - 1) / 2;
        long totalPairsL = (long)numCT * v2;
        int totalPairs = (int)totalPairsL;

        int[] ct0 = new int[numCT], ct1 = new int[numCT];
        for (int c1 = 1; c1 < k; c1++)
        {
            int b = c1 * (c1 - 1) / 2;
            for (int c0 = 0; c0 < c1; c0++) { ct0[b + c0] = c0; ct1[b + c0] = c1; }
        }

        int globalSolved = 0;
        byte[,] sol = null;
        ushort[] wCov = null;
        int winS = -1, winIt = 0;
        var sw = Stopwatch.StartNew();

        int nThreads = totalPairsL > 40000000 ? 2 : (totalPairsL > 18000000 ? 4 : 8);
        int[] bests = new int[nThreads];
        int[] inits = new int[nThreads];

        Parallel.For(0, nThreads, tid =>
        {
            int tSeed = baseSeed + tid * 99991 + N * 131 + k * 37 + v * 7;
            var rng = new Random(tSeed);
            byte[] A = new byte[N * k];

            for (int r = 0; r < N; r++)
                for (int c = 0; c < k0; c++)
                    A[r * k + c] = seedMat[r, c];

            // Greedy randomized init of new column k0
            bool[,] pcov = new bool[k0, v2];
            int[] rOrd = Enumerable.Range(0, N).ToArray();
            for (int i = N - 1; i > 0; i--) { int j = rng.Next(i + 1); int t = rOrd[i]; rOrd[i] = rOrd[j]; rOrd[j] = t; }
            foreach (int r in rOrd)
            {
                int rb = r * k;
                int bestV = 0, bestG = -1, ties = 0;
                for (int val = 0; val < v; val++)
                {
                    int g = 0;
                    for (int pc = 0; pc < k0; pc++) if (!pcov[pc, A[rb + pc] * v + val]) g++;
                    if (g > bestG) { bestG = g; bestV = val; ties = 1; }
                    else if (g == bestG && rng.Next(++ties) == 0) bestV = val;
                }
                A[rb + k0] = (byte)bestV;
                for (int pc = 0; pc < k0; pc++) pcov[pc, A[rb + pc] * v + bestV] = true;
            }

            // Copy baseCov in ~10ms, then populate ONLY the k0 new pairs (c0, k0)!
            ushort[] cov = new ushort[totalPairs];
            Buffer.BlockCopy(baseCov, 0, cov, 0, baseCov.Length * sizeof(ushort));
            int newBaseCt = numCT0;
            for (int r = 0; r < N; r++)
            {
                int rb = r * k;
                int nv = A[rb + k0];
                for (int c0 = 0; c0 < k0; c0++)
                    cov[(newBaseCt + c0) * v2 + A[rb + c0] * v + nv]++;
            }

            int[] uncovList = new int[65536];
            int[] uncovPos = new int[totalPairs];
            for (int i = 0; i < totalPairs; i++) uncovPos[i] = -1;
            int uncovCnt = 0;
            // Only pairs in the new column k0 can be uncovered initially (seedMat is a verified CA!)
            int newStartIdx = numCT0 * v2;
            for (int i = newStartIdx; i < totalPairs; i++)
            {
                if (cov[i] == 0)
                {
                    if (uncovCnt >= uncovList.Length) Array.Resize(ref uncovList, uncovList.Length * 2);
                    uncovPos[i] = uncovCnt; uncovList[uncovCnt++] = i;
                }
            }

            inits[tid] = uncovCnt;
            int bestU = uncovCnt;
            int[] tabu = new int[N * k * v];
            int baseTenure = Math.Max(4, Math.Min(25, (N * k) / (v * 14)));
            int tenureMin = Math.Max(3, baseTenure - 3 + (tid % 5));
            int tenureSpan = 4 + (tid % 4) * 2;
            int iter = 0, stale = 0;

            while (uncovCnt > 0 && Volatile.Read(ref globalSolved) == 0)
            {
                if ((iter & 63) == 0 && sw.Elapsed.TotalSeconds >= seconds) break;
                iter++;

                int bestDelta = int.MaxValue, bestR = -1, bestC = -1, bestV = -1, tieCnt = 0;
                int scanLimit = k > 600 ? 2 : 5;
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
                            int c1Tri = c1 * (c1 - 1) / 2;
                            for (int oc = 0; oc < c1; oc++)
                            {
                                int ov = A[rb + oc];
                                int pid = (c1Tri + oc) * v2;
                                if (cov[pid + ov * v + a1] == 1) delta++;
                                if (cov[pid + ov * v + x1] == 0) delta--;
                            }
                            for (int oc = c1 + 1; oc < k; oc++)
                            {
                                int ov = A[rb + oc];
                                int pid = (oc * (oc - 1) / 2 + c1) * v2;
                                if (cov[pid + a1 * v + ov] == 1) delta++;
                                if (cov[pid + x1 * v + ov] == 0) delta--;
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
                            int c0Tri = c0 * (c0 - 1) / 2;
                            for (int oc = 0; oc < c0; oc++)
                            {
                                int ov = A[rb + oc];
                                int pid = (c0Tri + oc) * v2;
                                if (cov[pid + ov * v + a0] == 1) delta++;
                                if (cov[pid + ov * v + x0] == 0) delta--;
                            }
                            for (int oc = c0 + 1; oc < k; oc++)
                            {
                                int ov = A[rb + oc];
                                int pid = (oc * (oc - 1) / 2 + c0) * v2;
                                if (cov[pid + a0 * v + ov] == 1) delta++;
                                if (cov[pid + x0 * v + ov] == 0) delta--;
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
                int bTri = bestC * (bestC - 1) / 2;
                for (int oc = 0; oc < bestC; oc++)
                {
                    int ov = A[rbb + oc];
                    int pid = (bTri + oc) * v2;
                    int oldIdx = pid + ov * v + oldVal;
                    int newIdx = pid + ov * v + bestV;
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
                for (int oc = bestC + 1; oc < k; oc++)
                {
                    int ov = A[rbb + oc];
                    int pid = (oc * (oc - 1) / 2 + bestC) * v2;
                    int oldIdx = pid + oldVal * v + ov;
                    int newIdx = pid + bestV * v + ov;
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
                            int prb = kr * k, pTri = pc * (pc - 1) / 2;
                            for (int oc = 0; oc < pc; oc++)
                            {
                                int ov = A[prb + oc], pid = (pTri + oc) * v2;
                                int oi = pid + ov * v + po, ni = pid + ov * v + pn;
                                if (--cov[oi] == 0)
                                {
                                    if (uncovCnt >= uncovList.Length) Array.Resize(ref uncovList, uncovList.Length * 2);
                                    uncovPos[oi] = uncovCnt; uncovList[uncovCnt++] = oi;
                                }
                                if (cov[ni]++ == 0) { int p = uncovPos[ni], last = uncovList[--uncovCnt]; uncovList[p] = last; uncovPos[last] = p; uncovPos[ni] = -1; }
                            }
                            for (int oc = pc + 1; oc < k; oc++)
                            {
                                int ov = A[prb + oc], pid = (oc * (oc - 1) / 2 + pc) * v2;
                                int oi = pid + po * v + ov, ni = pid + pn * v + ov;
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
            if (uncovCnt == 0 && Interlocked.Exchange(ref globalSolved, 1) == 0)
            {
                byte[,] mat = new byte[N, k];
                for (int r = 0; r < N; r++) for (int c = 0; c < k; c++) mat[r, c] = A[r * k + c];
                sol = mat; wCov = cov; winS = tSeed; winIt = iter;
            }
        });

        sw.Stop();
        winCov = wCov;
        initMiss = inits.Min();
        bestMiss = bests.Min();
        elapsed = sw.Elapsed.TotalSeconds;
        winSeed = winS;
        winIter = winIt;
        return sol;
    }

    static void ClimbFixedN(string title, string rootFile, int v, int maxKCap, int secPerTry, int baseSeed, int maxColsToAdd = 80)
    {
        if (!File.Exists(rootFile)) { Console.WriteLine("MISSING SEED: " + rootFile); return; }
        Console.WriteLine("\n======================================================================");
        Console.WriteLine("{0} (seed={1}, v={2}, capK={3}, maxAdd={4})", title, rootFile, v, maxKCap, maxColsToAdd);
        int curN, curK, dc;
        byte[,] curMat = LoadArray(rootFile, v, out curN, out curK, out dc);
        long seedMiss;
        bool seedOk = VerifyT2(curMat, curN, curK, v, out seedMiss);
        Console.WriteLine("  Loaded {0}x{1} (dontCares={2}, seedVerify={3}, missing={4})", curN, curK, dc, seedOk, seedMiss);
        if (!seedOk) return;

        ushort[] curCov = BuildBaseCov(curMat, curN, curK, v);
        string curSource = Path.GetFileName(rootFile);
        int added = 0;
        while (curK < maxKCap && added < maxColsToAdd)
        {
            int targetK = curK + 1;
            if (EstFileBytes(curN, targetK, v) > 1038000) { Console.WriteLine("  [1 MiB size cap reached]"); break; }
            ushort[] nextCov;
            int im, bm, ws, wi; double el;
            var res = SolveOneFast(curMat, curCov, curN, curK, v, secPerTry, baseSeed + added * 100 + curN, out nextCov, out im, out bm, out el, out ws, out wi);
            if (res == null && bm <= 5)
            {
                Console.WriteLine("  [near miss={0}] Bonus 12s retry for CA({1}; 2, {2}, {3})...", bm, curN, targetK, v);
                res = SolveOneFast(curMat, curCov, curN, curK, v, 12, baseSeed + 500000 + added * 100 + curN, out nextCov, out im, out bm, out el, out ws, out wi);
            }
            if (res != null)
            {
                // Save & exact verify every step (fast in C#)
                string fn = Path.Combine(OutDir, string.Format("CA_{0}_2_{1}_{2}.txt", curN, targetK, v));
                long sz = SaveArray(fn, res, curN, targetK);
                if (sz >= 1048000)
                {
                    File.Delete(fn);
                    Console.WriteLine("  [Stopped before {0}: size {1} >= 1 MiB]", fn, sz);
                    break;
                }
                long miss;
                bool ok = VerifyT2(res, curN, targetK, v, out miss);
                Console.WriteLine("  >>> WORLD RECORD!! CA({0}; 2, {1}, {2}) in {3:F2}s (init={4}, seed={5}, iter={6}, {7}KB) Verify={8} <<<",
                    curN, targetK, v, el, im, ws, wi, sz / 1024, ok);
                if (!ok) { File.Delete(fn); Console.WriteLine("  [VERIFY FAILED - ABORTING SEED]"); break; }
                File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},wave15c_t2,{3},{4},{5:F3},{6}\n",
                    v, targetK, curN, curSource, ws, el, wi));
                curMat = res; curCov = nextCov; curK = targetK; curSource = Path.GetFileName(fn); added++;
            }
            else
            {
                Console.WriteLine("  MISS CA({0}; 2, {1}, {2}): init={3} -> bestMiss={4} ({5:F1}s)", curN, targetK, v, im, bm, el);
                Console.WriteLine("  [STOP total added={0}]", added);
                break;
            }
        }
        Console.WriteLine("  [DONE {0}: final CA({1}; 2, {2}, {3}), +{4} cols]", title, curN, curK, v, added);
    }

    static string BestExisting(int v, int N, string fallback)
    {
        var files = Directory.GetFiles(OutDir, string.Format("CA_{0}_2_*_{1}.txt", N, v));
        int bestK = -1; string bestPath = fallback;
        foreach (var f in files)
        {
            var parts = Path.GetFileNameWithoutExtension(f).Split('_');
            int k;
            if (parts.Length == 5 && int.TryParse(parts[3], out k) && k > bestK) { bestK = k; bestPath = f; }
        }
        return bestPath;
    }

    static void Main(string[] args)
    {
        Directory.CreateDirectory(OutDir);
        if (!File.Exists(LogCsv)) File.WriteAllText(LogCsv, "t,v,k,N,mode,base_file,seed,seconds,iterations\n");

        // 1. Massive v=12 Cor 4.3 bonanza (N=423, 424, 425, 431)
        ClimbFixedN("W15C-01: v=12 @ N=423 Cor 4.3",      "wave15c_seeds\\CA_423_2_728_12.txt",  12, 1200,  8, 1701000, 200);
        ClimbFixedN("W15C-02: v=12 @ N=424 continue",     BestExisting(12, 424, "wave15b_seeds\\CA_424_2_735_12.txt"), 12, 1200, 8, 1702000, 200);
        ClimbFixedN("W15C-03: v=12 @ N=425 continue",     BestExisting(12, 425, "wave15b_seeds\\CA_425_2_742_12.txt"), 12, 1200, 8, 1703000, 200);
        ClimbFixedN("W15C-04: v=12 @ N=431 Cor 4.3",      "wave15c_seeds\\CA_431_2_798_12.txt",  12, 1259,  8, 1704000, 250);

        // 2. Massive v=5 @ N=94 continuation (hit 2..10 iters/col!)
        ClimbFixedN("W15C-05: v=5  @ N=94  continue",     BestExisting(5, 94, "wave15b_seeds\\CA_94_2_1989_5.txt"), 5, 2849, 8, 1705000, 600);

        // 3. v=16 Wave 11 Cor 4.3 products (strict open-PR caps: N=645 <= 604, N=670 <= 645!)
        ClimbFixedN("W15C-06: v=16 @ N=645 W11 Cor 4.3",  "wave15c_seeds\\CA_645_2_578_16.txt",  16,  604, 10, 1706000,  26);
        ClimbFixedN("W15C-07: v=16 @ N=670 W11 Cor 4.3",  "wave15c_seeds\\CA_670_2_612_16.txt",  16,  645, 10, 1707000,  33);

        // 4. Quick probes on v=10, v=12@355, v=14@534..535
        ClimbFixedN("W15C-08: v=10 @ N=246",              "wave15c_seeds\\CA_246_2_205_10.txt",  10,  400,  6, 1708000,  25);
        ClimbFixedN("W15C-09: v=10 @ N=250",              "wave15c_seeds\\CA_250_2_207_10.txt",  10,  400,  6, 1709000,  25);
        ClimbFixedN("W15C-10: v=12 @ N=355",              "wave15c_seeds\\CA_355_2_274_12.txt",  12,  400,  6, 1710000,  25);
        ClimbFixedN("W15C-11: v=14 @ N=534",              "wave15c_seeds\\CA_534_2_446_14.txt",  14,  600,  8, 1711000,  25);
        ClimbFixedN("W15C-12: v=14 @ N=535",              "wave15c_seeds\\CA_535_2_449_14.txt",  14,  600,  8, 1712000,  25);

        Console.WriteLine("WAVE 15C T=2 DONE!");
    }
}
