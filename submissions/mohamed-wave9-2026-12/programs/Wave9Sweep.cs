using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 9 Fixed-N & Short-Ladder Focused Tabu Column-Extension Sweep (v = 3, 4, 5, 7, 8, 9).
// Handles ultra-wide v=3 arrays up to k=4000 cleanly within RAM limits.
class Wave9Sweep
{
    static readonly string OutDir = "wave9_records";
    static readonly string LogCsv = "wave9_records\\wave9_log.csv";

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
        int nThreads = totalPairs > 35000000 ? 2 : (totalPairs > 18000000 ? 3 : (totalPairs > 10000000 ? 4 : 8));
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

    static void Climb(string title, string rootFile, int v, int maxN, int maxKCap, int secPerTry, int baseSeed)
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
        while (curK < maxKCap)
        {
            int targetK = curK + 1;
            bool advanced = false;
            for (int targetN = curN; targetN <= maxN; targetN++)
            {
                if ((long)targetN * targetK * 2 > 980000) { Console.WriteLine("  [size cap] stopping at k={0}", curK); return; }
                int im, bm, ws, wi; double el;
                var res = SolveOne(curMat, curN, curK, targetN, v, secPerTry, baseSeed + added * 100 + targetN, out im, out bm, out el, out ws, out wi);
                if (res == null && bm <= 4)
                {
                    Console.WriteLine("  [near miss={0}] Bonus 14s retry for CA({1}; 2, {2}, {3})...", bm, targetN, targetK, v);
                    res = SolveOne(curMat, curN, curK, targetN, v, 14, baseSeed + 500000 + added * 100 + targetN, out im, out bm, out el, out ws, out wi);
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
                        File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},wave9,{3},{4},{5:F3},{6}\n",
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

    static void Main()
    {
        Directory.CreateDirectory(OutDir);
        if (!File.Exists(LogCsv)) File.WriteAllText(LogCsv, "t,v,k,N,mode,base_file,seed,seconds,iterations\n");

        // Mega v=3 fixed-N ladders
        Climb("W9-1:  v=3 @ N=34 (post=False!)", "wave9_seeds\\CA_34_2_2704_3.txt", 3, 34, 2950, 10, 940000);
        Climb("W9-2:  v=3 @ N=33",               "wave9_seeds\\CA_33_2_2637_3.txt", 3, 33, 2703, 9,  941000);
        Climb("W9-3:  v=3 @ N=35",               "wave9_seeds\\CA_35_2_3355_3.txt", 3, 35, 3550, 12, 942000);
        Climb("W9-4:  v=3 @ N=24",               "wave9_seeds\\CA_24_2_209_3.txt",  3, 24, 219,  6,  943000);

        // v=4, v=5 fixed-N ladders
        Climb("W9-5:  v=4 @ N=39",               "wave9_seeds\\CA_39_2_106_4.txt",  4, 39, 170,  6,  944000);
        Climb("W9-6:  v=5 @ N=59",               "wave9_seeds\\CA_59_2_88_5.txt",   5, 59, 124,  6,  945000);
        Climb("W9-7:  v=5 @ N=68",               "wave9_seeds\\CA_68_2_230_5.txt",  5, 68, 251,  6,  946000);
        Climb("W9-8:  v=5 @ N=73",               "wave9_seeds\\CA_73_2_313_5.txt",  5, 73, 320,  6,  947000);

        // v=7 ladders (all disjoint from PRs #435, #438, #444, #445!)
        Climb("W9-9:  v=7 @ N=119..120",         "wave9_seeds\\CA_119_2_113_7.txt", 7, 120, 127, 6,  948000);
        Climb("W9-10: v=7 @ N=124..125",         "wave9_seeds\\CA_124_2_140_7.txt", 7, 125, 144, 6,  949000);
        Climb("W9-11: v=7 @ N=126..127",         "wave9_seeds\\CA_126_2_145_7.txt", 7, 127, 159, 6,  950000);
        Climb("W9-12: v=7 @ N=140",              "wave9_seeds\\CA_140_2_536_7.txt", 7, 140, 545, 6,  951000);
        Climb("W9-13: v=7 @ N=141",              "wave9_seeds\\CA_141_2_546_7.txt", 7, 141, 553, 6,  952000);
        Climb("W9-14: v=7 @ N=147",              "wave9_seeds\\CA_147_2_672_7.txt", 7, 147, 678, 7,  953000);
        Climb("W9-15: v=7 @ N=148",              "wave9_seeds\\CA_148_2_679_7.txt", 7, 148, 688, 7,  954000);
        Climb("W9-16: v=7 @ N=152",              "wave9_seeds\\CA_152_2_750_7.txt", 7, 152, 755, 7,  955000);

        // v=8 & v=9 cliffs (disjoint from PRs #435, #438, #444, #445!)
        Climb("W9-17: v=8 @ N=138..139",         "wave9_seeds\\CA_138_2_103_8.txt", 8, 139, 112, 6,  956000);
        Climb("W9-18: v=8 @ N=181..183",         "wave9_seeds\\CA_181_2_741_8.txt", 8, 183, 747, 7,  957000);
        Climb("W9-19: v=8 @ N=184..186",         "wave9_seeds\\CA_184_2_748_8.txt", 8, 186, 751, 7,  958000);
        Climb("W9-20: v=9 @ N=179",              "wave9_seeds\\CA_179_2_133_9.txt", 9, 179, 160, 6,  959000);

        Console.WriteLine("WAVE 9 SWEEP DONE!");
    }
}
