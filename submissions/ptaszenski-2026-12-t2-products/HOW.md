# 27 strength-two covering arrays by direct product (Slid Phi Labs)

Submitted by email on 2026-12-20 by Corey Ptaszenski (Slid Phi Labs), in two messages (20 arrays, then 9 more). The
submitter authorized, by email on 2026-12-22, the deposit of the arrays over 1 MiB on Zenodo under his name with
CC BY 4.0. Of the 29 arrays sent, these 27 are smaller than the best known size at their parameters.
CA(213; 2, 324, 9) and CA(216; 2, 729, 9) are not entered: they tie arrays with more columns that the table took in
first (Matt Van Horn, pull request #318).

Construction: the direct product of two covering arrays of strength two over the same symbols that share constant
rows (Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006), with CA(351; 2, 59049, 9) a product of three.
In each factor the chosen columns are kept and the chosen r rows are moved first. Each column is relabelled so that
those rows are constant. The product takes the Cartesian product of the kept column sets, expanding the first factor
across the second and tiling the second across the first, and drops the r constant rows of the second factor, which
the first already holds. Two different product columns differ in at least one factor, which covers every ordered
pair of symbols in them. The factors, their rows and columns (zero-based), and the table rows they come from are in
materials/proof.json (the first 20) and materials/proof-supplement.json.gz (the other 9, gzip-compressed). The submitter's words: an
established construction, not a claim of a new general construction.

Built from: arrays of this table, credited to their builders as in the table: CA_42_2_8_6.txt, CA_61_2_22_6.txt, CA_49_2_8_7.txt, CA_77_2_16_7.txt, CA_91_2_63_7.txt, CA_88_2_17_8.txt, CA_104_2_33_8.txt, CA_120_2_80_8.txt, CA_121_2_81_8.txt, CA_125_2_82_8.txt, CA_127_2_83_8.txt, CA_135_2_100_8.txt, CA_81_2_10_9.txt, CA_105_2_13_9.txt, CA_117_2_28_9.txt, CA_144_2_82_9.txt, CA_156_2_100_9.txt, CA_160_2_101_9.txt, CA_179_2_133_9.txt, CA_180_2_134_9.txt, CA_180_2_243_9.txt, CA_180_2_244_9.txt.

Program: materials/verified.py rebuilds the first 20 arrays from their factors and checks them, materials/verified-scale.py
does the same for the other 9 (python3 verified-scale.py DIRECTORY, with g++; --verify-only replays the proof without
writing the large files), and materials/verify_pairwise.cpp checks one array (arguments: path N k v). The audit logs
of the submitter's runs are in materials/. The table checks every array itself and runs none of these programs.

AI tools used: yes. The submitter credits OpenAI Astra and C.U.B.E. OMNI by Slid Phi Labs, alongside Corey Ptaszenski,
for implementation, search and verification. He wrote on 2026-12-22 that the exact Astra model version and the split
of the AI's contributions to the construction are still being verified.

Not entered (2026-12-23): CA(229; 2, 2739, 8), CA(231; 2, 2848, 8), CA(272; 2, 2800, 9), CA(349; 2, 28917, 9) and CA(350; 2, 29160, 9) pass the exact check but are above the best known sizes at those parameters, which fell to 228, 228, 270, 346 and 349 by the size rule DP2 in table/derived.csv after arrays entered on 2026-12-22. They stay in the Zenodo record and are taken out of external.csv here. Also not entered: CA(213; 2, 324, 9) and CA(216; 2, 729, 9), which tie arrays entered first in #318.
