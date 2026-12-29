using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Wave 10 Ultra-Fast t=2 Focused Tabu Sweep across 24 untouched v = 4, 5, 6, 7, 8, 9 cliffs.
class Wave10T2
{
    static readonly string OutDir = "wave10_records";
    static readonly string LogCsv = "wave10_records\\wave10_t2_log.csv";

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
        int nThreads = totalPairs > 15000000 ? 4 : 8;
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
                int scanLimit = 6;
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
                int im, bm, ws, wi; double el;
                var res = SolveOne(curMat, curN, curK, targetN, v, secPerTry, baseSeed + added * 100 + targetN, out im, out bm, out el, out ws, out wi);
                if (res == null && bm <= 4)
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
                        SaveArray(fn, res, targetN, targetK);
                        File.AppendAllText(LogCsv, string.Format("2,{0},{1},{2},wave10_t2,{3},{4},{5:F3},{6}\n",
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

        if (args.Length > 0 && args[0] == "v6_blitz")
        {
            Climb("V6-BLITZ: v=6 @ N=98..107 (from CA(97;2,190,6))", "wave10_records\\CA_97_2_190_6.txt", 6, 107, 420, 6, 1090000);
            Console.WriteLine("V6 BLITZ DONE!");
            return;
        }

        if (args.Length > 0 && args[0] == "top")
        {
            Climb("TOP-1: v=6 @ N=97 (uncapped!)", "wave10_records\\CA_97_2_173_6.txt",   6, 97,  320, 6,  1080000);
            Climb("TOP-2: v=5 @ N=67 (to k=230)",  "wave10_records\\CA_67_2_229_5.txt",  5, 67,  230, 6,  1081000);
            Climb("TOP-3: v=5 @ N=66 (nearMiss1)", "wave10_seeds\\CA_66_2_224_5.txt",    5, 66,  225, 25, 1082000);
            Climb("TOP-4: v=7 @ N=109 (nearMiss1)","wave10_seeds\\CA_109_2_92_7.txt",    7, 109, 95,  25, 1083000);
            Climb("TOP-5: v=8 @ N=136",            "wave10_records\\CA_136_2_101_8.txt", 8, 136, 105, 12, 1084000);
            Console.WriteLine("WAVE 10 TOP DONE!");
            return;
        }

        // v=4
        Climb("W10-1:  v=4 @ N=43",      "wave10_seeds\\CA_43_2_191_4.txt",  4, 43,  230, 5, 1050000);
        Climb("W10-2:  v=4 @ N=42",      "wave10_seeds\\CA_42_2_184_4.txt",  4, 42,  190, 5, 1051000);
        Climb("W10-3:  v=4 @ N=41",      "wave10_seeds\\CA_41_2_177_4.txt",  4, 41,  183, 5, 1052000);
        Climb("W10-4:  v=4 @ N=40",      "wave10_seeds\\CA_40_2_171_4.txt",  4, 40,  176, 5, 1053000);
        Climb("W10-5:  v=4 @ N=38",      "wave10_seeds\\CA_38_2_99_4.txt",   4, 38,  105, 5, 1054000);
        Climb("W10-6:  v=4 @ N=36",      "wave10_seeds\\CA_36_2_89_4.txt",   4, 36,  94,  5, 1055000);
        // v=5
        Climb("W10-7:  v=5 @ N=67",      "wave10_seeds\\CA_67_2_225_5.txt",  5, 67,  229, 5, 1056000);
        Climb("W10-8:  v=5 @ N=66",      "wave10_seeds\\CA_66_2_224_5.txt",  5, 66,  225, 5, 1057000);
        Climb("W10-9:  v=5 @ N=65",      "wave10_seeds\\CA_65_2_221_5.txt",  5, 65,  223, 5, 1058000);
        Climb("W10-10: v=5 @ N=56",      "wave10_seeds\\CA_56_2_62_5.txt",   5, 56,  68,  5, 1059000);
        // v=6 (brand-new alphabet!)
        Climb("W10-11: v=6 @ N=97",      "wave10_seeds\\CA_97_2_168_6.txt",  6, 97,  173, 5, 1060000);
        // v=7
        Climb("W10-12: v=7 @ N=139",     "wave10_seeds\\CA_139_2_535_7.txt", 7, 139, 540, 6, 1061000);
        Climb("W10-13: v=7 @ N=122",     "wave10_seeds\\CA_122_2_129_7.txt", 7, 122, 136, 5, 1062000);
        Climb("W10-14: v=7 @ N=115..116","wave10_seeds\\CA_115_2_109_7.txt", 7, 116, 111, 5, 1063000);
        Climb("W10-15: v=7 @ N=114",     "wave10_seeds\\CA_114_2_105_7.txt", 7, 114, 108, 5, 1064000);
        Climb("W10-16: v=7 @ N=109",     "wave10_seeds\\CA_109_2_92_7.txt",  7, 109, 95,  5, 1065000);
        Climb("W10-17: v=7 @ N=102",     "wave10_seeds\\CA_102_2_73_7.txt",  7, 102, 81,  5, 1066000);
        // v=8
        Climb("W10-18: v=8 @ N=135..136","wave10_seeds\\CA_135_2_100_8.txt", 8, 136, 101, 5, 1067000);
        Climb("W10-19: v=8 @ N=131",     "wave10_seeds\\CA_131_2_85_8.txt",  8, 131, 88,  5, 1068000);
        Climb("W10-20: v=8 @ N=121..124","wave10_seeds\\CA_121_2_81_8.txt",  8, 124, 81+1,5, 1069000);
        // v=9
        Climb("W10-21: v=9 @ N=169",     "wave10_seeds\\CA_169_2_104_9.txt", 9, 169, 108, 5, 1070000);
        Climb("W10-22: v=9 @ N=166..168","wave10_seeds\\CA_166_2_103_9.txt", 9, 168, 103+1,5,1071000);
        Climb("W10-23: v=9 @ N=160..162","wave10_seeds\\CA_160_2_101_9.txt", 9, 162, 101+1,5,1072000);
        Climb("W10-24: v=9 @ N=153..155","wave10_seeds\\CA_153_2_99_9.txt",  9, 155, 99+1, 5,1073000);

        Console.WriteLine("WAVE 10 T=2 DONE!");
    }
}
