using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;

// Wave 22: Exact GF(5) CPHF affine expander + depth-1 chained roux-1 assembler
// matching tools/cphf/cphfcheck.c:expand_array and tools/construction_cert.py:assemble_roux.
class RouxExpander22
{
    static string Sha256File(string path)
    {
        using (var sha = SHA256.Create())
        using (var fs = File.OpenRead(path))
            return BitConverter.ToString(sha.ComputeHash(fs)).Replace("-", "").ToLowerInvariant();
    }

    static string ExpandCphfAffinePrime(string inPath, int t, int q, string outPath)
    {
        var rowList = new List<byte[]>();
        int k = -1;
        foreach (var rawLine in File.ReadLines(inPath))
        {
            var line = rawLine.Trim();
            if (line.Length == 0 || line[0] == '#') continue;
            var toks = line.Split(new[] { ' ', '\t', ',' }, StringSplitOptions.RemoveEmptyEntries);
            if (k < 0) k = toks.Length;
            else if (toks.Length != k) throw new Exception("Inconsistent row length");
            var vecs = new byte[k * t];
            for (int c = 0; c < k; c++)
            {
                long x = long.Parse(toks[c]);
                for (int j = t - 1; j >= 0; j--)
                {
                    vecs[c * t + j] = (byte)(x % q);
                    x /= q;
                }
                if (vecs[c * t] != 1) throw new Exception("Not affine: first coord != 1");
            }
            rowList.Add(vecs);
        }
        int n = rowList.Count;
        long Q = 1;
        for (int j = 0; j < t; j++) Q *= q;
        long hiMax = Q / q;

        byte[] beta = new byte[t];
        byte[] part = new byte[k];
        byte[] last = new byte[k];
        string[] num = new string[q];
        for (int x = 0; x < q; x++) num[x] = x.ToString();

        long N = 0;
        using (var fs = new FileStream(outPath, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20))
        using (var sw = new StreamWriter(fs, new UTF8Encoding(false), 1 << 20))
        {
            sw.NewLine = "\n";
            for (int c = 0; c < k; c++) { if (c > 0) sw.Write(' '); sw.Write('0'); }
            sw.Write('\n');
            N++;

            for (int r = 0; r < n; r++)
            {
                byte[] V = rowList[r];
                for (int c = 0; c < k; c++) last[c] = V[c * t + (t - 1)];

                for (long hi = 0; hi < hiMax; hi++)
                {
                    long bb = hi;
                    for (int j = t - 2; j >= 0; j--) { beta[j] = (byte)(bb % q); bb /= q; }
                    int rest = 0;
                    for (int j = 1; j < t - 1; j++) rest |= beta[j];

                    for (int c = 0; c < k; c++)
                    {
                        int sum = 0;
                        int off = c * t;
                        for (int j = 0; j < t - 1; j++) sum += beta[j] * V[off + j];
                        part[c] = (byte)(sum % q);
                    }

                    for (int d = 0; d < q; d++)
                    {
                        if (hi == 0 && d == 0) continue;
                        if (rest == 0 && (t == 1 || d == 0)) continue;
                        for (int c = 0; c < k; c++)
                        {
                            int val = (part[c] + d * last[c]) % q;
                            if (c > 0) sw.Write(' ');
                            sw.Write(num[val]);
                        }
                        sw.Write('\n');
                        N++;
                    }
                }
            }

            for (int x = 1; x < q; x++)
            {
                string sx = num[x];
                for (int c = 0; c < k; c++) { if (c > 0) sw.Write(' '); sw.Write(sx); }
                sw.Write('\n');
                N++;
            }
        }
        string sha = Sha256File(outPath);
        Console.WriteLine("Expanded {0} -> CA({1}; {2}, {3}, {4}) sha256={5}", Path.GetFileName(inPath), N, t, k, q, sha);
        return sha;
    }

    static string DecompressGz(string gzPath, string outPath)
    {
        using (var fi = File.OpenRead(gzPath))
        using (var gz = new GZipStream(fi, CompressionMode.Decompress))
        using (var fo = File.Create(outPath))
            gz.CopyTo(fo);
        string sha = Sha256File(outPath);
        Console.WriteLine("Decompressed {0} -> sha256={1}", Path.GetFileName(gzPath), sha);
        return sha;
    }

    static string AssembleRoux(string pathA, string pathC, string pathE, int v, int h, string writePath, out long outN)
    {
        long cnt = 0;
        var sb = new StringBuilder(h * 4 + 16);
        FileStream fout = writePath != null ? new FileStream(writePath, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20) : null;
        try
        {
            using (var sha = SHA256.Create())
            {
                Action<int[], int[]> emit = (left, right) =>
                {
                    sb.Clear();
                    for (int i = 0; i < h; i++) { if (i > 0) sb.Append(' '); sb.Append(left[i]); }
                    for (int i = 0; i < h; i++) { sb.Append(' '); sb.Append(right[i]); }
                    sb.Append('\n');
                    byte[] bytes = Encoding.ASCII.GetBytes(sb.ToString());
                    sha.TransformBlock(bytes, 0, bytes.Length, null, 0);
                    if (fout != null) fout.Write(bytes, 0, bytes.Length);
                    cnt++;
                };

                foreach (var ln in File.ReadLines(pathA))
                {
                    if (string.IsNullOrWhiteSpace(ln)) continue;
                    var toks = ln.Split(new[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                    int[] r = new int[h];
                    for (int i = 0; i < h; i++) r[i] = int.Parse(toks[i]);
                    emit(r, r);
                }
                var rowsC = new List<int[]>();
                foreach (var ln in File.ReadLines(pathC))
                {
                    if (string.IsNullOrWhiteSpace(ln)) continue;
                    var toks = ln.Split(new[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                    int[] r = new int[h];
                    for (int i = 0; i < h; i++) r[i] = int.Parse(toks[i]);
                    rowsC.Add(r);
                }
                int[] shifted = new int[h];
                for (int d = 1; d < v; d++)
                {
                    foreach (var r in rowsC)
                    {
                        for (int i = 0; i < h; i++) shifted[i] = (r[i] + d) % v;
                        emit(r, shifted);
                    }
                }
                int[] ea = new int[h], eb = new int[h];
                foreach (var ln in File.ReadLines(pathE))
                {
                    if (string.IsNullOrWhiteSpace(ln)) continue;
                    var toks = ln.Split(new[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                    for (int i = 0; i < h; i++)
                    {
                        int x = int.Parse(toks[i]);
                        ea[i] = x / v;
                        eb[i] = x % v;
                    }
                    emit(ea, eb);
                }
                sha.TransformFinalBlock(Array.Empty<byte>(), 0, 0);
                outN = cnt;
                return BitConverter.ToString(sha.Hash).Replace("-", "").ToLowerInvariant();
            }
        }
        finally
        {
            if (fout != null) fout.Dispose();
        }
    }

    static void Main(string[] args)
    {
        Directory.CreateDirectory("wave22_tmp");
        string pC1   = "wave22_tmp\\C1_1205_3_9547_5.txt";
        string pC2   = "wave22_tmp\\C2_1325_3_17873_5.txt";
        string pA0   = "wave22_tmp\\A0_9305_4_5625_5.txt";
        string pE    = "wave22_tmp\\E_1870_2_17576_25.txt";
        string pA470 = "wave22_tmp\\A470_15995_4_11250_5.txt";

        string sC1 = ExpandCphfAffinePrime("ca_tools_local\\table\\certificates\\CPHF_10_9547_5_3.txt", 3, 5, pC1);
        string sC2 = ExpandCphfAffinePrime("ca_tools_local\\table\\certificates\\CPHF_11_17873_5_3.txt", 3, 5, pC2);
        string sA0 = ExpandCphfAffinePrime("ca_tools_local\\table\\certificates\\CPHF_15_5625_5_4.txt", 4, 5, pA0);
        string sE  = DecompressGz("ca_tools_local\\table\\arrays\\CA_1870_2_17576_25.txt.gz", pE);

        long n470;
        string sA470 = AssembleRoux(pA0, pC1, pE, 5, 5625, pA470, out n470);
        Console.WriteLine("Rebuilt PR#470 CA({0}; 4, 11250, 5) sha256={1}", n470, sA470);

        File.WriteAllText("wave22_tmp\\ing_hashes.txt",
            string.Format("C1 {0}\nC2 {1}\nA0 {2}\nE {3}\nA470 {4}\n", sC1, sC2, sA0, sE, sA470));

        long n1, n2;
        string r1 = AssembleRoux(pA470, pC1, pE, 5, 9547, null, out n1);
        Console.WriteLine("CHAINED ROUX-1 #1: CA({0}; 4, {1}, 5) sha256={2}", n1, 9547 * 2, r1);
        string r2 = AssembleRoux(pA470, pC2, pE, 5, 11250, null, out n2);
        Console.WriteLine("CHAINED ROUX-1 #2: CA({0}; 4, {1}, 5) sha256={2}", n2, 11250 * 2, r2);

        File.WriteAllText("wave22_tmp\\roux_hashes.txt",
            string.Format("22685 19094 {0}\n23165 22500 {1}\n", r1, r2));
    }
}
