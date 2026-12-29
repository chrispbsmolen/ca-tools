using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 7 t=2 Solver: don't-care-safe loader + Focused Tabu column extension + downward N-polishing.
// Targets high-slack pure products (v=16, 19) and huge-jump starter cliffs (v=20, 22).
class Wave7T2
{
    static readonly string OutDir = "wave7_records";
    static readonly string LogCsv = "wave7_records\\wave7_t2_log.csv";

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

    static byte[,] SolveBU(byte[,] seedMat, int N0, int k0, int N, int k, int v, int seconds, int baseSeed,
                           out int initMiss, out int bestMiss, out double elapsed, out int winSeed, out int winIter)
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
        int nThreads = totalPairs > 32000000 ? 2 : (totalPairs > 18000000 ? 3 : (totalPairs > 10000000 ? 4 : 8));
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
                int scanLimit = (k <= 120 && N <= 900) ? 8 : ((k <= 420 && N <= 750) ? 4 : 2);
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

    static void ClimbCliff(string title, string rootFile, int v, int liveBest, int maxColsToAdd, int secPerTry, int baseSeed, bool polishDown)
    {
        Console.WriteLine("\n======================================================================");
        Console.WriteLine("{0} (seed={1}, v={2}, beating liveBest={3})", title, rootFile, v, liveBest);
        int curN, curK, dc;
        byte[,] curMat = LoadArray(rootFile, v, out curN, out curK, out dc);
        long seedMiss;
        bool seedOk = VerifyT2(curMat, curN, curK, v, out seedMiss);
        Console.WriteLine("  Loaded {0}x{1} (dontCares={2}, seedVerify={3}, missing={4})", curN, curK, dc, seedOk, seedMiss);
        if (!seedOk) { Console.WriteLine("  ABORT: seed did not verify!"); return; }

        string curSource = Path.GetFileName(rootFile);
        int maxN = liveBest - 1;

        for (int step = 0; step < maxColsToAdd; step++)
        {
            int targetK = curK + 1;
            bool advanced = false;

            for (int targetN = curN; targetN <= maxN; targetN++)
            {
                // Keep output safely < 1 MiB
                long estBytes = (long)targetN * targetK * (v >= 10 ? 3 : 2);
                if (estBytes > 990000) { Console.WriteLine("  [size cap] stopping at ~{0}KB", estBytes / 1024); return; }

                int im, bm, ws, wi; double el;
                var res = SolveBU(curMat, curN, curK, targetN, targetK, v, secPerTry, baseSeed + step * 100 + targetN, out im, out bm, out el, out ws, out wi);
                if (res == null && bm <= 4)
                {
                    Console.WriteLine("  [near miss={0}] Bonus 14s retry for CA({1}; 2, {2}, {3})...", bm, targetN, targetK, v);
                    res = SolveBU(curMat, curN, curK, targetN, targetK, v, 14, baseSeed + 500000 + step * 100 + targetN, out im, out bm, out el, out ws, out wi);
                }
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
                        File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},{3},wave7_t2,{4},{5},{6:F3},{7}\n",
                            v, targetK, targetN, liveBest, curSource, ws, el, wi));

                        // If we jumped ahead of curN while skipping, polish downward to find the tightest N!
                        int bestFoundN = targetN;
                        byte[,] bestFoundMat = res;
                        string bestFoundFile = Path.GetFileName(fn);
                        if (polishDown && targetN > curN + 1)
                        {
                            for (int dn = targetN - 1; dn >= curN; dn--)
                            {
                                int dim, dbm, dws, dwi; double del;
                                var dres = SolveBU(curMat, curN, curK, dn, targetK, v, secPerTry, baseSeed + 900000 + step * 100 + dn, out dim, out dbm, out del, out dws, out dwi);
                                if (dres != null && VerifyT2(dres, dn, targetK, v, out miss))
                                {
                                    Console.WriteLine("  >>> POLISHED DOWN!! CA({0}; 2, {1}, {2}) in {3:F2}s (seed={4}, iter={5}) (beats {6} by -{7} rows!) <<<",
                                        dn, targetK, v, del, dws, dwi, liveBest, liveBest - dn);
                                    string dfn = Path.Combine(OutDir, string.Format("CA_{0}_2_{1}_{2}.txt", dn, targetK, v));
                                    SaveArray(dfn, dres, dn, targetK);
                                    File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},{3},wave7_t2_polish,{4},{5},{6:F3},{7}\n",
                                        v, targetK, dn, liveBest, curSource, dws, del, dwi));
                                    bestFoundN = dn; bestFoundMat = dres; bestFoundFile = Path.GetFileName(dfn);
                                }
                                else
                                {
                                    Console.WriteLine("  [polish stop] CA({0}; 2, {1}, {2}) bestMiss={3} ({4:F1}s)", dn, targetK, v, dbm, del);
                                    break;
                                }
                            }
                        }
                        curMat = bestFoundMat; curN = bestFoundN; curK = targetK; curSource = bestFoundFile;
                        advanced = true;
                        break;
                    }
                }
                else
                {
                    Console.WriteLine("  CA({0}; 2, {1}, {2}): init={3} -> bestMiss={4} ({5:F1}s)", targetN, targetK, v, im, bm, el);
                    int gap = maxN - targetN;
                    if (gap > 20 && bm > 40) targetN += 5;
                    else if (gap > 12 && bm > 20) targetN += 3;
                    else if (gap > 6 && bm > 10) targetN += 1;
                }
            }
            if (!advanced) break;
        }
    }

    static void Main(string[] args)
    {
        Directory.CreateDirectory(OutDir);
        if (!File.Exists(LogCsv)) File.WriteAllText(LogCsv, "t,v,k,N,prev_best,mode,base_file,seed,seconds,iterations\n");

        if (args.Length > 0 && args[0] == "batch3_top")
        {
            ClimbCliff("TOP-1: t=2, v=4 (k>=888 @ N=53)",   "wave7_records\\CA_53_2_887_4.txt",   4, 54,  60, 6, 805000, false);
            ClimbCliff("TOP-2: t=2, v=5 (k>=1401 @ N=88)",  "wave7_records\\CA_88_2_1400_5.txt",  5, 89,  80, 8, 806000, false);
            ClimbCliff("TOP-3: t=2, v=7 (k>=947..1000 @ N=161)", "wave7_records\\CA_161_2_946_7.txt", 7, 162, 54, 7, 807000, false);
            Console.WriteLine("WAVE 7 BATCH 3 TOP DONE!");
            return;
        }

        if (args.Length > 0 && args[0] == "batch3")
        {
            ClimbCliff("B3-1:  t=2, v=7 (k>=897 @ N=161)",   "wave7_seeds\\CA_161_2_896_7.txt",  7, 162, 50, 7, 790000, false);
            ClimbCliff("B3-2:  t=2, v=5 (k>=253 @ N=69)",    "wave7_seeds\\CA_69_2_252_5.txt",   5, 70,  40, 6, 791000, false);
            ClimbCliff("B3-3:  t=2, v=4 (k>=508 @ N=51)",    "wave7_seeds\\CA_51_2_507_4.txt",   4, 52,  60, 6, 792000, false);
            ClimbCliff("B3-4:  t=2, v=5 (k>=321 @ N=74)",    "wave7_seeds\\CA_74_2_320_5.txt",   5, 75,  50, 6, 793000, false);
            ClimbCliff("B3-5:  t=2, v=9 (k>=311 @ N=206)",   "wave7_seeds\\CA_206_2_310_9.txt",  9, 207, 40, 7, 794000, false);
            ClimbCliff("B3-6:  t=2, v=4 (k>=827 @ N=52)",    "wave7_seeds\\CA_52_2_826_4.txt",   4, 53,  40, 6, 795000, false);
            ClimbCliff("B3-7:  t=2, v=4 (k>=848 @ N=53)",    "wave7_seeds\\CA_53_2_847_4.txt",   4, 54,  40, 6, 796000, false);
            ClimbCliff("B3-8:  t=2, v=4 (k>=877 @ N=54)",    "wave7_seeds\\CA_54_2_876_4.txt",   4, 55,  50, 6, 797000, false);
            ClimbCliff("B3-9:  t=2, v=7 (k>=712 @ N=151)",   "wave7_seeds\\CA_151_2_711_7.txt",  7, 152, 40, 7, 798000, false);
            ClimbCliff("B3-10: t=2, v=7 (k>=817 @ N=156)",   "wave7_seeds\\CA_156_2_816_7.txt",  7, 157, 40, 7, 799000, false);
            ClimbCliff("B3-11: t=2, v=8 (k>=753 @ N=187)",   "wave7_seeds\\CA_187_2_752_8.txt",  8, 188, 40, 7, 800000, false);
            ClimbCliff("B3-12: t=2, v=5 (k>=1351 @ N=88)",   "wave7_seeds\\CA_88_2_1350_5.txt",  5, 89,  50, 8, 801000, false);
            Console.WriteLine("WAVE 7 BATCH 3 DONE!");
            return;
        }

        if (args.Length > 0 && args[0] == "batch2")
        {
            ClimbCliff("B2-1:  t=2, v=7  (k>=506 < 135)",  "wave7_seeds\\CA_133_2_505_7.txt",   7,  135, 25, 6, 770000, true);
            ClimbCliff("B2-2:  t=2, v=7  (k>=569 < 145)",  "wave7_seeds\\CA_143_2_568_7.txt",   7,  145, 35, 6, 771000, true);
            ClimbCliff("B2-3:  t=2, v=9  (k>=997 < 229)",  "wave7_seeds\\CA_225_2_996_9.txt",   9,  229, 15, 8, 772000, true);
            ClimbCliff("B2-4:  t=2, v=9  (k>=1005 < 233)", "wave7_seeds\\CA_229_2_1004_9.txt",  9,  233, 15, 8, 773000, true);
            ClimbCliff("B2-5:  t=2, v=10 (k>=177 < 237)",  "wave7_seeds\\CA_232_2_176_10.txt",  10, 237, 15, 6, 774000, true);
            ClimbCliff("B2-6:  t=2, v=10 (k>=207 < 250)",  "wave7_seeds\\CA_247_2_206_10.txt",  10, 250, 8,  6, 775000, true);
            ClimbCliff("B2-7:  t=2, v=10 (k>=208 < 253)",  "wave7_seeds\\CA_250_2_207_10.txt",  10, 253, 8,  6, 776000, true);
            ClimbCliff("B2-8:  t=2, v=11 (k>=147 < 252)",  "wave7_seeds\\CA_246_2_146_11.txt",  11, 252, 15, 6, 777000, true);
            ClimbCliff("B2-9:  t=2, v=12 (k>=227 < 319)",  "wave7_seeds\\CA_312_2_226_12.txt",  12, 319, 8,  6, 778000, true);
            ClimbCliff("B2-10: t=2, v=12 (k>=228 < 326)",  "wave7_seeds\\CA_319_2_227_12.txt",  12, 326, 8,  6, 779000, true);
            ClimbCliff("B2-11: t=2, v=12 (k>=229 < 332)",  "wave7_seeds\\CA_326_2_228_12.txt",  12, 332, 8,  6, 780000, true);
            ClimbCliff("B2-12: t=2, v=13 (k>=198 < 354)",  "wave7_seeds\\CA_340_2_197_13.txt",  13, 354, 8,  6, 781000, true);
            ClimbCliff("B2-13: t=2, v=13 (k>=199 < 362)",  "wave7_seeds\\CA_354_2_198_13.txt",  13, 362, 12, 6, 782000, true);
            ClimbCliff("B2-14: t=2, v=13 (k>=253 < 385)",  "wave7_seeds\\CA_376_2_252_13.txt",  13, 385, 12, 7, 783000, true);
            ClimbCliff("B2-15: t=2, v=16 (k>=325 < 543)",  "wave7_seeds\\CA_532_2_324_16.txt",  16, 543, 10, 8, 784000, true);
            ClimbCliff("B2-16: t=2, v=16 (k>=345 < 550)",  "wave7_seeds\\CA_544_2_344_16.txt",  16, 550, 15, 8, 785000, true);
            Console.WriteLine("WAVE 7 BATCH 2 DONE!");
            return;
        }

        // Pure algebraic products (v=19, 16)
        ClimbCliff("W7-5: t=2, v=19 (k>=400 < 720)", "wave7_seeds\\CA_703_2_399_19.txt", 19, 720, 20, 12, 750000, true);
        ClimbCliff("W7-6: t=2, v=19 (k>=401 < 740)", "wave7_seeds\\CA_720_2_400_19.txt", 19, 740, 20, 12, 760000, true);
        ClimbCliff("W7-4: t=2, v=16 (k>=363 < 574)", "wave7_seeds\\CA_550_2_362_16.txt", 16, 574, 25, 10, 740000, true);

        Console.WriteLine("WAVE 7 T=2 PRODUCTS DONE!");
    }
}
