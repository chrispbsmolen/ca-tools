using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 8 Fixed-N (+0 rows) Focused Tabu Column-Extension Sweep across v = 3, 4, 5, 7, 9.
class Wave8FixedN
{
    static readonly string OutDir = "wave8_records";
    static readonly string LogCsv = "wave8_records\\wave8_log.csv";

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

    static byte[,] SolveFixedN(byte[,] seedMat, int N, int k0, int v, int seconds, int baseSeed,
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
        int totalPairs = numCT * v2;
        int nThreads = totalPairs > 35000000 ? 2 : (totalPairs > 18000000 ? 3 : (totalPairs > 10000000 ? 4 : 8));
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

            // Greedy initialization of the new column k0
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
                int scanLimit = (k <= 400 && N <= 250) ? 5 : 2;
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

    static void ClimbFixedN(string title, string rootFile, int v, int maxKCap, int secPerTry, int baseSeed)
    {
        Console.WriteLine("\n======================================================================");
        Console.WriteLine("{0} (seed={1}, v={2}, capK={3})", title, rootFile, v, maxKCap);
        int curN, curK, dc;
        byte[,] curMat = LoadArray(rootFile, v, out curN, out curK, out dc);
        long seedMiss;
        bool seedOk = VerifyT2(curMat, curN, curK, v, out seedMiss);
        Console.WriteLine("  Loaded {0}x{1} (dontCares={2}, seedVerify={3}, missing={4})", curN, curK, dc, seedOk, seedMiss);
        if (!seedOk) return;

        string curSource = Path.GetFileName(rootFile);
        int added = 0;
        while (curK < maxKCap)
        {
            int targetK = curK + 1;
            if ((long)curN * targetK * 2 > 980000) { Console.WriteLine("  [size cap] stopping at k={0}", curK); break; }

            int im, bm, ws, wi; double el;
            var res = SolveFixedN(curMat, curN, curK, v, secPerTry, baseSeed + added * 100 + curN, out im, out bm, out el, out ws, out wi);
            if (res == null && bm <= 4)
            {
                Console.WriteLine("  [near miss={0}] Bonus 14s retry for CA({1}; 2, {2}, {3})...", bm, curN, targetK, v);
                res = SolveFixedN(curMat, curN, curK, v, 14, baseSeed + 500000 + added * 100 + curN, out im, out bm, out el, out ws, out wi);
            }
            if (res != null)
            {
                long miss;
                bool ok = VerifyT2(res, curN, targetK, v, out miss);
                Console.WriteLine("  >>> WORLD RECORD!! CA({0}; 2, {1}, {2}) in {3:F2}s (init={4}, seed={5}, iter={6}) Verify={7} <<<",
                    curN, targetK, v, el, im, ws, wi, ok);
                if (ok)
                {
                    string fn = Path.Combine(OutDir, string.Format("CA_{0}_2_{1}_{2}.txt", curN, targetK, v));
                    SaveArray(fn, res, curN, targetK);
                    File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},wave8_fixedN,{3},{4},{5:F3},{6}\n",
                        v, targetK, curN, curSource, ws, el, wi));
                    curMat = res; curK = targetK; curSource = Path.GetFileName(fn); added++;
                }
                else break;
            }
            else
            {
                Console.WriteLine("  STOP CA({0}; 2, {1}, {2}): init={3} -> bestMiss={4} ({5:F1}s) [total added={6}]", curN, targetK, v, im, bm, el, added);
                break;
            }
        }
    }

    static void Main()
    {
        Directory.CreateDirectory(OutDir);
        if (!File.Exists(LogCsv)) File.WriteAllText(LogCsv, "t,v,k,N,mode,base_file,seed,seconds,iterations\n");

        // v=3 ultra-fast ladders
        ClimbFixedN("W8-1:  v=3 @ N=32",  "wave8_seeds\\CA_32_2_1447_3.txt",  3, 1750, 7, 910000);
        ClimbFixedN("W8-2:  v=3 @ N=31",  "wave8_seeds\\CA_31_2_1252_3.txt",  3, 1446, 7, 911000);
        ClimbFixedN("W8-3:  v=3 @ N=30",  "wave8_seeds\\CA_30_2_975_3.txt",   3, 1251, 6, 912000);
        ClimbFixedN("W8-4:  v=3 @ N=29",  "wave8_seeds\\CA_29_2_610_3.txt",   3, 974,  6, 913000);
        ClimbFixedN("W8-6:  v=3 @ N=27",  "wave8_seeds\\CA_27_2_436_3.txt",   3, 448,  6, 915000);
        ClimbFixedN("W8-7:  v=3 @ N=26",  "wave8_seeds\\CA_26_2_296_3.txt",   3, 435,  6, 916000);
        ClimbFixedN("W8-8:  v=3 @ N=25",  "wave8_seeds\\CA_25_2_220_3.txt",   3, 295,  6, 917000);
        ClimbFixedN("W8-9:  v=3 @ N=23",  "wave8_seeds\\CA_23_2_138_3.txt",   3, 208,  6, 918000);

        // v=4 ladders (capped strictly below our PR #444 k=512 at N=51)
        ClimbFixedN("W8-10: v=4 @ N=48",  "wave8_seeds\\CA_48_2_433_4.txt",   4, 457,  6, 919000);
        ClimbFixedN("W8-11: v=4 @ N=49",  "wave8_seeds\\CA_49_2_458_4.txt",   4, 473,  6, 920000);
        ClimbFixedN("W8-12: v=4 @ N=50",  "wave8_seeds\\CA_50_2_474_4.txt",   4, 507,  6, 921000);

        // v=5 wide ladders (N=87 capped <=1350 so disjoint from PR #444 N=88; N=93 wide open!)
        ClimbFixedN("W8-13: v=5 @ N=87",  "wave8_seeds\\CA_87_2_1320_5.txt",  5, 1350, 7, 922000);
        ClimbFixedN("W8-14: v=5 @ N=93",  "wave8_seeds\\CA_93_2_1835_5.txt",  5, 2050, 9, 923000);

        // v=7 wide ladders (strictly capped below PR #444 neighbors!)
        ClimbFixedN("W8-15: v=7 @ N=142", "wave8_seeds\\CA_142_2_554_7.txt",  7, 568,  6, 924000);
        ClimbFixedN("W8-16: v=7 @ N=145", "wave8_seeds\\CA_145_2_640_7.txt",  7, 657,  6, 925000);
        ClimbFixedN("W8-17: v=7 @ N=146", "wave8_seeds\\CA_146_2_658_7.txt",  7, 671,  6, 926000);
        ClimbFixedN("W8-18: v=7 @ N=150", "wave8_seeds\\CA_150_2_693_7.txt",  7, 711,  6, 927000);
        ClimbFixedN("W8-19: v=7 @ N=153", "wave8_seeds\\CA_153_2_756_7.txt",  7, 776,  7, 928000);
        ClimbFixedN("W8-20: v=7 @ N=154", "wave8_seeds\\CA_154_2_777_7.txt",  7, 799,  7, 929000);

        // v=9 wide ladder
        ClimbFixedN("W8-21: v=9 @ N=241", "wave8_seeds\\CA_241_2_1026_9.txt", 9, 1091, 8, 930000);

        Console.WriteLine("WAVE 8 FIXED-N DONE!");
    }
}
