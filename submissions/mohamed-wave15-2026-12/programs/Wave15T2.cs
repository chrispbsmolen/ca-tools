using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 15 Ultra-Fast t=2 Focused Tabu Column-Extension Sweep across 35 fresh algebraic products
// and untouched frontier rungs (v = 3, 5, 6, 7, 10, 11, 12, 14), with strict open-PR ceilings.
class Wave15T2
{
    static readonly string OutDir = "wave15_records";
    static readonly string LogCsv = "wave15_records\\wave15_t2_log.csv";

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
        int totalPairs = numCT * v2;
        int nThreads = totalPairs > 30000000 ? 2 : (totalPairs > 14000000 ? 4 : 8);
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
            int baseTenure = Math.Max(4, Math.Min(22, (N * k) / (v * 14)));
            int tenureMin = Math.Max(3, baseTenure - 3 + (tid % 5));
            int tenureSpan = 4 + (tid % 4) * 2;
            int iter = 0, stale = 0;

            while (uncovCnt > 0 && Volatile.Read(ref globalSolved) == 0)
            {
                if ((iter & 127) == 0 && sw.Elapsed.TotalSeconds >= seconds) break;
                iter++;

                int bestDelta = int.MaxValue, bestR = -1, bestC = -1, bestV = -1, tieCnt = 0;
                int scanLimit = k > 600 ? 2 : 6;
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

    static void Climb(string title, string rootFile, int v, int maxN, int maxKCap, int secPerTry, int baseSeed, int maxColsToAdd = 35)
    {
        Console.WriteLine("\n======================================================================");
        Console.WriteLine("{0} (seed={1}, v={2}, maxN={3}, capK={4})", title, rootFile, v, maxN, maxKCap);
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
            if ((long)curN * targetK * (v >= 10 ? 3 : 2) > 1030000) { Console.WriteLine("  [1 MiB size cap reached]"); break; }
            bool advanced = false;
            for (int targetN = curN; targetN <= maxN; targetN++)
            {
                int im, bm, ws, wi; double el;
                var res = SolveOne(curMat, curN, curK, targetN, v, secPerTry, baseSeed + added * 100 + targetN, out im, out bm, out el, out ws, out wi);
                if (res == null && bm <= 3)
                {
                    Console.WriteLine("  [near miss={0}] Bonus 10s retry for CA({1}; 2, {2}, {3})...", bm, targetN, targetK, v);
                    res = SolveOne(curMat, curN, curK, targetN, v, 10, baseSeed + 500000 + added * 100 + targetN, out im, out bm, out el, out ws, out wi);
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
                        SaveArray(fn, res, targetN, targetK);
                        File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},wave15_t2,{3},{4},{5:F3},{6}\n",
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

        // 1. Fresh Wave 11 algebraic products (massive untapped slack & ultra-fast!)
        Climb("W15-01: v=5  @ N=57 (W11 prod)",    "wave15_seeds\\CA_57_2_71_5.txt",    5, 57,   89,  5, 1501000, 30);
        Climb("W15-02: v=5  @ N=78 (W11 prod)",    "wave15_seeds\\CA_78_2_486_5.txt",   5, 78,   524, 5, 1502000, 38);
        Climb("W15-03: v=5  @ N=79 (W11 prod)",    "wave15_seeds\\CA_79_2_507_5.txt",   5, 79,   524, 5, 1503000, 20);
        Climb("W15-04: v=5  @ N=69",               "wave15_seeds\\CA_69_2_252_5.txt",   5, 69,   263, 5, 1504000, 15);
        Climb("W15-05: v=7  @ N=97 (W11 prod)",    "wave15_seeds\\CA_97_2_71_7.txt",    7, 97,   124, 5, 1505000, 40);
        Climb("W15-06: v=7  @ N=112 (W11 prod)",   "wave15_seeds\\CA_112_2_111_7.txt",  7, 112,  124, 5, 1506000, 15);
        Climb("W15-07: v=7  @ N=115 (W11 prod)",   "wave15_seeds\\CA_115_2_112_7.txt",  7, 115,  124, 5, 1507000, 15);
        Climb("W15-08: v=7  @ N=120 (W11 prod)",   "wave15_seeds\\CA_120_2_136_7.txt",  7, 120,  151, 5, 1508000, 20);
        Climb("W15-09: v=14 @ N=398 (W11 prod!)",  "wave15_seeds\\CA_398_2_60_14.txt", 14, 398,  100, 6, 1509000, 30);

        // 2. v=6 ladder climb from our newly merged CA_102_2_216_6 (N=102..106!)
        Climb("W15-10: v=6  @ N=102..106 ladder",  "wave15_seeds\\CA_102_2_216_6.txt",  6, 106,  340, 5, 1510000, 45);

        // 3. First-ever v=11 targets (20th alphabet!) + v=10 + v=12
        Climb("W15-11: v=11 @ N=238 (20th alpha!)", "wave15_seeds\\CA_238_2_144_11.txt", 11, 238, 160, 6, 1511000, 15);
        Climb("W15-12: v=11 @ N=242 (20th alpha!)", "wave15_seeds\\CA_242_2_145_11.txt", 11, 242, 160, 6, 1512000, 15);
        Climb("W15-13: v=11 @ N=246 (20th alpha!)", "wave15_seeds\\CA_246_2_146_11.txt", 11, 246, 165, 6, 1513000, 15);
        Climb("W15-14: v=10 @ N=220",               "wave15_seeds\\CA_220_2_170_10.txt", 10, 220, 185, 5, 1514000, 10);
        Climb("W15-15: v=10 @ N=222",               "wave15_seeds\\CA_222_2_171_10.txt", 10, 222, 185, 5, 1515000, 10);
        Climb("W15-16: v=10 @ N=225",               "wave15_seeds\\CA_225_2_172_10.txt", 10, 225, 185, 5, 1516000, 10);
        Climb("W15-17: v=10 @ N=228",               "wave15_seeds\\CA_228_2_174_10.txt", 10, 228, 185, 5, 1517000, 10);
        Climb("W15-18: v=10 @ N=232",               "wave15_seeds\\CA_232_2_176_10.txt", 10, 232, 190, 5, 1518000, 10);
        Climb("W15-19: v=12 @ N=276",               "wave15_seeds\\CA_276_2_57_12.txt",  12, 276,  70, 5, 1519000, 10);
        Climb("W15-20: v=12 @ N=283",               "wave15_seeds\\CA_283_2_59_12.txt",  12, 283,  80, 5, 1520000, 10);
        Climb("W15-21: v=12 @ N=295",               "wave15_seeds\\CA_295_2_107_12.txt", 12, 295, 120, 5, 1521000, 10);

        // 4. Ultra-fast untouched v=3 products
        Climb("W15-22: v=3  @ N=24",                "wave15_seeds\\CA_24_2_209_3.txt",    3, 24,  240, 4, 1522000, 25);
        Climb("W15-23: v=3  @ N=25",                "wave15_seeds\\CA_25_2_220_3.txt",    3, 25,  287, 4, 1523000, 30);
        Climb("W15-24: v=3  @ N=26",                "wave15_seeds\\CA_26_2_296_3.txt",    3, 26,  434, 4, 1524000, 30);
        Climb("W15-25: v=3  @ N=27",                "wave15_seeds\\CA_27_2_436_3.txt",    3, 27,  480, 4, 1525000, 25);
        Climb("W15-26: v=3  @ N=29",                "wave15_seeds\\CA_29_2_610_3.txt",    3, 29,  700, 4, 1526000, 25);
        Climb("W15-27: v=3  @ N=31",                "wave15_seeds\\CA_31_2_1252_3.txt",   3, 31, 1400, 5, 1527000, 25);
        Climb("W15-28: v=3  @ N=32",                "wave15_seeds\\CA_32_2_1447_3.txt",   3, 32, 1600, 5, 1528000, 25);

        Console.WriteLine("WAVE 15 T=2 DONE!");
    }
}
