# Not added to the table

Checked again on main at 3f86461e; it did not pass. Delete this file to try again (deleting it also starts the sharded exact checks of certificate-check.yml again).

```
claim 1: https://zenodo.org/records/25620745/files/repaired-3way-wide-part05.zip::CA_8060_3_10000_10.txt
note: the exact check by both checkers does not fit the budget of the shards of certificate-check.yml
  PASS screened exceeds_table (previous best 8929)
claim 2: https://zenodo.org/records/25620745/files/repaired-3way-wide-part04.zip::CA_12516_3_6266_12.txt
note: the exact check by both checkers does not fit the budget of the shards of certificate-check.yml
  PASS screened exceeds_table (previous best 12839)
claim 3: https://zenodo.org/records/25620745/files/repaired-3way-wide-part03.zip::CA_12828_3_7469_12.txt
note: the exact check by both checkers does not fit the budget of the shards of certificate-check.yml
  PASS screened exceeds_table (previous best 13007)
claim 4: https://zenodo.org/records/25620745/files/repaired-3way-wide-part01.zip::CA_53984_3_3871_21.txt
note: the exact check by both checkers does not fit the budget of the shards of certificate-check.yml
  PASS screened exceeds_table (previous best 56830)
claim 5: https://zenodo.org/records/25620745/files/repaired-3way-wide-part02.zip::CA_55836_3_3480_22.txt
note: the exact check by both checkers does not fit the budget of the shards of certificate-check.yml
  PASS screened exceeds_table (previous best 57705)
claim 6: https://zenodo.org/records/25620745/files/repaired-4way-wide-part02.zip::CA_136032_4_250_12.txt
note: sharded exact check on main: ca_verify c6bb97b7c946, every one of the 158882750 column sets checked, in 2 shards merged by tools/ca_shard_merge.py, and by the second check, ca_crosscheck 708c27a63edd, every one of the 158882750 column sets checked, in 4 shards merged by tools/ca_shard_merge.py
  PASS verified exceeds_table (previous best 140568)
claim 7: https://zenodo.org/records/25620745/files/repaired-4way-wide-part01.zip::CA_282660_4_346_14.txt
note: the exact check by both checkers does not fit the budget of the shards of certificate-check.yml
  PASS screened exceeds_table (previous best 327372)
claim 8: https://zenodo.org/records/25620745/files/repaired-5way-wide-part04.zip::CA_100836_5_209_6.txt
note: the exact check by both checkers does not fit the budget of the shards of certificate-check.yml
  PASS screened exceeds_table (previous best 146417)
claim 9: https://zenodo.org/records/25620745/files/repaired-5way-wide-part05.zip::CA_601600_5_51_10.txt
note: sharded exact check on main: ca_verify c6bb97b7c946, every one of the 2349060 column sets checked, in 3 shards merged by tools/ca_shard_merge.py, and by the second check, ca_crosscheck 708c27a63edd, every one of the 2349060 column sets checked, in 1 shard merged by tools/ca_shard_merge.py
  PASS verified exceeds_table (previous best 644169)
claim 10: https://zenodo.org/records/25620745/files/repaired-5way-wide-part04.zip::CA_652990_5_69_10.txt
note: sharded exact check on main: ca_verify c6bb97b7c946, every one of the 11238513 column sets checked, in 11 shards merged by tools/ca_shard_merge.py, and by the second check, ca_crosscheck 708c27a63edd, every one of the 11238513 column sets checked, in 3 shards merged by tools/ca_shard_merge.py
  PASS verified exceeds_table (previous best 790579)
claim 11: https://zenodo.org/records/25620745/files/repaired-5way-wide-part03.zip::CA_741310_5_90_10.txt
note: the exact check by both checkers does not fit the budget of the shards of certificate-check.yml
  FAIL screen window 2 of 20: ran out of budget
claim 12: https://zenodo.org/records/25620745/files/repaired-5way-wide-part02.zip::CA_763880_5_100_10.txt
  FAIL download incomplete: 42035649 of None bytes after 6 tries
claim 13: https://zenodo.org/records/25620745/files/repaired-5way-wide-part01.zip::CA_1397808_5_52_12.txt
note: sharded exact check on main: ca_verify c6bb97b7c946, every one of the 2598960 column sets checked, in 12 shards merged by tools/ca_shard_merge.py, and by the second check, ca_crosscheck 708c27a63edd, every one of the 2598960 column sets checked, in 3 shards merged by tools/ca_shard_merge.py
  PASS verified exceeds_table (previous best 1454399)
claim 14: https://zenodo.org/records/25620745/files/repaired-6way-wide.zip::CA_392250_6_36_6.txt
note: sharded exact check on main: ca_verify c6bb97b7c946, every one of the 1947792 column sets checked, in 2 shards merged by tools/ca_shard_merge.py, and by the second check, ca_crosscheck 708c27a63edd, every one of the 1947792 column sets checked, in 1 shard merged by tools/ca_shard_merge.py
  PASS verified exceeds_table (previous best 587879)
claim 15: https://zenodo.org/records/25620745/files/repaired-6way-wide.zip::CA_426186_6_41_6.txt
note: sharded exact check on main: ca_verify c6bb97b7c946, every one of the 4496388 column sets checked, in 4 shards merged by tools/ca_shard_merge.py, and by the second check, ca_crosscheck 708c27a63edd, every one of the 4496388 column sets checked, in 1 shard merged by tools/ca_shard_merge.py
  FAIL download incomplete: 37042772 of None bytes after 6 tries
claim 16: https://zenodo.org/records/25620745/files/repaired-6way-wide.zip::CA_470592_6_51_6.txt
note: sharded exact check on main: ca_verify c6bb97b7c946, every one of the 18009460 column sets checked, in 14 shards merged by tools/ca_shard_merge.py, and by the second check, ca_crosscheck 708c27a63edd, every one of the 18009460 column sets checked, in 4 shards merged by tools/ca_shard_merge.py
  PASS verified exceeds_table (previous best 705521)
claim 17: https://zenodo.org/records/25620745/files/repaired-6way-wide.zip::CA_486828_6_55_6.txt
note: sharded exact check on main: ca_count a49ca4694ad2, every one of the 28989675 column sets checked, in 3 shards merged by tools/ca_shard_merge.py, and by the second check, ca_crosscheck 708c27a63edd, every one of the 28989675 column sets checked, in 7 shards merged by tools/ca_shard_merge.py
  FAIL download incomplete: 0 of None bytes after 6 tries
Not every claim passed; nothing applied.
```
