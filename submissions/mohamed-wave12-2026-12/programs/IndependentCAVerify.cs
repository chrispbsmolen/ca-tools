using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

// Completely independent, zero-dependency exact covering array verifier + live table comparator.
// Checks:
//   1. Exact N x k dimensions, all entries integers in 0..v-1 (no ragged rows, no don't-cares).
//   2. Exhaustive exact verification of all C(k, t) * v^t tuples (zero sampling).
//   3. Exact canonical SHA-256 (0-based, single spaces, LF line endings) matching ca-tools rules,
//      and checks that the hash is NOT already present in ca_table.csv.
//   4. Exact comparison against the live monotone frontier of BOTH ca_table.csv (CITED/VERIFIED)
//      and ca_derived.csv, verifying strict improvement (N < bestKnown(t, v, k)).
//   5. Pareto dominance analysis (identifies the minimal non-dominated frontier to submit).
class IndependentCAVerify
{
    static string[] SplitCsv(string line)
    {
        var res = new List<string>();
        bool inQ = false;
        var cur = new StringBuilder();
        for (int i = 0; i < line.Length; i++)
        {
            char c = line[i];
            if (c == '"') inQ = !inQ;
            else if (c == ',' && !inQ) { res.Add(cur.ToString()); cur.Clear(); }
            else cur.Append(c);
        }
        res.Add(cur.ToString());
        return res.ToArray();
    }

    static string ComputeCanonicalSha256(int[,] A, int N, int k, out byte[] canonicalBytes)
    {
        var sb = new StringBuilder(N * k * 2 + N);
        for (int r = 0; r < N; r++)
        {
            for (int c = 0; c < k; c++)
            {
                if (c > 0) sb.Append(' ');
                sb.Append(A[r, c]);
            }
            sb.Append('\n');
        }
        canonicalBytes = Encoding.ASCII.GetBytes(sb.ToString());
        using (var sha = SHA256.Create())
        {
            byte[] h = sha.ComputeHash(canonicalBytes);
            var hs = new StringBuilder(64);
            for (int i = 0; i < h.Length; i++) hs.Append(h[i].ToString("x2"));
            return hs.ToString();
        }
    }

    static bool VerifyExactT2(int[,] A, int N, int k, int v, out long totalTuples, out long missingTuples, out string firstGap)
    {
        int v2 = v * v;
        totalTuples = (long)k * (k - 1) / 2 * v2;
        missingTuples = 0;
        firstGap = null;
        int[] counts = new int[v2];
        for (int c0 = 0; c0 < k; c0++)
        {
            for (int c1 = c0 + 1; c1 < k; c1++)
            {
                Array.Clear(counts, 0, v2);
                for (int r = 0; r < N; r++)
                {
                    int x0 = A[r, c0], x1 = A[r, c1];
                    if (x0 < 0 || x0 >= v || x1 < 0 || x1 >= v)
                    {
                        firstGap = string.Format("out-of-range symbol at r={0}", r);
                        missingTuples = -1;
                        return false;
                    }
                    counts[x0 * v + x1]++;
                }
                for (int x = 0; x < v2; x++)
                {
                    if (counts[x] == 0)
                    {
                        missingTuples++;
                        if (firstGap == null)
                            firstGap = string.Format("cols=({0},{1}) vals=({2},{3})", c0, c1, x / v, x % v);
                    }
                }
            }
        }
        return missingTuples == 0;
    }

    static bool VerifyExactT3(int[,] A, int N, int k, int v, out long totalTuples, out long missingTuples, out string firstGap)
    {
        int v2 = v * v, v3 = v * v * v;
        totalTuples = (long)k * (k - 1) * (k - 2) / 6 * v3;
        missingTuples = 0;
        firstGap = null;
        int[] counts = new int[v3];
        for (int c0 = 0; c0 < k; c0++)
            for (int c1 = c0 + 1; c1 < k; c1++)
                for (int c2 = c1 + 1; c2 < k; c2++)
                {
                    Array.Clear(counts, 0, v3);
                    for (int r = 0; r < N; r++)
                    {
                        int x0 = A[r, c0], x1 = A[r, c1], x2 = A[r, c2];
                        if (x0 < 0 || x0 >= v || x1 < 0 || x1 >= v || x2 < 0 || x2 >= v)
                        {
                            firstGap = string.Format("out-of-range symbol at r={0}", r);
                            missingTuples = -1;
                            return false;
                        }
                        counts[x0 * v2 + x1 * v + x2]++;
                    }
                    for (int x = 0; x < v3; x++)
                    {
                        if (counts[x] == 0)
                        {
                            missingTuples++;
                            if (firstGap == null)
                                firstGap = string.Format("cols=({0},{1},{2}) vals=({3},{4},{5})", c0, c1, c2, x / v2, (x / v) % v, x % v);
                        }
                    }
                }
        return missingTuples == 0;
    }

    static bool VerifyExactT4(int[,] A, int N, int k, int v, out long totalTuples, out long missingTuples, out string firstGap)
    {
        int v2 = v * v, v3 = v2 * v, v4 = v3 * v;
        totalTuples = (long)k * (k - 1) * (k - 2) * (k - 3) / 24 * v4;
        missingTuples = 0;
        firstGap = null;
        int[] counts = new int[v4];
        for (int c0 = 0; c0 < k; c0++)
            for (int c1 = c0 + 1; c1 < k; c1++)
                for (int c2 = c1 + 1; c2 < k; c2++)
                    for (int c3 = c2 + 1; c3 < k; c3++)
                    {
                        Array.Clear(counts, 0, v4);
                        for (int r = 0; r < N; r++)
                        {
                            int x0 = A[r, c0], x1 = A[r, c1], x2 = A[r, c2], x3 = A[r, c3];
                            if (x0 < 0 || x0 >= v || x1 < 0 || x1 >= v || x2 < 0 || x2 >= v || x3 < 0 || x3 >= v)
                            {
                                firstGap = string.Format("out-of-range symbol at r={0}", r);
                                missingTuples = -1;
                                return false;
                            }
                            counts[x0 * v3 + x1 * v2 + x2 * v + x3]++;
                        }
                        for (int x = 0; x < v4; x++)
                        {
                            if (counts[x] == 0)
                            {
                                missingTuples++;
                                if (firstGap == null)
                                    firstGap = string.Format("cols=({0},{1},{2},{3}) vals=({4},{5},{6},{7})",
                                        c0, c1, c2, c3, x / v3, (x / v2) % v, (x / v) % v, x % v);
                            }
                        }
                    }
        return missingTuples == 0;
    }

    class TableLookup
    {
        public HashSet<string> ExistingHashes = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        // Key: (t, v) -> SortedList of (k -> minN, source)
        Dictionary<string, List<Tuple<int, int, string>>> raw = new Dictionary<string, List<Tuple<int, int, string>>>();

        public void Load(string tableCsv, string derivedCsv)
        {
            LoadOne(tableCsv, true);
            LoadOne(derivedCsv, false);
        }

        void LoadOne(string path, bool isMainTable)
        {
            if (!File.Exists(path)) return;
            var lines = File.ReadAllLines(path);
            if (lines.Length == 0) return;
            var hdr = SplitCsv(lines[0]);
            int iT = Array.IndexOf(hdr, "t"), iV = Array.IndexOf(hdr, "v");
            int iK = Array.IndexOf(hdr, "k"), iN = Array.IndexOf(hdr, "N");
            int iTier = Array.IndexOf(hdr, "tier");
            int iHash = Array.IndexOf(hdr, "array_sha256");
            int iSrc = Array.IndexOf(hdr, "source_detail");
            if (iSrc < 0) iSrc = Array.IndexOf(hdr, "arithmetic");

            for (int i = 1; i < lines.Length; i++)
            {
                if (string.IsNullOrWhiteSpace(lines[i])) continue;
                var p = SplitCsv(lines[i]);
                if (iHash >= 0 && iHash < p.Length && !string.IsNullOrWhiteSpace(p[iHash]))
                    ExistingHashes.Add(p[iHash].Trim());
                if (p.Length <= Math.Max(Math.Max(iT, iV), Math.Max(iK, iN))) continue;
                if (isMainTable && iTier >= 0 && iTier < p.Length)
                {
                    string tier = p[iTier].Trim();
                    if (tier != "CITED" && tier != "VERIFIED") continue;
                }
                int t, v, k, n;
                if (!int.TryParse(p[iT], out t) || !int.TryParse(p[iV], out v) ||
                    !int.TryParse(p[iK], out k) || !int.TryParse(p[iN], out n)) continue;
                string key = t + "_" + v;
                if (!raw.ContainsKey(key)) raw[key] = new List<Tuple<int, int, string>>();
                string src = (iSrc >= 0 && iSrc < p.Length) ? p[iSrc] : path;
                raw[key].Add(Tuple.Create(k, n, (isMainTable ? "table" : "derived") + ":" + src));
            }
        }

        // Exact stair-step best known N at (t, v, k): min N over all entries with k' >= k.
        public int BestKnown(int t, int v, int k, out int refK, out string refSrc)
        {
            refK = -1; refSrc = "none";
            string key = t + "_" + v;
            if (!raw.ContainsKey(key)) return int.MaxValue;
            int best = int.MaxValue;
            foreach (var item in raw[key])
            {
                if (item.Item1 >= k && item.Item2 < best)
                {
                    best = item.Item2;
                    refK = item.Item1;
                    refSrc = item.Item3;
                }
            }
            return best;
        }
    }

    class VerifiedEntry
    {
        public string Path;
        public int T, V, K, N;
        public int BestKnown, RefK;
        public string Sha256;
        public long TotalTuples;
    }

    static void Main(string[] args)
    {
        string targetDir = args.Length > 0 ? args[0] : "pareto_records";
        var lookup = new TableLookup();
        lookup.Load("ca_table.csv", "ca_derived.csv");
        Console.WriteLine("Loaded live table + derived lookup ({0} existing array hashes).", lookup.ExistingHashes.Count);

        var files = Directory.GetFiles(targetDir, "CA_*.txt").OrderBy(f => f).ToArray();
        var valid = new List<VerifiedEntry>();
        int fails = 0;

        foreach (var file in files)
        {
            string name = Path.GetFileNameWithoutExtension(file);
            var parts = name.Split('_');
            if (parts.Length != 5) continue;
            int fN = int.Parse(parts[1]), fT = int.Parse(parts[2]), fK = int.Parse(parts[3]), fV = int.Parse(parts[4]);

            var lines = File.ReadAllLines(file).Where(l => !string.IsNullOrWhiteSpace(l)).ToArray();
            if (lines.Length != fN) { Console.WriteLine("FAIL {0}: rows={1} != {2}", name, lines.Length, fN); fails++; continue; }
            int[,] A = new int[fN, fK];
            bool parseOk = true;
            for (int r = 0; r < fN; r++)
            {
                var tok = lines[r].Trim().Split(new[] { ' ', '\t', ',' }, StringSplitOptions.RemoveEmptyEntries);
                if (tok.Length != fK) { Console.WriteLine("FAIL {0}: row {1} cols={2} != {3}", name, r, tok.Length, fK); parseOk = false; break; }
                for (int c = 0; c < fK; c++)
                {
                    int val;
                    if (!int.TryParse(tok[c], out val) || val < 0 || val >= fV)
                    {
                        Console.WriteLine("FAIL {0}: bad val at ({1},{2})", name, r, c); parseOk = false; break;
                    }
                    A[r, c] = val;
                }
                if (!parseOk) break;
            }
            if (!parseOk) { fails++; continue; }

            long total = 0, missing = 0; string gap = null;
            bool ok = false;
            if (fT == 2) ok = VerifyExactT2(A, fN, fK, fV, out total, out missing, out gap);
            else if (fT == 3) ok = VerifyExactT3(A, fN, fK, fV, out total, out missing, out gap);
            else if (fT == 4) ok = VerifyExactT4(A, fN, fK, fV, out total, out missing, out gap);
            if (!ok) { Console.WriteLine("FAIL {0}: missing={1} gap={2}", name, missing, gap); fails++; continue; }

            byte[] canon;
            string hash = ComputeCanonicalSha256(A, fN, fK, out canon);
            bool dup = lookup.ExistingHashes.Contains(hash);
            int refK; string refSrc;
            int bestKnown = lookup.BestKnown(fT, fV, fK, out refK, out refSrc);

            if (dup) { Console.WriteLine("FAIL {0}: DUPLICATE HASH in table!", name); fails++; continue; }
            if (fN >= bestKnown)
            {
                Console.WriteLine("SKIP {0}: N={1} >= live bestKnown={2} (at k={3})", name, fN, bestKnown, refK);
                continue;
            }

            valid.Add(new VerifiedEntry
            {
                Path = file, T = fT, V = fV, K = fK, N = fN,
                BestKnown = bestKnown, RefK = refK, Sha256 = hash, TotalTuples = total
            });
        }

        // Filter to strict Pareto-optimal (non-dominated) records per (t, v):
        // An entry (N1, k1) is dominated if there exists another verified entry (N2, k2) with N2 <= N1 and k2 >= k1 (and not equal).
        var pareto = new List<VerifiedEntry>();
        foreach (var e in valid)
        {
            bool dominated = valid.Any(o => o.T == e.T && o.V == e.V && o.N <= e.N && o.K >= e.K && (o.N < e.N || o.K > e.K));
            if (!dominated) pareto.Add(e);
        }
        pareto = pareto.OrderBy(e => e.T).ThenBy(e => e.V).ThenBy(e => e.K).ThenBy(e => e.N).ToList();

        Console.WriteLine("\n=== INDEPENDENT EXACT VERIFICATION SUMMARY ===");
        Console.WriteLine("Total checked: {0} | Failed: {1} | Strictly beating live Dec 21 table: {2} | Pareto-optimal: {3}",
            files.Length, fails, valid.Count, pareto.Count);
        Console.WriteLine();
        foreach (var e in pareto)
        {
            Console.WriteLine("  VERIFIED PARETO RECORD: CA({0,3}; {1}, {2,2}, {3}) | beats {4} (k={5}) by -{6,2} rows | tuples={7,6} | sha256={8}",
                e.N, e.T, e.K, e.V, e.BestKnown, e.RefK, e.BestKnown - e.N, e.TotalTuples, e.Sha256.Substring(0, 16) + "...");
        }
    }
}
