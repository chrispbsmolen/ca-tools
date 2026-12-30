# Changes to the table's files

This file announces changes to the files that programs read (`table/ca_table.csv` and the files
named in `table/CONVENTIONS.md`, section 5): new columns and new values of a closed list, each at
least 30 days before its first use.





## 2026-12-30: a step of table/ca_frame.csv is two lines where an array covers only part of it

- When the table has no array for a step of the frame file but has one of the same N with fewer columns, the step is now
  two lines with the same N. The first ends at the widest such array and `get` and `get_ref` point to it. The second goes
  on to the end of the step with `get` none, as before. For example, at t = 2 and v = 4 the step of 32 rows for up to 48
  columns is a line to 37 columns, with the array, and a line to 48.
- Before this, a lookup at 37 columns said that there is no array, and there was one. This was so at 13 steps.
- The columns keep their names, order and meaning, no line that was there changes, and no size changes. A program that
  takes the line with the smallest k at or above its own, or the smallest N among those lines, gets the same N. A program
  that expects each N once at a t and v has to allow two lines (`table/CONVENTIONS.md`, section 4).
- The table page and the site cut the step at the same width. The consistency check fails when a line hides an array.
- `tools/build_frame.py`, `tools/render_table.py`, `tools/build_site.py`, `tools/consistency.py`; tests:
  `tools/tests_frame/test_build_frame.py`, `tools/tests_frame/test_frame_invariants.py`.

## 2026-12-30: column rebuild_from in table/ca_frame.csv, recorded late

- `table/ca_frame.csv` has a column `rebuild_from` at its end since the commit
  05f60bc1742eb8b63f1726d1ca7eba716ae7e0e1 of 2026-12-03: on a row line, where the table says how
  the array is made, which is the family in `table/certificates/` or `table/cphf_families/` when
  the table holds one, else the HOW.md of the submission the row came from, else empty. It is empty
  on a derived line (`table/CONVENTIONS.md`, section 7).
- The column was added at once, without the 30 days' notice of section 5, and this file had no
  entry for it until today. The entry of 2026-12-18 below names the column as one that exists.
  No file changes its columns with this entry.

## 2026-12-30: construction certificates for Jayden Ling's arrays from PSL(2, q)

- `tools/construction_cert.py` knows one more construction, `pslpair-1`: for a prime q with q = 3 mod 4 the array
  CA(q(q^2 - 1)/4 + v; 3, q + 1, v) with v = (q + 1)/2 of Jayden Ling, in the row order of the function `jlCA` of Ulrike
  Grömping's R package CAs. The checker builds the array and checks its coverage exactly, one column set from each
  orbit of its symmetry, without using the proof of the construction.
- A large array of this kind can be submitted as its certificate, without a deposit. No column and no value of a closed
  list of a table file changes.
- `tools/CONSTRUCTION_CERT.md`, `submissions/README.md`; test: `tools/tests_construction/test_pslpair.py`.

## 2026-12-28: a submission with files above 1 MiB says who posts them on Zenodo

- The pull request form has a new line, `Zenodo (table or own):`. With `table`, the table posts the files with the
  submitter as the creator. With `own`, the submitter has 3 days from opening the pull request to post them and list
  them in `external.csv`. After 3 days the table posts them.
- The check "Contact details" fails until it is answered. It is asked only when there are files above 1 MiB. It
  replaces the comment that asked the same. Pull requests opened before 2026-12-29 are not asked.
- `tools/pr_contact.py`, `.github/workflows/pr-contact.yml`; test: `tools/tests_contact/test_pr_contact.py`.

## 2026-12-28: an easier start for submissions

- The example submission is now `submissions/_example/`, so it is at the top of the folder. Its `HOW.md` has an empty line
  between the required lines, so GitHub shows each on a line of its own.
- `table/REFERENCES.md` lists the works of `table/references.csv` as a page to read, grouped by method and sorted by
  author. It is made by `tools/references_page.py`, and the consistency check fails when the two differ.
- `submissions/README.md` says in a short table what goes in the last five columns of `claims.csv`, and how to credit an
  array built with somebody else's construction.
- With thanks to Ulrike Grömping, who suggested these improvements.
- No rule for a submission changes. Test: `tools/tests_credit/test_references_page.py`.

## 2026-12-28: new column check in table/ca_frame.csv, first used no earlier than 2027-01-27

- `table/ca_frame.csv` will gain one column, `check`, added at the end. The existing columns keep their names, order
  and meaning.
- It says what was checked here for the size of the line. Its values are a closed list: `direct`, `certificate`,
  `certificate + fusing`, `certificate by theorem` and `construction certificate` (the check methods of
  `check_method()` in `table/ca_table.py`), then `inputs`, `failed` and `none`.
- On a row line it is the check method of the array that get points to. Where the line has no array it is the method of
  the first tied VERIFIED row, `failed` when the named CITED row has a DISPUTED row beside it, and `none` otherwise.
- On a derived line it is `inputs` when every input row is VERIFIED and `none` otherwise. No array of a derived size is
  built or checked here. The tier of a derived line stays the tier of its weakest input.
- Why: tier VERIFIED on a line of the frame does not say whether an array of that size was checked, and a disputed size
  shows no mark there. `tier`, `get` and the rows of `table/ca_table.csv` already hold all of this, and the new column
  puts it on the line (CONVENTIONS.md, section 7).

## 2026-12-28: the check method names the families proved by theorem

- `check_method()` in `table/ca_table.py` and `table/ca_table.R` returns "certificate by theorem" for a VERIFIED row
  stamped `gbush_cert`, a generalized Bush family of Shokri, Moura and Stevens. Such a family is rebuilt from its
  parameters and every hypothesis of their theorem is checked exactly, and no set of columns is checked. These rows were
  returned as "certificate" before, which means a covering perfect hash family checked exactly.
- A reader who limits the count with `counted(rows, methods=...)` or `counted_rows(tab, methods = ...)` and lists
  "certificate" no longer counts these rows, and adds "certificate by theorem" to count them. The default counts every
  method, as before.
- No row, tier or stamp changes. `table/CONVENTIONS.md` (version 1.15, section 3), `table/README.md`, the page and the
  site say that VERIFIED is an exact check of one of five kinds, and that only "direct" reads an array column set by
  column set.
- `table/ca_table.py`, `table/ca_table.R`, `tools/render_table.py`, `tools/build_site.py`; test:
  `tools/cphf/tests/test_gbush_cert.py`.

## 2026-12-28: a credit can say who did what when files go to Zenodo

- The creators of a Zenodo record are read from credits such as "Ana Lima (the construction and the size), Ben Okafor
  (the array)", the form the table uses. Since earlier that day such a credit stopped the workflow.
- Somebody credited only for an ingredient or a starting array, and a published work, stay credited in the table and are
  not listed as creators of the record.
- `tools/zenodo_deposit.py`; test: `tools/tests_array_lock/test_zenodo_deposit.py`.

## 2026-12-28: a tie goes to whoever submitted first

- When two arrays have the same size, the one submitted first counts as first: the day and time its pull request was
  opened or its email arrived (CONVENTIONS.md, section 9). The check of a submission used to give the tie to the array
  that entered the table first.
- On main, a tie that was submitted later stays out and no longer holds back the other arrays of its submission.
- Dates corrected in `table/priority.csv`. 13 submissions with large arrays had the date of a second pull request, not of
  their own. 22 submissions that came by email now have the time of the email. No size changes in the table.
- A certificate that others have overtaken since its pull request was checked is still checked exactly and enters.
- `tools/check_submission.py`, `tools/priority.py`, `tools/external_array.py`, `tools/check_certificates.py`,
  `tools/check_constructions.py`; tests: `tools/tests_submission/test_merged_above.py`,
  `tools/tests_frame/test_priority.py`.

## 2026-12-28: a submission with files above 1 MiB takes one step

- The maintainer's label `deposit` now accepts the whole submission. When every check is green, the workflow puts the
  files above 1 MiB in a Zenodo record, puts the submission in the repository as one commit in the submitter's name, and
  closes the pull request. Before, it made a branch, and a second pull request from it went through every check again.
- It goes ahead only for a pull request that adds new submission folders and nothing else, and only when the label is
  newer than the last push. Any other pull request is merged by the maintainer as before.
- The creators of the record are the names in the `credit` column. A credit that is not only names stops the workflow
  before anything is published.
- One pull request gets one record, however the workflow was started.
- A submission whose files go to Zenodo is dated by the submitter's own pull request (`table/priority.csv`). Before, the
  date was that of the second pull request.
- The checks after a merge use at most 10 machines at a time, and the long checks 5, so new pull requests do not wait.
- `tools/zenodo_deposit.py`, `tools/priority.py`; tests: `tools/tests_array_lock/test_zenodo_deposit.py`,
  `tools/tests_frame/test_priority.py`.

## 2026-12-26: a starting array named by a file with its hash part is read as that one array

- When a claim names its starting array by file name and the name carries a hash part
  (`CA_15_2_20_3_fd13075b.txt`), the check adds the methods of that array's row only. Before, it added the methods of
  every array of that size in the table. The table holds two arrays CA(15; 2, 20, 3), one from the CA Extender data and
  one built by tabu search, so a claim built from the second was given `caex-tjaa2021` as well.
- A name without a hash part, and `CA(N; t, k, v)`, are read as before. The Credit check reads names the same way.
- `tools/builds_on.py` (`named_hashes`, `the_named`), `tools/credit_check.py`; test:
  `tools/tests_credit/test_credit_check.py`.
- Yin's 2003 paper on difference covering arrays is in `table/references.csv`, as `dca-y2003`.

## 2026-12-26: arrays too large for one run are checked in full in parts

- An array whose exact check was over the budget of `certificate-check.yml` (400 core-hours by the doubled estimate) stayed
  SCREENED, or out of the table when it was too large even to be screened. Now `long-check.yml` checks it in full with both
  checkers, in parts of at most 2.5 hours over several runs. Finished parts are kept, and a part that breaks off is run
  again on its own. When every part is there, `tools/ca_shard_merge.py` proves that every set of t columns was checked exactly
  once, and the array enters as VERIFIED. At most 10 parts run at a time, so new submissions do not wait for them. The
  limit is 6,000 core-hours per array.
- `tools/long_check.py`; test: `tools/tests_submission/test_long_check.py`.

## 2026-12-26: an array whose check cannot be finished no longer holds back the rest of its deposit

- An array kept in a deposit (`external.csv`) whose check could not be finished kept every array of its submission out of
  the table. This happened to `bharti-2026-12-repaired-codes-wide`: three files did not download completely and one
  array was too large to screen in the time per array, so 17 arrays stayed out, though none had failed. Now such an array
  is left out and named in `NOT_APPLIED.md`, and the arrays that passed enter. Deleting that file checks only the
  arrays left out. An array that fails a check still keeps its whole submission out.
- A download that fails is tried again up to seven times, after waits of 5 seconds to 5 minutes or as long as the
  server asks. Before, it was tried six times without a wait. A complete file from a server that does not state its length is now
  recognised as complete.
- The folder named above is checked again with this change.
- Tests: `tools/tests_submission/test_external_download.py`, `tools/tests_submission/test_deposit_shards.py`,
  `tools/tests_table_run/test_table_run.py`.

## 2026-12-26: many small covering perfect hash families in one submission

- `certificate-check.yml` gave every family two jobs, one for its exact check and one for the hash of its array. GitHub
  runs at most 256 jobs at once from one list, so `bharti-2026-12-restricted-cphf`, with 133 families of a second or
  less each, could not be checked, and 8 of them would have entered as SCREENED for want of jobs. Now up to 20 small
  families share a job. Each is still checked on its own, with output files of its own, and the results are combined
  as before.
- Test: `tools/cphf/tests/test_certificates.py`.

## 2026-12-25: a correction of the notes of an entered submission no longer fails

- A pull request that changes only the notes (`HOW.md`) of a submission already in the table was checked in full, and
  its arrays failed as duplicates of themselves. Now the check passes and the comment says that no array changed. It
  also says so when the pull request comes from another account than the submission. A pull request that adds, removes
  or renames a file, or changes any other file, is checked in full as before.
- `tools/notes_only.py`; test: `tools/tests_report/test_notes_only.py`.

## 2026-12-25: the bot's comment links the contributor sign-up for first-timers

- The comment with the result of the check begins with the link to the contributor sign-up when the author has no
  merged pull request here. Before, the link was in the submission guide, the pull request template and the log of the
  Contact details check, so someone whose checks passed might never see it.
- Test: `tools/tests_report/test_report_comment.py`.

## 2026-12-25: the 36 deposit rows entered on one checker pass the second

- `ca_crosscheck` checked every column set of the 36 deposit rows entered since 2026-12-20 on one checker, and found
  no gap (Second check, run 51701416688).
- `table/second_checks.csv` lists them, with the version of the checker, the date and the run. The rows themselves
  are not changed. `tools/consistency.py --check` compares the file with the table.
- `tools/second_check_rows.py --record` writes the file from the results of a run, and the workflow skips the rows
  it lists.

## 2026-12-24: a second check for deposit rows entered on one checker

- `.github/workflows/second-check.yml`, started by hand, checks the deposit rows entered since a given date with
  `ca_crosscheck`, in shards (`tools/second_check_rows.py`). It downloads each array, compares its sha256 with the
  row's, and reports which rows pass. The default date, 2026-12-20, takes the 36 rows named in the entries below.
- It writes nothing to the table.
- Test: `tools/tests_submission/test_second_check_rows.py`.

## 2026-12-24: a typing error in a claim's size no longer stops the check

- After the change below, a claim with fewer columns than its strength (k below t), or another size no array can have,
  stopped `check_submission.py` with an error in place of a report. No submission met it. Such a claim now fails with
  the reason again, and the other claims of the submission are checked.
- Tests: `tools/tests_submission/test_deposit_shards.py`; `tools/cphf/tests/test_certificates.py` found it.

## 2026-12-24: the second check covers deposits and arrays checked in shards

- An array kept in a deposit (`external.csv`), or too slow for the table workflow and checked in shards by
  `certificate-check.yml`, entered on `ca_verify` (or `ca_count`) alone. Now `ca_crosscheck` checks it too, and it
  enters as VERIFIED only when both checkers pass it. The same holds for a SCREENED array checked on request
  (`upgrade.csv`). A gap found by either checker fails the array. If the second check does not finish, nothing enters.
- `ca_crosscheck` takes a shard, `SHARD/NSHARDS` or `SHARD/NSHARDS/p`, with the same meaning as for `ca_verify`.
  `tools/ca_shard_merge.py` proves that its shards checked every column set exactly once. The two checkers may run in
  different numbers of shards, and the output of one is never read as the other's.
- `ca_crosscheck` can also keep its intersections as lists of rows instead of bitsets, with the same answer. For
  CA(4819690; 6, 12, 14) that is about half a GB on two threads, where the bitsets need 152 GB per thread. It takes
  the cheaper form unless told `sets` or `lists`.
- In a deposit, a second check that cannot run or does not finish is reported as a fault of the check: nothing
  enters, no `NOT_APPLIED.md` is written, and the next run tries again.
- An array whose exact check by either checker is over the budget of the shards enters as SCREENED, not VERIFIED. Of
  the 3,999 VERIFIED arrays that `ca_verify` checked, the second check would be over the budget for 5.
- The notes of a new VERIFIED array row name both checkers.
- Not covered: rows entered before this change. 36 deposit rows entered since 2026-12-20 have had one checker; they
  stay in the table and are to be checked again. Arrays screened by windows, and arrays given by a covering perfect
  hash family or a construction certificate, have checks of their own.
- No file of the table changes.
- Tests: `tools/tests_crosscheck/test_crosscheck.py`, `tools/tests_submission/test_deposit_shards.py`,
  `test_claim_shards.py` and `test_ca_count.py`.

## 2026-12-24: an array enters only when both checkers pass it

- When `ca_crosscheck` could not run, or did not finish in its budget, a submitted array entered on
  `ca_verify`'s full check alone. Now it does not. If the second check cannot run it is run again on one thread
  with up to 13 GB; if it still cannot, the claim fails, and the report says that this is a fault of the check
  and not of the array. If it runs out of time on the pull request the claim waits: after the merge it is run
  again, for up to two hours, and the array enters only if both pass it. If it does not finish there either,
  nothing enters and the check on main turns red. The report counts how the second checks ended.
- In the pull request reports from 2026-12-20 to 2026-12-24 the second check agreed 246 times, did not finish 8
  times and could not run 2 times. Those 10 arrays (#345, #346) entered later through a deposit.
- `ca_crosscheck` and `ca_count` could print VERIFIED for any array when none of their threads could start (for
  want of memory): they had checked no column set and found no gap. `ca_crosscheck` did so under a small memory
  limit; no such run of the table's checks is known. All three C checkers now stop with exit 2 when a thread
  cannot start, and print VERIFIED only when the number of column sets checked is the number there are.
- `ca_crosscheck` takes the memory it may use as a last argument (GB, default 4).
- Still not covered by the second check: arrays screened by windows, arrays kept in a deposit (`external.csv`),
  and arrays checked in shards by `certificate-check.yml`.
- No file of the table changes.
- Tests: `tools/tests_submission/test_second_check.py`, `tools/tests_crosscheck/test_crosscheck.py`.

## 2026-12-24: the report bot posts nothing a pull request outside its folder wrote

- `verify-report.yml` posted the report of a pull request that changes files outside `submissions/<slug>/`
  under a note that it is not trusted. Such a pull request can change the workflow that writes the report, so
  its author could make the bot post any text. The comment is now a FAIL message, the paths outside the folder
  and a link to the run, and the report is not downloaded.
- A file moved into the folder counts under its old name too, and a list of changed files that is not complete
  (GitHub gives at most 3,000) is not trusted. If the branch moved after the run, nothing is posted.
- No @name in a posted report notifies anybody, and a file name with unusual characters is not repeated.
- The logic is in `tools/report_comment.py`. Test: `tools/tests_report/test_report_comment.py`, which runs the
  workflow's own steps against a made-up pull request.
- No file of the table changes.

## 2026-12-22: builds_on in words fails the pull request check

- A `builds_on` written in words, not as ids from `table/references.csv` or `new` with a link, now fails
  the check on the pull request, so it cannot be merged until it is fixed. Since 2026-12-05 it had been a
  note, and the maintainer was to add the ids before the merge. Raso's #324 and Christie and Stefanitsis's
  #320 to #322 were merged without them, and the run on main held their rows. The arrays' own results are
  still reported in full.
- `ca_verify.c` stops with exit 2 on an entry it does not know, as `ca_verify.py` does. It used to skip it: a
  column of letters vanished, and "1y" was read as 1, so such a file could pass. Its parameters are read
  whole too ("2abc" is an error). The test of the two checkers gives both such files.
- Fixes to the changes of 2026-12-21 and 2026-12-22: `consistency.py` reads README.md only where it exists,
  and `headline.py` counts a VERIFIED row whose array is nowhere the table points to instead of stopping
  (the slow suites of the upgrades and the construction route run on a copy without README.md and plant such
  a row). The CPHF certificate test builds `ca_crosscheck` beside `ca_verify`, which the submission check
  needs since 2026-12-21. All three had turned the slow tests on main red.

## 2026-12-22: one source for the headline numbers, verifier tests in CI, security fixes

From a review of the public repository at c0eed13.

- Headline numbers. `tools/headline.py` computes the entries, VERIFIED rows and arrays to download once.
  The site's front page, the counts in `table/README.md` and a new generated sentence in `README.md` (which
  replaces "more than 2,700 verified sizes") all take them from there, and `consistency.py --check` fails
  when either README is out of date. `table/README.md` now gives the arrays to download (stored here and on
  Zenodo) and where the array of each VERIFIED row is, in place of "VERIFIED rows without a stored array",
  which counted the 823 rows whose array is on Zenodo.
- `ca_verify.py` exits 2 on every error (an empty file, a bad entry, ragged rows, a missing file, bad
  arguments), as `ca_verify.c` does. Before, these raised an uncaught exception and exited 1, which means
  "gaps found". It also passed an array with fewer columns than t as VERIFIED, and now exits 2 as
  `ca_verify.c` does. Test: `tools/tests_ca_verify/test_ca_verify_py.py`.
- The differential test of `ca_verify.c` against its first version and its mutation test now run in CI (a
  quick differential test on every push and pull request, the full one and the mutants on main and
  nightly). They kept their working files in the repository, and the working folder of a failed run had
  been committed. It is removed, and they now use the system's temporary folder.
- Every action in the workflows is pinned to a full commit SHA. SECURITY.md, Dependabot updates of the
  action pins and a CodeQL workflow are added.
- `zenodo-deposit.yml` no longer has a `pull_request_target` trigger. GitHub has blocked that trigger in
  public repositories since 2 December 2026, so the label "deposit" had stopped starting the job (a startup
  failure on 19 December). Deposits still start when a pull request's check finishes, or by hand. Values from
  the pull request reach its script through environment variables.
- The commits that `table-page.yml` and `zenodo-deposit.yml` make carry the workflow's identity
  (github-actions[bot]), not the maintainer's.
- `consistency.py` reads the arithmetic of `table/derived.csv` with a small evaluator of the parsed expression,
  in place of `eval`. It gives the same value on all 1,487 lines.
- CONTRIBUTING.md and rule 7 of `submissions/README.md` say how fixes from others are reviewed and taken
  in, and CONTRIBUTING.md gives the entry rule of 2026-12-20.

## 2026-12-21: sitemap dates follow each page's last change

- `sitemap.xml` gave every page the same date, so the dates told search engines nothing. Each page is now
  dated by the build in which its content last changed. The footer line naming the build's commit and date is
  left out of a page's fingerprint.
- Each build publishes `assets/page_hashes.json` (a fingerprint and date for each page) and reads the one from
  the live site, so an unchanged page keeps its date from build to build. If that file cannot be read, every
  page is dated by the build, as on the first build, and the build log says so.
- Test: `tools/tests_site/test_sitemap_dates.py`.
- `docs/llms.txt` still said a larger checked array is recorded. It now gives the rule of 2026-12-20: an array
  enters only if it beats the best known size, or ties it where no array is held.

## 2026-12-20: a second exact check of every fully checked array (tools/ca_crosscheck.c)

- `tools/ca_crosscheck.c` checks a covering array exactly by a method of its own: for each column and
  symbol the set of rows holding it, and an intersection of those sets for every tuple of every t columns.
  It was written apart from `ca_verify.c`, so a fault in one is not repeated in the other.
- `tools/check_submission.py` runs it on every array that passes a full `ca_verify` check. If it finds a
  tuple missing, the claim fails with "THE TWO CHECKERS DISAGREE" and the array does not enter until the
  maintainer finds which checker is wrong. If it does not finish in the budget or cannot run, the array
  stands on `ca_verify`'s full check and the report says so. The check stops with an error when the program
  is missing (`--crosscheck`, default `ca_crosscheck` beside `ca_verify`).
- Not yet covered: arrays screened by windows, and arrays checked in shards by `certificate-check.yml`.
- Tests: `tools/tests_crosscheck/test_crosscheck.py` (3,000 random arrays against `ca_verify` and a plain
  count, arrays of the table with a broken copy of each, malformed input) and
  `tools/tests_submission/test_second_check.py`.

## 2026-12-20: lower bounds are checked before they enter

- The bounds page and `tools/lower_bounds.py` said the table does not referee proofs. That was wrong as a
  statement of the rule. The proof of every lower bound is checked before the bound enters. A bound from
  a public preprint whose data has a DOI enters only if it holds, marked preprint, and becomes published
  when the paper is published. The entry of 2026-12-18 below is corrected by this one. No file changes
  its columns.

## 2026-12-20: only ties and beats of the best known size enter

- Every check of a submission (arrays, certificates, constructions, external arrays) now compares a claim
  with the best known size, which is the smaller of the table's rows and the sizes its rules give in
  `table/derived.csv` at the same t and v and at least k columns. A claim above it fails as not an
  improvement, where before it was entered with the note "not an improvement". A claim that ties the
  best known size enters only where the table holds no array at that size yet; a tie with an array it
  already holds fails. No file changes its columns; `above_table` no longer appears for new rows.

## 2026-12-18: hash family files above 1 MiB kept on Zenodo

- A covering perfect hash family file above 1 MiB can now enter the table like a large array. It stays in
  a Zenodo record, the submitter's own (`submissions/<slug>/external_families.csv`: file, location,
  sha256) or one the table's deposit workflow makes with the submitter as creator. Every check reads it
  from the record and refuses it unless its SHA-256 is the listed one. After entry it is listed in the new
  file `table/certificates/EXTERNAL_FAMILIES.csv` (file, location, sha256, bytes) instead of being stored
  in `table/certificates/`. `table/certificates/CERTIFICATES.csv` and `table/ca_frame.csv` keep their
  columns. For such a family the frame's rebuild_from holds the record's location and its get_ref
  starts with the download command (`tools/external_family.py --fetch`).

## 2026-12-18: column status at the end of table/lower_bounds.csv and table/lower_bound_seeds.csv

- `table/lower_bounds.csv` and `table/lower_bound_seeds.csv` gain a last column, status, with the
  value published or preprint. A bound is published when every paper behind it is published in a
  journal or book, and preprint when it rests on a public preprint whose data has a DOI. A bound
  derived from a preprint bound (rule R2, fixing a symbol) is preprint too. At an equal value a
  published bound is shown before a preprint one. When a preprint is published its bound becomes
  published, and if an error is found it comes out. The table does not referee proofs. Neither file
  is under the promise of CONVENTIONS.md section 5, and `table/ca_frame.csv` keeps its columns, so
  the column is filled from this date. The first preprint bounds are CAN(3, 28, 2) >= 20 and
  CAN(7, 32, 2) >= 335 (Y. Tao, doi:10.5281/zenodo.25047109) and CAN(2, 9, 7) >= 55 (C. Nelson,
  doi:10.5281/zenodo.25343103).

## 2026-12-01: column arrays at the end of table/priority.csv

- `table/priority.csv` gains a fifth column, arrays. It is empty when a line covers every array of its
  submission, as every line before this date does, or lists the SHA-256 values (`array_sha256` of
  `table/ca_table.csv`), separated by ";", of the only arrays the line dates. Readers that take the
  earliest line of a submission as its date should skip lines with arrays filled in, or apply them to
  the named arrays only (`tools/priority.py`, CONVENTIONS.md section 9). `priority.csv` is not one of
  the files under the promise of CONVENTIONS.md section 5, so the column is filled from this date; it is
  announced here so readers know of it.

## 2026-11-30: report ids in table/references.csv and in snapshot_id of table/ca_table.csv

- A source with neither a DOI nor an arXiv id, a technical report, is named `report:<number>` in the
  doi column of `table/references.csv` and in `snapshot_id` of the CITED rows taken from it, so the row
  is dated by the report's line in `table/priority.csv`. The first is `report:ISCAS-LCS-07-04`
  (J. Yan 2007). Readers that build a doi.org link from these columns should skip `report:` values.

## 2026-11-30: table/lower_bounds.csv covers every k; lb in table/ca_frame.csv is the bound at the line's k only

- `table/lower_bounds.csv` keeps its columns. Its ranges now run without gaps over every k, from
  t + 1 to the largest k of the table or the frame (derived lines included) for each t and v, one
  range per run of equal bound, rule and reference. Before,
  the ranges were built only from the k that have a row in `table/ca_table.csv`, so a k with no row
  (t = 3, v = 5, k = 9, for one) had no line. Use this file for the lower bound at any k up to that largest k.
- `lb`, `lb_rule` and `lb_reference` in `table/ca_frame.csv` keep their values: the bound at the
  line's own k, the largest k of its step. A step covers smaller k too, and the bound there can be
  lower (t = 3, v = 5: the line at k = 8 says 145, while k = 7 has 135), so these columns are not a
  bound for the whole step.

## 2026-11-28: new column earliest_known_source in table/ca_frame.csv, and table/source_changes.csv

- `table/ca_frame.csv` gains `earliest_known_source` at the end: the earliest known source of the step
  (CONVENTIONS section 9), as row ids separated by `;` when two sources cannot be put in order (a
  source known only by its year or month beside a dated source of that year or month). Its first id
  is always the id in `first_reached`, which keeps its name and meaning; added at once because it
  repeats that column except where sources tie. Empty on a derived line.
- `table/source_changes.csv` (date, t, v, k, N, old, new, cause) is appended by
  `tools/build_frame.py` whenever a rebuild changes the earliest known source of a step at the same
  N, so no change of credit is silent. Seeded with the changes of 2026-11-28.

## 2026-11-28: new columns lb, lb_rule and lb_reference in table/ca_frame.csv

- `table/ca_frame.csv` gains three columns, added at the end: `lb` (an integer, the proven lower
  bound on N at the step's t, k and v), `lb_rule` (the rule that proves it, a value of the closed
  list R0, R2, R3, R5 to R17 of `tools/lower_bounds.py`) and `lb_reference` (the ids of
  `table/references.csv` behind the bound, separated by `;`). The values are those of
  `table/lower_bounds.csv`. N = lb means the step is optimal.
- Added at once, without the 30 days' notice, at the request of the maintainer of the CAs package,
  the file's main reader, for its lower bound function. The existing columns keep their names,
  order and meaning.

## 2026-11-24: new column ai_tools, first used no earlier than 2026-12-25

- `table/ca_table.csv` gains one column, `ai_tools`, added at the end of the file. The existing
  columns keep their names, order and meaning.
- Values: `yes`, or empty. `yes` means the person responsible for the submission says that AI
  tools were used to find or build the array. Empty means that nothing has been stated.
- Where it comes from: the line `AI tools used: yes` or `AI tools used: no` in the submission's
  `HOW.md` (`submissions/README.md`, "How it was built"). For a row entered before the column
  exists, it is filled only when the person responsible for that submission says so.
- The column says only whether AI tools were used. Which tools, and any run records, are not
  recorded in the table.
