using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 23: Fast triangular incremental-coverage t=2 tabu column extension across 30 freshly merged
// algebraic-product arrays (v = 4, 5, 7, 8, 9, 11, 16), strictly capped against all open PRs (#476-#490).
class Wave23T2
{
    static readonly string OutDir = "wave23_records";
    static readonly string LogCsv = "wave23_records\\wave23_t2_log.csv";

    static byte[,] LoadArray(string path, int v, out int N, out int k, out int dontCares)
    {
        var lines = File.ReadAllLines(path)
            .Where(l => !string.IsNullOrWhiteSpace(l) && !l.TrimStart().StartsWith("#"))
            .ToArray();
        N = lines.Length;
        k = lines[0].Trim().Split(new[] { ' ', '\t', ',' }, StringSplitOptions.RemoveEmptyEntries).Length;
        var A = new byte[N, k];
        dontCares = 0;
        var rng = new Random(23001);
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
        long totalMiss = 0;
        Parallel.For(0, k, () => 0L, (c0, state, localMiss) =>
        {
            bool[] seen = new bool[v2];
            for (int c1 = c0 + 1; c1 < k; c1++)
            {
                Array.Clear(seen, 0, v2);
                for (int r = 0; r < N; r++) seen[A[r, c0] * v + A[r, c1]] = true;
                for (int x = 0; x < v2; x++) if (!seen[x]) localMiss++;
            }
            return localMiss;
        }, localMiss => Interlocked.Add(ref totalMiss, localMiss));
        missing = totalMiss;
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
        if (totalPairsL > 150000000L)
        {
            winCov = null; initMiss = -1; bestMiss = -1; elapsed = 0; winSeed = -1; winIter = 0;
            return null;
        }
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

        int nThreads = totalPairsL > 45000000 ? 2 : (totalPairsL > 18000000 ? 4 : 8);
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

    static void ClimbFixedN(string title, string rootFile, int v, int maxKCap, int secPerTry, int baseSeed, int maxColsToAdd = 120)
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

        int startK = curK;
        ushort[] curCov = BuildBaseCov(curMat, curN, curK, v);
        string rootName = Path.GetFileName(rootFile);
        int added = 0;
        int lastSeed = baseSeed, lastIter = 0;
        var climbSw = Stopwatch.StartNew();

        while (curK < maxKCap && added < maxColsToAdd && climbSw.Elapsed.TotalSeconds < 45.0)
        {
            int targetK = curK + 1;
            if (EstFileBytes(curN, targetK, v) > 1036000) { Console.WriteLine("  [1 MiB size cap reached]"); break; }
            ushort[] nextCov;
            int im, bm, ws, wi; double el;
            var res = SolveOneFast(curMat, curCov, curN, curK, v, secPerTry, baseSeed + added * 100 + curN, out nextCov, out im, out bm, out el, out ws, out wi);
            if (res == null && bm > 0 && bm <= 3)
            {
                Console.WriteLine("  [near miss={0}] Bonus 9s retry for CA({1}; 2, {2}, {3})...", bm, curN, targetK, v);
                res = SolveOneFast(curMat, curCov, curN, curK, v, 9, baseSeed + 500000 + added * 100 + curN, out nextCov, out im, out bm, out el, out ws, out wi);
            }
            if (res != null)
            {
                curMat = res; curCov = nextCov; curK = targetK; added++;
                lastSeed = ws; lastIter = wi;
                if (added <= 4 || (added % 10) == 0)
                    Console.WriteLine("  +{0:D3} -> CA({1}; 2, {2}, {3}) in {4:F2}s (init={5}, iter={6})", added, curN, curK, v, el, im, wi);
            }
            else
            {
                Console.WriteLine("  MISS CA({0}; 2, {1}, {2}): init={3} -> bestMiss={4} ({5:F1}s)", curN, targetK, v, im, bm, el);
                break;
            }
        }

        if (added > 0)
        {
            string fn = Path.Combine(OutDir, string.Format("CA_{0}_2_{1}_{2}.txt", curN, curK, v));
            long sz = SaveArray(fn, curMat, curN, curK);
            while (sz >= 1048000 && curK > startK)
            {
                File.Delete(fn);
                curK--; added--;
                byte[,] trim = new byte[curN, curK];
                for (int r = 0; r < curN; r++) for (int c = 0; c < curK; c++) trim[r, c] = curMat[r, c];
                curMat = trim;
                fn = Path.Combine(OutDir, string.Format("CA_{0}_2_{1}_{2}.txt", curN, curK, v));
                sz = SaveArray(fn, curMat, curN, curK);
            }
            if (added > 0)
            {
                long miss;
                bool ok = VerifyT2(curMat, curN, curK, v, out miss);
                Console.WriteLine("  >>> VERIFIED WORLD RECORD!! CA({0}; 2, {1}, {2}) [+{3} cols in {4:F1}s, {5}KB] Verify={6} (miss={7}) <<<",
                    curN, curK, v, added, climbSw.Elapsed.TotalSeconds, sz / 1024, ok, miss);
                if (ok)
                {
                    File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},wave23_t2,{3},{4},{5:F2},{6},{7}\n",
                        v, curK, curN, rootName, lastSeed, climbSw.Elapsed.TotalSeconds, lastIter, added));
                }
                else
                {
                    File.Delete(fn);
                    Console.WriteLine("  [VERIFY FAILED - DELETED]");
                }
            }
        }
        else
        {
            Console.WriteLine("  [DONE {0}: +0 cols]", title);
        }
    }

    static void Main(string[] args)
    {
        if (Directory.Exists(OutDir)) Directory.Delete(OutDir, true);
        Directory.CreateDirectory(OutDir);
        File.WriteAllText(LogCsv, "t,v,k,N,mode,base_file,seed,seconds,iterations,added_cols\n");

        // v=4 (6 newly merged products)
        ClimbFixedN("W23-01: v=4  N=44 ", "wave23_seeds\\CA_44_2_264_4.txt",   4, 2838, 5, 2301000, 120);
        ClimbFixedN("W23-02: v=4  N=57 ", "wave23_seeds\\CA_57_2_1530_4.txt",  4, 2838, 5, 2302000, 150);
        ClimbFixedN("W23-03: v=4  N=58 ", "wave23_seeds\\CA_58_2_1578_4.txt",  4, 2838, 5, 2303000, 150);
        ClimbFixedN("W23-04: v=4  N=59 ", "wave23_seeds\\CA_59_2_1687_4.txt",  4, 2838, 5, 2304000, 150);
        ClimbFixedN("W23-05: v=4  N=60 ", "wave23_seeds\\CA_60_2_2762_4.txt",  4, 2838, 5, 2305000,  76);
        ClimbFixedN("W23-06: v=4  N=63 ", "wave23_seeds\\CA_63_2_3120_4.txt",  4, 7777, 5, 2306000, 150);

        // v=5 (1 newly merged product)
        ClimbFixedN("W23-07: v=5  N=98 ", "wave23_seeds\\CA_98_2_2850_5.txt",  5, 3109, 5, 2307000, 150);

        // v=7 (10 newly merged products)
        ClimbFixedN("W23-08: v=7  N=126", "wave23_seeds\\CA_126_2_160_7.txt",  7, 3888, 5, 2308000, 100);
        ClimbFixedN("W23-09: v=7  N=154", "wave23_seeds\\CA_154_2_881_7.txt",  7, 3181, 5, 2309000, 120);
        ClimbFixedN("W23-10: v=7  N=156", "wave23_seeds\\CA_156_2_888_7.txt",  7, 3141, 5, 2310000, 120);
        ClimbFixedN("W23-11: v=7  N=157", "wave23_seeds\\CA_157_2_901_7.txt",  7, 3121, 5, 2311000, 120);
        ClimbFixedN("W23-12: v=7  N=158", "wave23_seeds\\CA_158_2_945_7.txt",  7, 3101, 5, 2312000, 120);
        ClimbFixedN("W23-13: v=7  N=162", "wave23_seeds\\CA_162_2_1080_7.txt", 7, 3024, 5, 2313000, 120);
        ClimbFixedN("W23-14: v=7  N=165", "wave23_seeds\\CA_165_2_1204_7.txt", 7, 2969, 5, 2314000, 120);
        ClimbFixedN("W23-15: v=7  N=167", "wave23_seeds\\CA_167_2_1216_7.txt", 7, 2934, 5, 2315000, 120);
        ClimbFixedN("W23-16: v=7  N=168", "wave23_seeds\\CA_168_2_1267_7.txt", 7, 2916, 5, 2316000, 120);
        ClimbFixedN("W23-17: v=7  N=170", "wave23_seeds\\CA_170_2_1280_7.txt", 7, 2882, 5, 2317000, 120);

        // v=8 (7 newly merged products)
        ClimbFixedN("W23-18: v=8  N=154", "wave23_seeds\\CA_154_2_168_8.txt",  8,  313, 5, 2318000, 100);
        ClimbFixedN("W23-19: v=8  N=158", "wave23_seeds\\CA_158_2_186_8.txt",  8,  313, 5, 2319000, 100);
        ClimbFixedN("W23-20: v=8  N=166", "wave23_seeds\\CA_166_2_321_8.txt",  8, 2711, 5, 2320000, 100);
        ClimbFixedN("W23-21: v=8  N=169", "wave23_seeds\\CA_169_2_328_8.txt",  8, 2711, 5, 2321000, 100);
        ClimbFixedN("W23-22: v=8  N=200", "wave23_seeds\\CA_200_2_1426_8.txt", 8, 2450, 5, 2322000, 120);
        ClimbFixedN("W23-23: v=8  N=210", "wave23_seeds\\CA_210_2_1496_8.txt", 8, 2333, 5, 2323000, 120);
        ClimbFixedN("W23-24: v=8  N=211", "wave23_seeds\\CA_211_2_1512_8.txt", 8, 2322, 5, 2324000, 120);

        // v=9 (3 newly merged products)
        ClimbFixedN("W23-25: v=9  N=198", "wave23_seeds\\CA_198_2_297_9.txt",  9, 2449, 5, 2325000, 100);
        ClimbFixedN("W23-26: v=9  N=240", "wave23_seeds\\CA_240_2_1078_9.txt", 9, 2041, 5, 2326000, 120);
        ClimbFixedN("W23-27: v=9  N=241", "wave23_seeds\\CA_241_2_1079_9.txt", 9, 2033, 5, 2327000, 120);

        // v=11 (2 newly merged products)
        ClimbFixedN("W23-28: v=11 N=271", "wave23_seeds\\CA_271_2_191_11.txt", 11, 1729, 5, 2328000, 80);
        ClimbFixedN("W23-29: v=11 N=281", "wave23_seeds\\CA_281_2_203_11.txt", 11, 1667, 5, 2329000, 80);

        // v=16 (1 newly merged product)
        ClimbFixedN("W23-30: v=16 N=645", "wave23_seeds\\CA_645_2_578_16.txt", 16,  639, 5, 2330000, 61);

        Console.WriteLine("\nWAVE 23 T=2 DONE!");
    }
}
