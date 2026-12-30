using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;

// Wave26TauQuilt.cs - Exact tau-stratified multi-species quilting array solver for powercz-1 (C# 5 / .NET 4.x)
// Stage 1: Balanced multi-candidate greedy construction (with targeted endgame planting) OR seed CA loading
// Stage 2: Iterative min-unique row deletion + Breakout-Weighted Focused Hamming-1 Tabu (PAWS/WalkSAT-style)
// Stage 3: Full from-scratch exact verification over all C(q, t) column sets before saving.
class Wave26TauQuilt
{
    static int T, V, Q, TauMin, Vpow;
    static int[] PowV;
    static bool[] Need;
    static int NumSets;
    static int[] SetCols;
    static int[][] ColSets;
    static byte[][] ColPos;
    static int[] ColSetLen;

    static int ComputeTau(int code)
    {
        int[] cnt = new int[V];
        int x = code;
        for (int i = 0; i < T; i++) { cnt[x % V]++; x /= V; }
        int eq = 0;
        for (int s = 0; s < V; s++) eq += cnt[s] * (cnt[s] - 1) / 2;
        return T * (T - 1) / 2 - eq;
    }

    static int genIdx;
    static int[] genCur;
    static int[] genTmpCounts;

    static void GenSets(int pos, int start)
    {
        if (pos == T)
        {
            int b = genIdx * T;
            for (int i = 0; i < T; i++) { SetCols[b + i] = genCur[i]; genTmpCounts[genCur[i]]++; }
            genIdx++;
            return;
        }
        for (int c = start; c <= Q - (T - pos); c++)
        {
            genCur[pos] = c;
            GenSets(pos + 1, c + 1);
        }
    }

    static void BuildCombinatorics()
    {
        PowV = new int[T];
        PowV[T - 1] = 1;
        for (int i = T - 2; i >= 0; i--) PowV[i] = PowV[i + 1] * V;
        Vpow = PowV[0] * V;

        Need = new bool[Vpow];
        int needPerSet = 0;
        for (int code = 0; code < Vpow; code++)
        {
            if (ComputeTau(code) >= TauMin) { Need[code] = true; needPerSet++; }
        }

        long comb = 1;
        for (int i = 0; i < T; i++) comb = comb * (Q - i) / (i + 1);
        NumSets = (int)comb;
        SetCols = new int[NumSets * T];

        genTmpCounts = new int[Q];
        genIdx = 0;
        genCur = new int[T];
        GenSets(0, 0);

        ColSets = new int[Q][];
        ColPos = new byte[Q][];
        ColSetLen = new int[Q];
        for (int c = 0; c < Q; c++)
        {
            ColSets[c] = new int[genTmpCounts[c]];
            ColPos[c] = new byte[genTmpCounts[c]];
        }
        int[] fill = new int[Q];
        for (int m = 0; m < NumSets; m++)
        {
            int b = m * T;
            for (int p = 0; p < T; p++)
            {
                int c = SetCols[b + p];
                int k = fill[c]++;
                ColSets[c][k] = m;
                ColPos[c][k] = (byte)p;
            }
        }
        for (int c = 0; c < Q; c++) ColSetLen[c] = fill[c];
        Console.WriteLine(string.Format("[INIT] t={0} v={1} q={2} tauMin={3}: C(q,t)={4}, needPerSet={5}/{6}, totalTargets={7:N0}",
            T, V, Q, TauMin, NumSets, needPerSet, Vpow, (long)NumSets * needPerSet));
    }

    static byte[] MakeBalancedRow(Random rng)
    {
        byte[] r = new byte[Q];
        int shift = (Q % V > 0) ? rng.Next(V) : 0;
        for (int c = 0; c < Q; c++) r[c] = (byte)((c + shift) % V);
        for (int c = Q - 1; c > 0; c--)
        {
            int j = rng.Next(c + 1);
            byte tmp = r[c]; r[c] = r[j]; r[j] = tmp;
        }
        return r;
    }

    static int RowCode(byte[] row, int m)
    {
        int b = m * T;
        int code = 0;
        for (int p = 0; p < T; p++) code = code * V + row[SetCols[b + p]];
        return code;
    }

    static int ScoreCandidate(byte[] row, ushort[] cov)
    {
        int gain = 0;
        int vpow = Vpow;
        int t = T;
        int v = V;
        int[] sc = SetCols;
        bool[] need = Need;
        int nsets = NumSets;
        for (int m = 0; m < nsets; m++)
        {
            int b = m * t;
            int code = 0;
            for (int p = 0; p < t; p++) code = code * v + row[sc[b + p]];
            if (need[code] && cov[(long)m * vpow + code] == 0) gain++;
        }
        return gain;
    }

    static List<byte[]> GreedyBuild(int numCands, int seed, double maxSec)
    {
        var sw = Stopwatch.StartNew();
        long totalSlots = (long)NumSets * Vpow;
        ushort[] cov = new ushort[totalSlots];
        int needPerSet = 0;
        for (int code = 0; code < Vpow; code++) if (Need[code]) needPerSet++;
        long uncovered = (long)NumSets * needPerSet;

        var rows = new List<byte[]>();
        var masterRng = new Random(seed);
        List<long> uncovList = null;

        while (uncovered > 0)
        {
            byte[] bestRow = null;
            int bestGain = -1;

            if (uncovered <= 60000 && uncovList == null)
            {
                uncovList = new List<long>((int)uncovered);
                for (int m = 0; m < NumSets; m++)
                {
                    long baseOff = (long)m * Vpow;
                    for (int code = 0; code < Vpow; code++)
                        if (Need[code] && cov[baseOff + code] == 0) uncovList.Add(baseOff + code);
                }
            }

            if (uncovList != null)
            {
                int w = 0;
                for (int i = 0; i < uncovList.Count; i++)
                    if (cov[uncovList[i]] == 0) uncovList[w++] = uncovList[i];
                uncovList.RemoveRange(w, uncovList.Count - w);
                if (uncovList.Count == 0) break;

                int cands = Math.Min(numCands, 64);
                byte[][] pool = new byte[cands][];
                int[] scores = new int[cands];
                int[] seeds = new int[cands];
                for (int i = 0; i < cands; i++) seeds[i] = masterRng.Next();

                Parallel.For(0, cands, ci =>
                {
                    var rng = new Random(seeds[ci]);
                    sbyte[] assign = new sbyte[Q];
                    for (int c = 0; c < Q; c++) assign[c] = -1;
                    int planted = 0;
                    int tries = Math.Min(uncovList.Count, 400);
                    int startIdx = rng.Next(uncovList.Count);
                    for (int k = 0; k < tries; k++)
                    {
                        long slot = uncovList[(startIdx + k * 7919) % uncovList.Count];
                        int m = (int)(slot / Vpow);
                        int code = (int)(slot % Vpow);
                        int b = m * T;
                        bool ok = true;
                        int tmp = code;
                        for (int p = T - 1; p >= 0; p--)
                        {
                            int val = tmp % V; tmp /= V;
                            sbyte cur = assign[SetCols[b + p]];
                            if (cur != -1 && cur != val) { ok = false; break; }
                        }
                        if (ok)
                        {
                            tmp = code;
                            for (int p = T - 1; p >= 0; p--)
                            {
                                int val = tmp % V; tmp /= V;
                                assign[SetCols[b + p]] = (sbyte)val;
                            }
                            planted++;
                            if (planted >= Q / T + 4) break;
                        }
                    }
                    int[] symCnt = new int[V];
                    for (int c = 0; c < Q; c++) if (assign[c] >= 0) symCnt[assign[c]]++;
                    byte[] row = new byte[Q];
                    for (int c = 0; c < Q; c++)
                    {
                        if (assign[c] >= 0) row[c] = (byte)assign[c];
                        else
                        {
                            int bestS = 0;
                            for (int s = 1; s < V; s++)
                                if (symCnt[s] < symCnt[bestS] || (symCnt[s] == symCnt[bestS] && rng.Next(2) == 0))
                                    bestS = s;
                            row[c] = (byte)bestS;
                            symCnt[bestS]++;
                        }
                    }
                    int g = 0;
                    for (int i = 0; i < uncovList.Count; i++)
                    {
                        long slot = uncovList[i];
                        int m = (int)(slot / Vpow);
                        int code = (int)(slot % Vpow);
                        if (RowCode(row, m) == code) g++;
                    }
                    pool[ci] = row;
                    scores[ci] = g;
                });
                for (int ci = 0; ci < cands; ci++)
                    if (scores[ci] > bestGain) { bestGain = scores[ci]; bestRow = pool[ci]; }
            }
            else
            {
                int cands = numCands;
                if (sw.Elapsed.TotalSeconds > maxSec * 0.4 && cands > 8) cands = 8;
                byte[][] pool = new byte[cands][];
                int[] scores = new int[cands];
                int[] seeds = new int[cands];
                for (int i = 0; i < cands; i++) seeds[i] = masterRng.Next();

                Parallel.For(0, cands, ci =>
                {
                    var rng = new Random(seeds[ci]);
                    byte[] row = MakeBalancedRow(rng);
                    pool[ci] = row;
                    scores[ci] = ScoreCandidate(row, cov);
                });
                for (int ci = 0; ci < cands; ci++)
                    if (scores[ci] > bestGain) { bestGain = scores[ci]; bestRow = pool[ci]; }
            }

            rows.Add(bestRow);
            for (int m = 0; m < NumSets; m++)
            {
                int code = RowCode(bestRow, m);
                if (Need[code])
                {
                    long slot = (long)m * Vpow + code;
                    if (cov[slot] == 0) uncovered--;
                    cov[slot]++;
                }
            }
        }
        Console.WriteLine(string.Format("  [GREEDY] Done N={0} in {1:F2}s", rows.Count, sw.Elapsed.TotalSeconds));
        return rows;
    }

    static List<byte[]> LoadSeedRows(string path)
    {
        var rows = new List<byte[]>();
        foreach (var line in File.ReadAllLines(path))
        {
            string s = line.Trim();
            if (s.Length == 0 || s[0] == '#') continue;
            var toks = s.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
            byte[] r = new byte[Q];
            for (int c = 0; c < Q; c++) r[c] = byte.Parse(toks[c]);
            rows.Add(r);
        }
        return rows;
    }

    static void AddUncov(List<long> uncovList, Dictionary<long, int> uncovPos, long slot)
    {
        if (!uncovPos.ContainsKey(slot))
        {
            uncovPos[slot] = uncovList.Count;
            uncovList.Add(slot);
        }
    }

    static void RemUncov(List<long> uncovList, Dictionary<long, int> uncovPos, long slot)
    {
        int pos;
        if (uncovPos.TryGetValue(slot, out pos))
        {
            int last = uncovList.Count - 1;
            long lastSlot = uncovList[last];
            uncovList[pos] = lastSlot;
            uncovPos[lastSlot] = pos;
            uncovList.RemoveAt(last);
            uncovPos.Remove(slot);
        }
    }

    static void ApplyCellChange(byte[] mrow, int[] mrc, int mc, int mv, ushort[] cov,
        List<long> uncovList, Dictionary<long, int> uncovPos)
    {
        int oldV = mrow[mc];
        if (oldV == mv) return;
        int dm = mv - oldV;
        mrow[mc] = (byte)mv;
        int[] msets = ColSets[mc];
        byte[] mpos = ColPos[mc];
        int mlen = ColSetLen[mc];
        for (int k = 0; k < mlen; k++)
        {
            int m = msets[k];
            int oldCode = mrc[m];
            int newCode = oldCode + dm * PowV[mpos[k]];
            mrc[m] = newCode;
            long baseOff = (long)m * Vpow;
            if (Need[oldCode])
            {
                long sOld = baseOff + oldCode;
                cov[sOld]--;
                if (cov[sOld] == 0) AddUncov(uncovList, uncovPos, sOld);
            }
            if (Need[newCode])
            {
                long sNew = baseOff + newCode;
                if (cov[sNew] == 0) RemUncov(uncovList, uncovPos, sNew);
                cov[sNew]++;
            }
        }
    }

    // Breakout-Weighted Focused Tabu (PAWS-style) row-reduction!
    static List<byte[]> BreakoutTabuReduce(List<byte[]> initRows, int seed, double budgetSec)
    {
        var sw = Stopwatch.StartNew();
        var rng = new Random(seed ^ 0x5f3759df);

        List<byte[]> best = new List<byte[]>(initRows.Count);
        foreach (var r in initRows) best.Add((byte[])r.Clone());

        int N = best.Count;
        long totalSlots = (long)NumSets * Vpow;
        ushort[] cov = new ushort[totalSlots];
        ushort[] wt = new ushort[totalSlots]; // breakout weight, 0 means weight 1 (i.e. weight = wt[s] + 1)
        var cur = new List<byte[]>(N);
        var curCodes = new List<int[]>(N);

        for (int r = 0; r < N; r++)
        {
            cur.Add((byte[])best[r].Clone());
            int[] rc = new int[NumSets];
            for (int m = 0; m < NumSets; m++)
            {
                int code = RowCode(best[r], m);
                rc[m] = code;
                if (Need[code]) cov[(long)m * Vpow + code]++;
            }
            curCodes.Add(rc);
        }

        // Prune 0-unique rows immediately
        int pruned = 0;
        while (cur.Count > 1)
        {
            int minR = -1;
            for (int r = 0; r < cur.Count; r++)
            {
                int[] rc = curCodes[r];
                bool hasUniq = false;
                for (int m = 0; m < NumSets; m++)
                {
                    int code = rc[m];
                    if (Need[code] && cov[(long)m * Vpow + code] == 1) { hasUniq = true; break; }
                }
                if (!hasUniq) { minR = r; break; }
            }
            if (minR >= 0)
            {
                int[] rc = curCodes[minR];
                for (int m = 0; m < NumSets; m++)
                {
                    int code = rc[m];
                    if (Need[code]) cov[(long)m * Vpow + code]--;
                }
                cur.RemoveAt(minR);
                curCodes.RemoveAt(minR);
                pruned++;
            }
            else break;
        }
        if (pruned > 0)
        {
            best = new List<byte[]>(cur.Count);
            foreach (var r in cur) best.Add((byte[])r.Clone());
            Console.WriteLine(string.Format("  [PRUNE] Dropped {0} zero-unique rows -> N={1}", pruned, best.Count));
        }

        var uncovList = new List<long>(1024);
        var uncovPos = new Dictionary<long, int>(1024);
        var bumpedSlots = new List<long>(4096);
        int avgColDeg = ColSetLen[0];
        int maxStepsPerDel = Math.Max(4000, Math.Min(400000, 120000000 / Math.Max(1, avgColDeg)));
        int tabuTenure = 6;

        while (sw.Elapsed.TotalSeconds < budgetSec && cur.Count > 2)
        {
            // Clear bumped weights from previous N
            for (int i = 0; i < bumpedSlots.Count; i++) wt[bumpedSlots[i]] = 0;
            bumpedSlots.Clear();

            // Pick row with minimum unique coverage
            int[] uniq = new int[cur.Count];
            int minU = int.MaxValue;
            for (int r = 0; r < cur.Count; r++)
            {
                int[] rc = curCodes[r];
                int u = 0;
                for (int m = 0; m < NumSets; m++)
                {
                    int code = rc[m];
                    if (Need[code] && cov[(long)m * Vpow + code] == 1) u++;
                }
                uniq[r] = u;
                if (u < minU) minU = u;
            }
            int minR = 0, ties = 0;
            for (int r = 0; r < cur.Count; r++)
            {
                if (uniq[r] == minU) { ties++; if (rng.Next(ties) == 0) minR = r; }
            }

            uncovList.Clear();
            uncovPos.Clear();
            {
                int[] rc = curCodes[minR];
                for (int m = 0; m < NumSets; m++)
                {
                    int code = rc[m];
                    if (Need[code])
                    {
                        long slot = (long)m * Vpow + code;
                        cov[slot]--;
                        if (cov[slot] == 0) AddUncov(uncovList, uncovPos, slot);
                    }
                }
            }
            cur.RemoveAt(minR);
            curCodes.RemoveAt(minR);
            int curN = cur.Count;

            if (uncovList.Count == 0)
            {
                best = new List<byte[]>(curN);
                foreach (var r in cur) best.Add((byte[])r.Clone());
                continue;
            }

            int[] tabu = new int[curN * Q * V];
            int bestMiss = uncovList.Count;
            bool solved = false;
            int[] targetVals = new int[T];
            int bumps = 0;

            for (int step = 1; step <= maxStepsPerDel; step++)
            {
                if ((step & 63) == 0 && sw.Elapsed.TotalSeconds >= budgetSec) break;
                int miss = uncovList.Count;
                if (miss == 0) { solved = true; break; }

                // Pick random uncovered pair
                long pickSlot = uncovList[rng.Next(miss)];
                int pm = (int)(pickSlot / Vpow);
                int pcode = (int)(pickSlot % Vpow);
                int tmp = pcode;
                for (int p = T - 1; p >= 0; p--) { targetVals[p] = tmp % V; tmp /= V; }
                int pb = pm * T;

                int bestMoveR = -1, bestMoveC = -1, bestMoveVal = -1;
                long bestWDelta = long.MaxValue;
                int bestRawDelta = int.MaxValue;

                int bestNonTabuR = -1, bestNonTabuC = -1, bestNonTabuVal = -1;
                long bestNonTabuWDelta = long.MaxValue;
                int evalCount = 0;
                int minDist = T + 1, fbR = -1, fbC = -1, fbVal = -1;

                // Scan Hamming-1 rows (and when curN is tiny <= 50 and no Hamming-1 improving move exists, fallback handles it)
                for (int r = 0; r < curN; r++)
                {
                    byte[] row = cur[r];
                    int diffPos = -1, diffs = 0;
                    for (int p = 0; p < T; p++)
                    {
                        if (row[SetCols[pb + p]] != targetVals[p])
                        {
                            diffs++;
                            diffPos = p;
                            if (diffs > 1) break;
                        }
                    }
                    if (diffs == 1)
                    {
                        int c = SetCols[pb + diffPos];
                        int oldVal = row[c];
                        int newVal = targetVals[diffPos];
                        int diffMul = newVal - oldVal;

                        long wDelta = 0;
                        int rawDelta = 0;
                        int[] csets = ColSets[c];
                        byte[] cpos = ColPos[c];
                        int clen = ColSetLen[c];
                        int[] rc = curCodes[r];
                        for (int k = 0; k < clen; k++)
                        {
                            int m = csets[k];
                            int oldCode = rc[m];
                            int newCode = oldCode + diffMul * PowV[cpos[k]];
                            long baseOff = (long)m * Vpow;
                            if (Need[oldCode] && cov[baseOff + oldCode] == 1)
                            {
                                rawDelta++;
                                wDelta += (wt[baseOff + oldCode] + 1);
                            }
                            if (Need[newCode] && cov[baseOff + newCode] == 0)
                            {
                                rawDelta--;
                                wDelta -= (wt[baseOff + newCode] + 1);
                            }
                        }
                        evalCount++;

                        if (miss + rawDelta == 0)
                        {
                            bestMoveR = r; bestMoveC = c; bestMoveVal = newVal;
                            bestRawDelta = rawDelta; bestWDelta = wDelta;
                            break;
                        }
                        bool isTabu = tabu[(r * Q + c) * V + newVal] >= step;
                        if (!isTabu)
                        {
                            if (wDelta < bestNonTabuWDelta || (wDelta == bestNonTabuWDelta && rng.Next(2) == 0))
                            {
                                bestNonTabuWDelta = wDelta; bestNonTabuR = r; bestNonTabuC = c; bestNonTabuVal = newVal;
                            }
                        }
                        if (wDelta < bestWDelta || (wDelta == bestWDelta && rng.Next(2) == 0))
                        {
                            bestWDelta = wDelta; bestRawDelta = rawDelta;
                            bestMoveR = r; bestMoveC = c; bestMoveVal = newVal;
                        }
                    }
                    else if (evalCount == 0)
                    {
                        int d2 = 0, fp = -1;
                        for (int p = 0; p < T; p++)
                            if (row[SetCols[pb + p]] != targetVals[p]) { d2++; if (fp < 0 || rng.Next(d2) == 0) fp = p; }
                        if (d2 < minDist)
                        {
                            minDist = d2; fbR = r; fbC = SetCols[pb + fp]; fbVal = targetVals[fp];
                        }
                    }
                }

                // Pure PAWS/Breakout rule: if even the best non-tabu Hamming-1 move has wDelta > 0,
                // bump weights of all currently uncovered slots!
                if (bestMoveR >= 0 && miss + bestRawDelta == 0)
                {
                    // Aspiration win!
                    ApplyCellChange(cur[bestMoveR], curCodes[bestMoveR], bestMoveC, bestMoveVal, cov, uncovList, uncovPos);
                    solved = true;
                    break;
                }

                if (bestNonTabuR >= 0 && bestNonTabuWDelta > 0 && rng.Next(100) < 70)
                {
                    // Breakout weight bump on currently uncovered slots!
                    for (int i = 0; i < uncovList.Count; i++)
                    {
                        long sl = uncovList[i];
                        if (wt[sl] == 0) bumpedSlots.Add(sl);
                        if (wt[sl] < 60000) wt[sl]++;
                    }
                    bumps++;
                    // Periodically smooth weights (PAWS decay)
                    if ((bumps & 31) == 0)
                    {
                        int nw = 0;
                        for (int i = 0; i < bumpedSlots.Count; i++)
                        {
                            long sl = bumpedSlots[i];
                            if (wt[sl] > 0) wt[sl]--;
                            if (wt[sl] > 0) bumpedSlots[nw++] = sl;
                        }
                        bumpedSlots.RemoveRange(nw, bumpedSlots.Count - nw);
                    }
                }

                int mr, mc, mv;
                if (bestNonTabuR >= 0) { mr = bestNonTabuR; mc = bestNonTabuC; mv = bestNonTabuVal; }
                else if (bestMoveR >= 0) { mr = bestMoveR; mc = bestMoveC; mv = bestMoveVal; }
                else { mr = fbR; mc = fbC; mv = fbVal; }

                int oldV = cur[mr][mc];
                tabu[(mr * Q + mc) * V + oldV] = step + tabuTenure + rng.Next(5);
                ApplyCellChange(cur[mr], curCodes[mr], mc, mv, cov, uncovList, uncovPos);

                if (uncovList.Count == 0) { solved = true; break; }
                if (uncovList.Count < bestMiss) bestMiss = uncovList.Count;
            }

            if (solved)
            {
                best = new List<byte[]>(curN);
                foreach (var r in cur) best.Add((byte[])r.Clone());
                if ((initRows.Count - best.Count) <= 8 || best.Count % 10 == 0)
                    Console.WriteLine(string.Format("  [PAWS] SOLVED N={0} (start={1}, minU={2}, t={3:F1}s)",
                        best.Count, initRows.Count, minU, sw.Elapsed.TotalSeconds));
            }
            else
            {
                Console.WriteLine(string.Format("  [PAWS] Stopped at N={0} (tried N={1}, bestMiss={2}, t={3:F1}s)",
                    best.Count, curN, bestMiss, sw.Elapsed.TotalSeconds));
                break;
            }
        }
        return best;
    }

    static bool VerifyExact(List<byte[]> rows)
    {
        int N = rows.Count;
        bool[] seen = new bool[Vpow];
        int[] touched = new int[N];
        for (int m = 0; m < NumSets; m++)
        {
            int b = m * T;
            for (int r = 0; r < N; r++)
            {
                byte[] row = rows[r];
                int code = 0;
                for (int p = 0; p < T; p++) code = code * V + row[SetCols[b + p]];
                seen[code] = true;
                touched[r] = code;
            }
            for (int code = 0; code < Vpow; code++)
                if (Need[code] && !seen[code]) return false;
            for (int r = 0; r < N; r++) seen[touched[r]] = false;
        }
        return true;
    }

    static void Main(string[] args)
    {
        if (args.Length < 5)
        {
            Console.WriteLine("Usage: Wave26TauQuilt.exe t v q tauMin outPath [budgetSec] [seed] [numCands] [seedFile] [seedOnly]");
            Environment.Exit(2);
        }
        T = int.Parse(args[0]);
        V = int.Parse(args[1]);
        Q = int.Parse(args[2]);
        TauMin = int.Parse(args[3]);
        string outPath = args[4];
        double budgetSec = args.Length > 5 ? double.Parse(args[5]) : 15.0;
        int seed = args.Length > 6 ? int.Parse(args[6]) : 42;
        int numCands = args.Length > 7 ? int.Parse(args[7]) : 32;
        string seedFile = args.Length > 8 ? args[8] : "";
        bool seedOnly = args.Length > 9 && args[9] == "1";

        var totalSw = Stopwatch.StartNew();
        BuildCombinatorics();

        List<byte[]> rows = null;
        if (!string.IsNullOrEmpty(seedFile) && File.Exists(seedFile))
        {
            rows = LoadSeedRows(seedFile);
            Console.WriteLine(string.Format("  [SEED] Loaded {0} rows from {1}", rows.Count, Path.GetFileName(seedFile)));
        }
        if (!seedOnly)
        {
            var grows = GreedyBuild(numCands, seed, budgetSec * 0.35);
            if (rows == null || grows.Count < rows.Count)
            {
                Console.WriteLine(string.Format("  [GREEDY] Using greedy start ({0} rows)", grows.Count));
                rows = grows;
            }
            else
            {
                Console.WriteLine(string.Format("  [SEED] Keeping seed ({0} <= greedy {1})", rows.Count, grows.Count));
            }
        }

        double remSec = Math.Max(2.0, budgetSec - totalSw.Elapsed.TotalSeconds);
        rows = BreakoutTabuReduce(rows, seed, remSec);

        if (!VerifyExact(rows))
        {
            Console.WriteLine("FATAL: EXACT VERIFICATION FAILED!");
            Environment.Exit(1);
        }

        var sb = new StringBuilder(rows.Count * (Q * 2 + 1));
        foreach (var r in rows)
        {
            for (int c = 0; c < Q; c++)
            {
                if (c > 0) sb.Append(' ');
                sb.Append(r[c]);
            }
            sb.Append('\n');
        }
        byte[] raw = Encoding.ASCII.GetBytes(sb.ToString());
        File.WriteAllBytes(outPath, raw);
        string sha;
        using (var sha256 = SHA256.Create())
            sha = BitConverter.ToString(sha256.ComputeHash(raw)).Replace("-", "").ToLowerInvariant();
        Console.WriteLine(string.Format("[DONE] VERIFIED QA({0}; t={1}, q={2}, v={3}, tau>={4}) -> {5} ({6} bytes, sha={7}, {8:F2}s)",
            rows.Count, T, Q, V, TauMin, outPath, raw.Length, sha.Substring(0, 12), totalSw.Elapsed.TotalSeconds));
    }
}
