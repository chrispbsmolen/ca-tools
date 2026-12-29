using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 15B: Ultra-Fast t=2 Tabu Column-Extension Sweep across 26 untapped pure-algebraic
// product seeds (v = 5, 7, 8, 9, 11, 12, 13, 16, 17, 19) + hot Wave 15 top-ups.
class Wave15B
{
    static readonly string OutDir = "wave15_records";
    static readonly string LogCsv = "wave15_records\\wave15b_t2_log.csv";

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

    static byte[,] SolveOne(byte[,] seedMat, int N0, int k0, int N, int v, int seconds, int baseSeed,
                            out int initMiss, out int bestMiss, out double elapsed, out int winSeed, out int winIter)
    {
        int k = k0 + 1;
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
        long totalPairsL = (long)numCT * v2;
        int totalPairs = (int)totalPairsL;
        int nThreads = totalPairsL > 25000000 ? 2 : (totalPairsL > 10000000 ? 4 : 8);
        int[] bests = new int[nThreads];
        int[] inits = new int[nThreads];

        Parallel.For(0, nThreads, tid =>
        {
            int tSeed = baseSeed + tid * 99991 + N * 131 + k * 37 + v * 7;
            var rng = new Random(tSeed);
            byte[] A = new byte[N * k];

            for (int r = 0; r < N0; r++)
                for (int c = 0; c < k0; c++)
                    A[r * k + c] = seedMat[r, c];

            bool[,] pcov = new bool[k0, v2];
            int[] rOrd = Enumerable.Range(0, N0).ToArray();
            for (int i = N0 - 1; i > 0; i--) { int j = rng.Next(i + 1); int t = rOrd[i]; rOrd[i] = rOrd[j]; rOrd[j] = t; }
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
            for (int r = N0; r < N; r++)
            {
                int rb = r * k;
                int bestValC = 0, bestM = -1, ties = 0;
                for (int val = 0; val < v; val++)
                {
                    int miss = 0;
                    for (int pc = 0; pc < k0; pc++) for (int pv = 0; pv < v; pv++) if (!pcov[pc, pv * v + val]) miss++;
                    if (miss > bestM) { bestM = miss; bestValC = val; ties = 1; }
                    else if (miss == bestM && rng.Next(++ties) == 0) bestValC = val;
                }
                A[rb + k0] = (byte)bestValC;
                for (int pc = 0; pc < k0; pc++)
                {
                    int chosen = rng.Next(v), cTies = 0;
                    for (int pv = 0; pv < v; pv++)
                        if (!pcov[pc, pv * v + bestValC]) { if (cTies == 0 || rng.Next(cTies + 1) == 0) chosen = pv; cTies++; }
                    A[rb + pc] = (byte)chosen;
                    pcov[pc, chosen * v + bestValC] = true;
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

    static long EstFileBytes(int N, int k, int v)
    {
        if (v <= 10) return (long)N * k * 2;
        return (long)N * k * (10 * 2 + (v - 10) * 3) / v;
    }

    static void Climb(string title, string rootFile, int v, int startN, int maxN, int maxKCap, int secPerTry, int baseSeed, int maxColsToAdd = 25)
    {
        if (!File.Exists(rootFile)) { Console.WriteLine("MISSING SEED: " + rootFile); return; }
        Console.WriteLine("\n======================================================================");
        Console.WriteLine("{0} (seed={1}, v={2}, N={3}..{4}, capK={5})", title, rootFile, v, startN, maxN, maxKCap);
        int curN, curK, dc;
        byte[,] curMat = LoadArray(rootFile, v, out curN, out curK, out dc);
        long seedMiss;
        bool seedOk = VerifyT2(curMat, curN, curK, v, out seedMiss);
        Console.WriteLine("  Loaded {0}x{1} (dontCares={2}, seedVerify={3}, missing={4})", curN, curK, dc, seedOk, seedMiss);
        if (!seedOk) return;

        string curSource = Path.GetFileName(rootFile);
        int added = 0;
        while (curK < maxKCap && added < maxColsToAdd)
        {
            int targetK = curK + 1;
            int minTryN = Math.Max(curN, startN);
            if (EstFileBytes(minTryN, targetK, v) > 1035000) { Console.WriteLine("  [1 MiB size cap reached]"); break; }
            bool advanced = false;
            for (int targetN = minTryN; targetN <= maxN; targetN++)
            {
                if (EstFileBytes(targetN, targetK, v) > 1035000) break;
                int im, bm, ws, wi; double el;
                var res = SolveOne(curMat, curN, curK, targetN, v, secPerTry, baseSeed + added * 100 + targetN, out im, out bm, out el, out ws, out wi);
                if (res == null && bm <= 5)
                {
                    Console.WriteLine("  [near miss={0}] Bonus 12s retry for CA({1}; 2, {2}, {3})...", bm, targetN, targetK, v);
                    res = SolveOne(curMat, curN, curK, targetN, v, 12, baseSeed + 500000 + added * 100 + targetN, out im, out bm, out el, out ws, out wi);
                }
                if (res != null)
                {
                    long miss;
                    bool ok = VerifyT2(res, targetN, targetK, v, out miss);
                    Console.WriteLine("  >>> WORLD RECORD!! CA({0}; 2, {1}, {2}) in {3:F2}s (init={4}, seed={5}, iter={6}) Verify={7} <<<",
                        targetN, targetK, v, el, im, ws, wi, ok);
                    if (ok)
                    {
                        string fn = Path.Combine(OutDir, string.Format("CA_{0}_2_{1}_{2}.txt", targetN, targetK, v));
                        long sz = SaveArray(fn, res, targetN, targetK);
                        if (sz >= 1048000)
                        {
                            File.Delete(fn);
                            Console.WriteLine("  [Deleted {0}: size {1} >= 1 MiB]", fn, sz);
                            return;
                        }
                        File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},wave15b_t2,{3},{4},{5:F3},{6}\n",
                            v, targetK, targetN, curSource, ws, el, wi));
                        curMat = res; curN = targetN; curK = targetK; curSource = Path.GetFileName(fn); added++;
                        advanced = true;
                        break;
                    }
                }
                else
                {
                    Console.WriteLine("  MISS CA({0}; 2, {1}, {2}): init={3} -> bestMiss={4} ({5:F1}s)", targetN, targetK, v, im, bm, el);
                }
            }
            if (!advanced) { Console.WriteLine("  [STOP total added={0}]", added); break; }
        }
    }

    static void Main(string[] args)
    {
        Directory.CreateDirectory(OutDir);
        if (!File.Exists(LogCsv)) File.WriteAllText(LogCsv, "t,v,k,N,mode,base_file,seed,seconds,iterations\n");

        // 1. Hot Wave 15 top-ups (near-misses=1..4 + v=7 intermediate rungs)
        Climb("W15B-01: v=5  @ N=78 topup",         "wave15_records\\CA_78_2_505_5.txt",   5,  78,  78,  524, 12, 1601000, 19);
        Climb("W15B-02: v=5  @ N=79 topup",         "wave15_records\\CA_79_2_521_5.txt",   5,  79,  79,  524, 12, 1602000,  3);
        Climb("W15B-03: v=7  @ N=112 topup",        "wave15_records\\CA_112_2_119_7.txt",  7, 112, 112,  124, 10, 1603000,  5);
        Climb("W15B-04: v=7  @ N=115 topup",        "wave15_records\\CA_115_2_123_7.txt",  7, 115, 115,  124, 10, 1604000,  1);
        Climb("W15B-05: v=3  @ N=27 topup",         "wave15_records\\CA_27_2_437_3.txt",   3,  27,  27,  480, 10, 1605000, 10);

        // 2. Untapped high-slack pure-algebraic products (v=7, 8, 9, 11, 13, 16, 17, 19!)
        Climb("W15B-06: v=7  @ N=91  rec-Bose",     "wave15b_seeds\\CA_91_2_63_7.txt",     7,  91,  91,  124,  5, 1606000, 20);
        Climb("W15B-07: v=8  @ N=120 rec-Bose",     "wave15b_seeds\\CA_120_2_80_8.txt",    8, 120, 120,  167,  5, 1607000, 25);
        Climb("W15B-08: v=8  @ N=191 W11 PCAxOA",   "wave15b_seeds\\CA_191_2_889_8.txt",   8, 191, 191,  895,  8, 1608000,  6);
        Climb("W15B-09: v=9  @ N=153 rec-Bose",     "wave15b_seeds\\CA_153_2_99_9.txt",    9, 153, 153,  296,  6, 1609000, 25);
        Climb("W15B-10: v=9  @ N=170 PCA prod",     "wave15b_seeds\\CA_170_2_109_9.txt",   9, 170, 170,  296,  6, 1610000, 25);
        Climb("W15B-11: v=11 @ N=231 rec-Bose",     "wave15b_seeds\\CA_231_2_143_11.txt", 11, 231, 231,  190,  7, 1611000, 25);
        Climb("W15B-12: v=11 @ N=240 rec-Bose",     "wave15b_seeds\\CA_240_2_144_11.txt", 11, 240, 240,  190,  7, 1612000, 25);

        // 3. v=13 algebraic product bonanza (7 seeds!)
        Climb("W15B-13: v=13 @ N=325 rec-Bose",     "wave15b_seeds\\CA_325_2_195_13.txt", 13, 325, 325, 1000,  8, 1613000, 25);
        Climb("W15B-14: v=13 @ N=336 rec-Bose",     "wave15b_seeds\\CA_336_2_196_13.txt", 13, 336, 336, 1000,  8, 1614000, 25);
        Climb("W15B-15: v=13 @ N=373 PCA x PCA",    "wave15b_seeds\\CA_373_2_251_13.txt", 13, 373, 373, 1000,  8, 1615000, 25);
        Climb("W15B-16: v=13 @ N=384 Cor 4.3",      "wave15b_seeds\\CA_384_2_252_13.txt", 13, 384, 384, 1000,  8, 1616000, 25);
        Climb("W15B-17: v=13 @ N=421 PCA x PCA",    "wave15b_seeds\\CA_421_2_323_13.txt", 13, 421, 421, 1000,  8, 1617000, 25);
        Climb("W15B-18: v=13 @ N=457 PCA prod",     "wave15b_seeds\\CA_457_2_437_13.txt", 13, 457, 457, 1000,  8, 1618000, 25);
        Climb("W15B-19: v=13 @ N=465 PCA prod",     "wave15b_seeds\\CA_465_2_450_13.txt", 13, 465, 465, 1000,  8, 1619000, 25);

        // 4. v=16 algebraic product bonanza (4 seeds, up to -14 rows!)
        Climb("W15B-20: v=16 @ N=496 rec-Bose",     "wave15b_seeds\\CA_496_2_288_16.txt", 16, 496, 496,  575,  8, 1620000, 25);
        Climb("W15B-21: v=16 @ N=510 rec-Bose",     "wave15b_seeds\\CA_510_2_289_16.txt", 16, 510, 510,  575,  8, 1621000, 25);
        Climb("W15B-22: v=16 @ N=525 PCA prod",     "wave15b_seeds\\CA_525_2_304_16.txt", 16, 525, 525,  575,  8, 1622000, 25);
        Climb("W15B-23: v=16 @ N=528 Cor 4.3",      "wave15b_seeds\\CA_528_2_323_16.txt", 16, 528, 528,  575,  8, 1623000, 25);

        // 5. v=17 algebraic product bonanza (3 seeds, up to -15 rows!)
        Climb("W15B-24: v=17 @ N=561 rec-Bose",     "wave15b_seeds\\CA_561_2_323_17.txt", 17, 561, 561, 1000,  8, 1624000, 25);
        Climb("W15B-25: v=17 @ N=576 rec-Bose",     "wave15b_seeds\\CA_576_2_324_17.txt", 17, 576, 576, 1000,  8, 1625000, 25);
        Climb("W15B-26: v=17 @ N=624 W11 PCAxOA",   "wave15b_seeds\\CA_624_2_362_17.txt", 17, 624, 624, 1000,  8, 1626000, 25);

        // 6. v=19 FIRST-EVER RECORDS (20th/21st alphabet! up to -20 rows!)
        Climb("W15B-27: v=19 @ N=703 rec-Bose",     "wave15b_seeds\\CA_703_2_399_19.txt", 19, 703, 703, 1000,  9, 1627000, 20);
        Climb("W15B-28: v=19 @ N=720 rec-Bose",     "wave15b_seeds\\CA_720_2_400_19.txt", 19, 720, 720, 1000,  9, 1628000, 20);

        // 7. v=12 & v=5 large Wave 11 products
        Climb("W15B-29: v=12 @ N=424 W11 Cor 4.3",  "wave15b_seeds\\CA_424_2_735_12.txt", 12, 424, 424,  950,  8, 1629000, 20);
        Climb("W15B-30: v=12 @ N=425 W11 Cor 4.3",  "wave15b_seeds\\CA_425_2_742_12.txt", 12, 425, 425,  950,  8, 1630000, 20);
        Climb("W15B-31: v=5  @ N=94  W11 Cor 4.3",  "wave15b_seeds\\CA_94_2_1989_5.txt",   5,  94,  94, 2849, 10, 1631000, 15);

        Console.WriteLine("WAVE 15B T=2 DONE!");
    }
}
