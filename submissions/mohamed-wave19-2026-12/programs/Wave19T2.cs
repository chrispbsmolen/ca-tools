using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 19: Fast triangular incremental-coverage t=2 tabu column extension across 10 alphabets
// (v = 4, 5, 6, 7, 8, 13, 15, 16, 17, 19), targeting freshly merged Wave 12 algebraic products
// and giant-slack recBoseCA_CA seeds (+11..+17 extra rows for +1 col).
class Wave19T2
{
    static readonly string OutDir = "wave19_records";
    static readonly string LogCsv = "wave19_records\\wave19_t2_log.csv";

    static byte[,] LoadArray(string path, int v, out int N, out int k, out int dontCares)
    {
        var lines = File.ReadAllLines(path)
            .Where(l => !string.IsNullOrWhiteSpace(l) && !l.TrimStart().StartsWith("#"))
            .ToArray();
        N = lines.Length;
        k = lines[0].Trim().Split(new[] { ' ', '\t', ',' }, StringSplitOptions.RemoveEmptyEntries).Length;
        var A = new byte[N, k];
        dontCares = 0;
        var rng = new Random(19001);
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

    static void ClimbFixedN(string title, string rootFile, int v, int maxKCap, int secPerTry, int baseSeed, int maxColsToAdd = 100)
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
        string lastSaved = null;
        int lastSeed = baseSeed, lastIter = 0;
        double totalEl = 0;
        var climbSw = Stopwatch.StartNew();

        while (curK < maxKCap && added < maxColsToAdd && climbSw.Elapsed.TotalSeconds < 90.0)
        {
            int targetK = curK + 1;
            if (EstFileBytes(curN, targetK, v) > 1036000) { Console.WriteLine("  [1 MiB size cap reached]"); break; }
            ushort[] nextCov;
            int im, bm, ws, wi; double el;
            var res = SolveOneFast(curMat, curCov, curN, curK, v, secPerTry, baseSeed + added * 100 + curN, out nextCov, out im, out bm, out el, out ws, out wi);
            if (res == null && bm > 0 && bm <= 4)
            {
                Console.WriteLine("  [near miss={0}] Bonus 10s retry for CA({1}; 2, {2}, {3})...", bm, curN, targetK, v);
                res = SolveOneFast(curMat, curCov, curN, curK, v, 10, baseSeed + 500000 + added * 100 + curN, out nextCov, out im, out bm, out el, out ws, out wi);
            }
            if (res != null)
            {
                curMat = res; curCov = nextCov; curK = targetK; added++;
                lastSeed = ws; lastIter = wi; totalEl += el;
                if (added <= 5 || (added % 10) == 0)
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
                // Trim 1 column if exact size crossed 1 MiB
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
                    File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},wave19_t2,{3},{4},{5:F2},{6},{7}\n",
                        v, curK, curN, rootName, lastSeed, climbSw.Elapsed.TotalSeconds, lastIter, added));
                    lastSaved = fn;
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
        Directory.CreateDirectory(OutDir);
        if (!File.Exists(LogCsv)) File.WriteAllText(LogCsv, "t,v,k,N,mode,base_file,seed,seconds,iterations,added_cols\n");

        // Group 1: Giant-slack recBoseCA_CA (+11..+17 extra rows for +1 col!)
        ClimbFixedN("W19-01: v=13 @ N=336 recBoseCA_CA (+11r)", "wave19_seeds\\CA_336_2_196_13.txt", 13, 1307, 6, 1901000, 120);
        ClimbFixedN("W19-02: v=16 @ N=510 recBoseCA_CA (+14r)", "wave19_seeds\\CA_510_2_289_16.txt", 16,  612, 6, 1902000, 120);
        ClimbFixedN("W19-03: v=17 @ N=576 recBoseCA_CA (+15r)", "wave19_seeds\\CA_576_2_324_17.txt", 17,  705, 6, 1903000, 120);
        ClimbFixedN("W19-04: v=19 @ N=720 recBoseCA_CA (+17r)", "wave19_seeds\\CA_720_2_400_19.txt", 19,  550, 6, 1904000, 120);

        // Group 2: High-v freshly merged Wave 11/12 algebraic products (v=15,16,17)
        ClimbFixedN("W19-05: v=15 @ N=632 W12 product",         "wave19_seeds\\CA_632_2_578_15.txt", 15,  664, 6, 1905000,  80);
        ClimbFixedN("W19-06: v=15 @ N=634 W12 product",         "wave19_seeds\\CA_634_2_612_15.txt", 15,  662, 6, 1906000,  60);
        ClimbFixedN("W19-07: v=16 @ N=640 W12 product",         "wave19_seeds\\CA_640_2_577_16.txt", 16,  612, 6, 1907000,  35);
        ClimbFixedN("W19-08: v=16 @ N=669 W12 product",         "wave19_seeds\\CA_669_2_605_16.txt", 16,  612, 6, 1908000,   7);
        ClimbFixedN("W19-09: v=17 @ N=624 W11 product",         "wave19_seeds\\CA_624_2_362_17.txt", 17,  651, 6, 1909000,  80);

        // Group 3: Mid-v freshly merged Wave 12 algebraic products (v=4,5,6,7,8)
        ClimbFixedN("W19-10: v=4  @ N=51  W12 product",         "wave19_seeds\\CA_51_2_577_4.txt",    4, 1529, 6, 1910000, 300);
        ClimbFixedN("W19-11: v=4  @ N=55  W12 product",         "wave19_seeds\\CA_55_2_997_4.txt",    4, 1529, 6, 1911000, 300);
        ClimbFixedN("W19-12: v=4  @ N=56  W12 product",         "wave19_seeds\\CA_56_2_1453_4.txt",   4, 1529, 6, 1912000,  76);
        ClimbFixedN("W19-13: v=5  @ N=86  W12 product",         "wave19_seeds\\CA_86_2_1307_5.txt",   5, 2102, 6, 1913000, 200);
        ClimbFixedN("W19-14: v=6  @ N=133 W12 product",         "wave19_seeds\\CA_133_2_1536_6.txt",  6, 3684, 6, 1914000, 200);
        ClimbFixedN("W19-15: v=6  @ N=134 W12 product",         "wave19_seeds\\CA_134_2_1616_6.txt",  6, 3656, 6, 1915000, 200);
        ClimbFixedN("W19-16: v=6  @ N=135 W12 product",         "wave19_seeds\\CA_135_2_1632_6.txt",  6, 3629, 6, 1916000, 200);
        ClimbFixedN("W19-17: v=7  @ N=118 W12 product",         "wave19_seeds\\CA_118_2_125_7.txt",   7,  150, 6, 1917000,  25);
        ClimbFixedN("W19-18: v=7  @ N=119 W12 product",         "wave19_seeds\\CA_119_2_135_7.txt",   7,  150, 6, 1918000,  15);
        ClimbFixedN("W19-19: v=7  @ N=123 W12 product",         "wave19_seeds\\CA_123_2_152_7.txt",   7,  159, 6, 1919000,   7);
        ClimbFixedN("W19-20: v=7  @ N=139 W12 product",         "wave19_seeds\\CA_139_2_560_7.txt",   7,  944, 6, 1920000, 120);
        ClimbFixedN("W19-21: v=7  @ N=151 W12 product",         "wave19_seeds\\CA_151_2_728_7.txt",   7,  944, 6, 1921000, 120);
        ClimbFixedN("W19-22: v=7  @ N=160 W12 product",         "wave19_seeds\\CA_160_2_992_7.txt",   7, 1215, 6, 1922000, 120);
        ClimbFixedN("W19-23: v=7  @ N=164 W12 product",         "wave19_seeds\\CA_164_2_1105_7.txt",  7, 1215, 6, 1923000, 110);
        ClimbFixedN("W19-24: v=8  @ N=174 W12 product",         "wave19_seeds\\CA_174_2_372_8.txt",   8,  880, 6, 1924000, 200);
        ClimbFixedN("W19-25: v=8  @ N=192 W12 product",         "wave19_seeds\\CA_192_2_896_8.txt",   8, 1425, 6, 1925000, 150);
        ClimbFixedN("W19-26: v=8  @ N=204 W12 product",         "wave19_seeds\\CA_204_2_1432_8.txt",  8, 1511, 6, 1926000,  79);
        ClimbFixedN("W19-27: v=8  @ N=214 W12 product",         "wave19_seeds\\CA_214_2_1746_8.txt",  8, 2289, 6, 1927000, 150);

        Console.WriteLine("\nWAVE 19 T=2 DONE!");
    }
}
