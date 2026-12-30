# Not added to the table

Checked on main at 25d61452; it did not pass. Delete this file and start certificate-check.yml for this slug to try again.

## Certificate check: `dospayev-scale-65536`

Checked on main by the certificate workflow (plan: CPHF_7_16384_8_3.txt exact in 1 shard, CPHF_8_32768_8_3.txt exact in 1 shard, CPHF_9_65536_8_3.txt exact in 1 shard, CPHF_6_32768_16_3.txt exact in 1 shard).

**Result: FAIL.**

**1. CPHF_7_16384_8_3.txt** (PASS)

- CPHF(7; 16384, 8, 3) gives CA(3536; 3, 16384, 8), expansion smc-1-affine
- family_sha256 `592336f8239d3cc83bf58f29b3101d44dfc320bdf3ecdf9442a1c1943aa437f7`
- table: exceeds_table; previous best 4040 (row k=16454, VERIFIED S7 canli-2026-11-t3-k100000)
- builds on: cphf-smc2006
- VERIFIED: method fullfast in 1 shard: 732873539584 t-sets checked, uncovered 0

**2. CPHF_8_32768_8_3.txt** (PASS)

- CPHF(8; 32768, 8, 3) gives CA(4040; 3, 32768, 8), expansion smc-1-affine
- family_sha256 `7e01c734d1536daaff8d1bb5222325ccfe7786d89ffe2fc3b859bb659a2dea38`
- table: exceeds_table; previous best 4544 (row k=43712, VERIFIED S7 canli-2026-11-t3-k100000)
- builds on: cphf-smc2006
- VERIFIED: method fullfast in 1 shard: 5863525154816 t-sets checked, uncovered 0

**3. CPHF_9_65536_8_3.txt** (FAIL)

- **the array hash task did not finish; the array cannot be identified**

**4. CPHF_6_32768_16_3.txt** (PASS)

- CPHF(6; 32768, 16, 3) gives CA(24496; 3, 32768, 16), expansion smc-1-affine
- family_sha256 `9c82a77b8cedd6d5e6e12ad1361c947ebbb5d3d18bc0de37d8437ba9528fac23`
- table: exceeds_table; previous best 28576 (row k=82958, VERIFIED S7 canli-2026-11-t3-k100000)
- builds on: cphf-smc2006
- VERIFIED: method fullfast in 1 shard: 5863525154816 t-sets checked, uncovered 0


## Certificate check: `dospayev-scale-65536`

Checked again on main against the table at this moment.

**Result: FAIL.**

**1. (result)** (FAIL)

- **the certificate workflow did not pass this submission; see its report**


Not applied: the submission did not pass.
