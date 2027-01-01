# Partial doubling of 28 affine expansions

AI tools used: yes

Construction: Chateauneuf–Kreher partial doubling at strength three, following [Dohyeon Kim](../kimdohyeon-t3-partial-doubling-2026-12/HOW.md). Rushikesh Jawale used OpenAI Codex to scan, reconstruct and check these cases. See [issue 519](https://github.com/chrispbsmolen/ca-tools/issues/519). No new construction or optimality claimed.

Built from: Arhan Canli (Quantavane) supplied the affine hash families A in table/certificates, expanded using smc-1-affine. B is the indicated strength-two array from table/arrays. The JSON files give the exact table array hashes. The ingredient and method credits also appear in constructions.csv.

Program: From the repository root run `python3 tools/construction_cert.py submissions/jawale-2027-01-ckpart/NAME.json` for each certificate below. See [ckpart-1](../../tools/CONSTRUCTION_CERT.md) and the checker by Christopher Smolen. No random choices are needed. Copy the first d columns of A after its h columns. For each shift from 1 to v minus 1, append every B row with its first d values, its final value repeated h minus d times, then its first d values shifted modulo v. The output has A rows plus (v minus 1) times the row count of B. Both inputs were checked against table hashes during local reconstruction.

| Certificate | A family | B array | B credit | d |
|---|---|---|---|---|
| ckpart-4-90728.json | CPHF_16_90723_4_3.txt | CA_19_2_6_4.txt | Meagher and Stevens 2005 | 5 |
| ckpart-4-90727.json | CPHF_16_90723_4_3.txt | CA_16_2_5_4.txt | R. C. Bose (orthogonal array) | 4 |
| ckpart-4-49768.json | CPHF_15_49763_4_3.txt | CA_19_2_6_4.txt | Meagher and Stevens 2005 | 5 |
| ckpart-4-49767.json | CPHF_15_49763_4_3.txt | CA_16_2_5_4.txt | R. C. Bose (orthogonal array) | 4 |
| ckpart-4-15184.json | CPHF_13_15179_4_3.txt | CA_19_2_6_4.txt | Meagher and Stevens 2005 | 5 |
| ckpart-4-15183.json | CPHF_13_15179_4_3.txt | CA_16_2_5_4.txt | R. C. Bose (orthogonal array) | 4 |
| ckpart-5-75085.json | CPHF_13_75079_5_3.txt | CA_29_2_7_5.txt | Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006 | 6 |
| ckpart-5-75084.json | CPHF_13_75079_5_3.txt | CA_25_2_6_5.txt | R. C. Bose (orthogonal array) | 5 |
| ckpart-5-36554.json | CPHF_12_36548_5_3.txt | CA_29_2_7_5.txt | Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006 | 6 |
| ckpart-5-36553.json | CPHF_12_36548_5_3.txt | CA_25_2_6_5.txt | R. C. Bose (orthogonal array) | 5 |
| ckpart-5-17879.json | CPHF_11_17873_5_3.txt | CA_29_2_7_5.txt | Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006 | 6 |
| ckpart-5-17878.json | CPHF_11_17873_5_3.txt | CA_25_2_6_5.txt | R. C. Bose (orthogonal array) | 5 |
| ckpart-7-55589.json | CPHF_10_55581_7_3.txt | CA_55_2_9_7.txt | Lkhagvajargal Batzorig | 8 |
| ckpart-7-55588.json | CPHF_10_55581_7_3.txt | CA_49_2_8_7.txt | R. C. Bose (orthogonal array) | 7 |
| ckpart-7-22542.json | CPHF_9_22534_7_3.txt | CA_55_2_9_7.txt | Lkhagvajargal Batzorig | 8 |
| ckpart-7-22541.json | CPHF_9_22534_7_3.txt | CA_49_2_8_7.txt | R. C. Bose (orthogonal array) | 7 |
| ckpart-9-77657.json | CPHF_9_77648_9_3.txt | CA_81_2_10_9.txt | R. C. Bose (orthogonal array) | 9 |
| ckpart-9-27347.json | CPHF_8_27338_9_3.txt | CA_81_2_10_9.txt | R. C. Bose (orthogonal array) | 9 |
| ckpart-9-10009.json | CPHF_7_10000_9_3.txt | CA_81_2_10_9.txt | R. C. Bose (orthogonal array) | 9 |
| ckpart-11-64014.json | CPHF_8_64003_11_3.txt | CA_121_2_12_11.txt | Christopher Smolen | 11 |
| ckpart-11-20736.json | CPHF_7_20725_11_3.txt | CA_121_2_12_11.txt | Christopher Smolen | 11 |
| ckpart-13-38428.json | CPHF_7_38415_13_3.txt | CA_169_2_14_13.txt | Christopher Smolen | 13 |
| ckpart-13-11301.json | CPHF_6_11288_13_3.txt | CA_169_2_14_13.txt | Christopher Smolen | 13 |
| ckpart-17-26618.json | CPHF_6_26601_17_3.txt | CA_289_2_18_17.txt | Christopher Smolen | 17 |
| ckpart-19-37457.json | CPHF_6_37438_19_3.txt | CA_361_2_20_19.txt | Christopher Smolen | 19 |
| ckpart-23-64326.json | CPHF_6_64303_23_3.txt | CA_529_2_24_23.txt | Christopher Smolen | 23 |
| ckpart-23-13894.json | CPHF_5_13871_23_3.txt | CA_529_2_24_23.txt | Christopher Smolen | 23 |
| ckpart-25-84314.json | CPHF_6_84289_25_3.txt | CA_625_2_26_25.txt | Christopher Smolen | 25 |
