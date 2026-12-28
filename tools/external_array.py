#!/usr/bin/env python3
"""external_array - check and enter arrays too large for the repository.

An array above the 50 MiB per-file limit stays in a public deposit (a Zenodo
record or a release of this repository). The submission names it in
submissions/<slug>/external.csv:

    t,v,k,N,location,sha256,source_detail,construction,builds_on,credit,notes

location is an https URL of the file, or of a zip archive followed by
"::" and the member name (https://zenodo.org/records/1/files/a.zip::x/CA.txt).
sha256 is the SHA-256 of the canonical form (the form check_submission.py
hashes: 0-based, single spaces, NA for don't-care, LF after every row).

For every claim this script downloads the file, rebuilds the canonical form
as a stream (memory stays small whatever the size), compares the hash, runs
ca_verify at strength t (in full under the budget, otherwise on the same
deterministic column windows as check_submission.py; when ca_verify is
stopped for memory, the exact count of check_submission.py takes over), runs the second exact check
(tools/ca_crosscheck.c) on every array the full check passes, and compares N with the
table. An array enters as VERIFIED only when both checkers pass it (since 2026-12-24). With --apply, and only when no claim fails, it appends the rows to
table/ca_table.csv (tier VERIFIED or SCREENED, source S7, notes naming the
location) and to table/EXTERNAL.csv. The array itself is not copied.

A claim whose check does not come to an end here (the deposit does not deliver the file though asked several
times, the array is too large to screen in the time per array, a shard of its exact check did not finish) is
left out, and the claims that passed enter without it (since 2026-12-26). So is a tie with an array that was
submitted earlier (since 2026-12-28). A claim that fails still keeps the
whole submission out. When the submission is checked again, the claims already entered from it are passed over.

A claim whose full check by both checkers does not fit the table workflow's budget per array (deferred(): the
predicted time above FULL_FRACTION of BUDGET_MINUTES on THREADS threads of table-page.yml) is not
screened or failed here: certificate-check.yml checks it exactly in shards (tools/check_upgrades.py,
a plan of kind "deposit") and saves the result. --exact-result DIR gives that result; each shard
verdict is decided again here with the tools of this commit, the array is downloaded and hashed
again, and the claim enters VERIFIED. Without a result such a claim is waiting: nothing is applied
and the exit status is 4, so the table workflow neither enters nor rejects the submission.

It is run by the maintainer (it downloads large files), not by the pull
request check. Standard library only.

Usage:
  external_array.py SUBMISSION_DIR [--apply] [--threads N] [--budget-minutes M]
                    [--keep DIR] [--exact-result DIR] [--local-root DIR]
  external_array.py --fetch LOCATION SHA256 OUT   (download, canonicalize, verify the hash)
--local-root (tests only) reads locations of the form local:<path> under DIR.

Exit status: 0 passed (and applied with --apply), 1 a claim failed, 4 no claim failed and
at least one waits for its sharded exact check, 6 no claim failed or waits and at least one is left out (the
others are applied with --apply), 5 the second check of a claim could not run or did
not finish (nothing is applied, and it says nothing against the array).
"""
import argparse
import atexit
import csv
import datetime
import hashlib
import http.client
import json
import os
import re
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_submission as cs  # noqa: E402
import builds_on as bo  # noqa: E402

EXTERNAL_HEADER = ["sha256", "t", "v", "k", "N", "bytes", "location", "status",
                   "source_detail", "verify_stamp"]
EXT_CLAIMS_HEADER = ["t", "v", "k", "N", "location", "sha256", "source_detail",
                     "construction", "builds_on", "credit", "notes"]
# the header before builds_on (2026-11): read only for the slugs in
# submissions/BUILDS_ON_EXEMPT.txt, which get the ids their construction matches
PREV_EXT_CLAIMS_HEADER = ["t", "v", "k", "N", "location", "sha256", "source_detail",
                          "construction", "credit", "notes"]
ALLOWED_HOSTS = ("zenodo.org", "github.com", "objects.githubusercontent.com")
LOCATION_RE = re.compile(r"^https://([A-Za-z0-9.-]+)/[^\s]+$")


class ExtError(Exception):
    pass


class LeftOut(ExtError):
    """the check of this claim did not come to an end here, which says nothing against the array: the claim is left
    out, and the claims that passed are entered without it"""


class LaterTie(LeftOut):
    """a tie with an array that was submitted earlier"""


class DownloadFault(LeftOut):
    """the deposit did not deliver the file, though asked several times"""


class Waiting(Exception):
    pass


class SecondFault(Exception):
    """the second check could not run or did not finish: a fault of the check, not of the array"""


TABLE_THREADS = 2
TABLE_BUDGET_MINUTES = 15.0
# Memory ca_verify may use here. The same 14 GB as RUNNER_GB of certificate-check.yml: a GitHub-hosted runner has
# 16 GB, and a process that takes more is killed by the memory killer together with the whole job of
# table-page.yml, so every other submission of that run is lost with it.
MEMORY_GB = 14.0


def verify_threads(N, t, v, k, threads, memory_bytes, wildcards):
    """The number of threads, at most `threads`, on which ca_verify fits in memory_bytes for an N x k array.
    Raises ExtError when it does not fit on one thread."""
    use = max(1, threads)
    while use > 1 and cs.verify_memory_bytes(N, t, v, k, use, wildcards) > memory_bytes:
        use -= 1
    need = cs.verify_memory_bytes(N, t, v, k, use, wildcards)
    if need > memory_bytes:
        raise ExtError("its check with ca_verify needs %.1f GB on one thread (%d rows x %d columns), above the "
                       "%.0f GB a GitHub runner can give it, so it cannot be checked here"
                       % (need / 1024 ** 3, N, k, memory_bytes / 1024 ** 3))
    return use


def deferred(N, t, v, k, threads=TABLE_THREADS, budget=TABLE_BUDGET_MINUTES * 60, second_budget=None):
    """True when the full check of this claim does not fit the table workflow's budget per array:
    its exact check runs in shards in certificate-check.yml instead (tools/check_upgrades.py), and the
    claim is entered only with that result. The estimate with don't-care entries is used when it is
    the larger, since the array is not downloaded when this is decided. Also True when ca_verify would
    need more than MEMORY_GB on one thread: certificate-check.yml then plans ca_count. And True when the
    second check (ca_crosscheck) does not fit second_budget (the budget per array when None): an array
    enters only when both checkers pass it, and there both run in shards (since 2026-12-24)."""
    if N < 1 or v < 2 or cs.scope_problem(t, v, k) or not 1 <= t <= k:
        return False                 # no size to check: the claim fails with the reason, wherever it is read
    pred = max(cs.predict_verify_seconds(N, t, v, k, threads, w) for w in (False, True))
    if pred > cs.FULL_FRACTION * budget:
        return True
    if cs.predict_second_seconds(N, t, v, k, threads) > cs.FULL_FRACTION * (second_budget or budget):
        return True
    # an array whose ca_verify does not fit a runner's memory on one thread is checked there too (ca_count)
    return max(cs.verify_memory_bytes(N, t, v, k, 1, w) for w in (False, True)) > MEMORY_GB * 1024 ** 3


def load_exact(rdir, slug):
    """The sharded exact checks of a deposit submission, decided again from the shard outputs kept with
    the result, with the tools of this commit: {sha256: (outcome, how, shards)}."""
    import check_upgrades as cu
    res = json.load(open(os.path.join(rdir, "result.json"), encoding="utf-8"))
    if res.get("slug") != slug or res.get("kind") != "deposit":
        raise SystemExit("%s is not the deposit result of %s" % (rdir, slug))
    plan = {p["index"]: p for p in res["plan"]["entries"]}
    out = {}
    for x in res.get("entries", []):
        p = plan[x["index"]]
        outcome, how = cu.decide(p, [t for _, t in cu.read_tasks(os.path.join(rdir, "tasks"), p["index"])])
        if outcome != x["outcome"]:
            raise SystemExit("the shard outputs of %s say %s, the result says %s" % (p["sha256"][:12], outcome, x["outcome"]))
        out[p["sha256"]] = (outcome, cu.deposit_text(how), p["shards"])
    return out


def check_location(loc, local_root=None):
    base, _, member = loc.partition("::")
    if local_root and base.startswith("local:"):
        return base, member
    m = LOCATION_RE.match(base)
    if not m:
        raise ExtError("location %r is not an https URL" % loc)
    host = m.group(1).lower()
    if not any(host == h or host.endswith("." + h) for h in ALLOWED_HOSTS):
        raise ExtError("location host %s is not one of %s" % (host, ", ".join(ALLOWED_HOSTS)))
    return base, member


_ZIP_CACHE = {}          # zip URL -> local copy, so a deposit of many members is downloaded once
_ZIP_SPARSE = {}         # zip URL -> the members a sparse local copy holds (absent: the copy is whole)
_ZIP_DIR = []


def _zip_dir():
    if not _ZIP_DIR:
        _ZIP_DIR.append(tempfile.mkdtemp(prefix="caext-zip-"))
        atexit.register(shutil.rmtree, _ZIP_DIR[0], True)
    return _ZIP_DIR[0]


UA = {"User-Agent": "ca-tools external_array"}
GONE = (404, 410)           # the file is not there; any other failure of a request may pass


def _get(url, start=None, end=None, timeout=120):
    h = dict(UA)
    if start is not None:
        h["Range"] = "bytes=%d-%s" % (start, "" if end is None else end)
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout)


WAITS = (5, 15, 30, 60, 120, 240, 300)      # seconds between the tries of one request
MAX_WAITED = 30 * 60                        # seconds one run waits between tries, all requests together
_waited = [0]


def _failed(e):
    """one line on why a request failed"""
    return "HTTP %d" % e.code if isinstance(e, urllib.error.HTTPError) else "%s: %s" % (type(e).__name__, e)


def _pause(n, err=None):
    """wait before try n + 2, as long as the server asks for (Retry-After, at most ten minutes) if that is longer.
    False, without waiting, when no try is left or the run has waited enough."""
    if n >= len(WAITS) or _waited[0] >= MAX_WAITED:
        return False
    wait, asked = WAITS[n], (getattr(err, "headers", None) or {}).get("Retry-After") or ""
    if asked.isdigit():
        wait = max(wait, min(int(asked), 600))
    _waited[0] += wait
    time.sleep(wait)
    return True


def fetch_whole(url, path):
    """the whole file, resumed with a Range request after a dropped connection and checked against the
    length the server states. A server that states none answers a request past the end with it (HTTP 416),
    and an answer in chunks says itself where it ends."""
    have, total, why, n = 0, None, "", 0
    if os.path.exists(path):
        os.remove(path)
    while True:
        err = None
        try:
            with _get(url, have if have else None) as r, open(path, "ab") as f:
                if have and r.status != 206:
                    f.truncate(0); total = None
                if total is None:
                    cr = r.headers.get("Content-Range") or ""
                    size = cr.split("/")[1] if "/" in cr else r.headers.get("Content-Length") or ""
                    total = int(size) if size.isdigit() else None
                shutil.copyfileobj(r, f, 1 << 20)
                f.flush()
                if total is None and getattr(r, "chunked", False):
                    total = os.path.getsize(path)
            why = "the connection ended early"
        except urllib.error.HTTPError as e:
            err, why = e, _failed(e)
            if e.code in GONE:
                raise ExtError("the deposit does not have the file: HTTP %d for %s" % (e.code, url))
            m = re.match(r"bytes \*/(\d+)$", e.headers.get("Content-Range") or "") if e.code == 416 else None
            if m:
                total = int(m.group(1))
        except (OSError, ValueError, http.client.HTTPException) as e:
            err, why = e, _failed(e)
        have = os.path.getsize(path) if os.path.exists(path) else 0
        if total is not None and have == total:
            return
        if total is not None and have > total:
            os.remove(path); have, total = 0, None
        if not _pause(n, err):
            raise DownloadFault("download incomplete: %d of %s bytes after %d tries (%s)"
                                % (have, "an unknown number of" if total is None else total, n + 1, why))
        n += 1


def _ask_range(url, start, end):
    """(answer, bytes) of a Range request, tried again after a failure that may pass; None when the server does
    not answer ranges"""
    n = 0
    while True:
        err = None
        try:
            with _get(url, start, end) as r:
                if r.status != 206:
                    return None
                data = r.read()
                if len(data) == end - start + 1:
                    return r, data
            why = "the connection ended early"
        except urllib.error.HTTPError as e:
            err, why = e, _failed(e)
            if e.code in GONE:
                raise ExtError("the deposit does not have the file: HTTP %d for %s" % (e.code, url))
            if e.code in (416, 501):
                return None
        except (OSError, ValueError, http.client.HTTPException) as e:
            err, why = e, _failed(e)
        if not _pause(n, err):
            raise DownloadFault("download incomplete: bytes %d to %d did not arrive in %d tries (%s)"
                                % (start, end, n + 1, why))
        n += 1


def _range(url, start, end):
    got = _ask_range(url, start, end)
    return got and got[1]


def fetch_member_sparse(url, member, path):
    """only what reading one member needs, written at its true offsets into a sparse file of the archive's
    length: the end of the archive (central directory), the member's local header and its data. Returns
    False when the server does not answer ranges, and the whole file is fetched instead."""
    import struct
    got = _ask_range(url, 0, 0)
    size = (got[0].headers.get("Content-Range") or "").split("/")[-1] if got else ""
    if not size.isdigit():
        return False
    total = int(size)
    tail_len = min(total, 1 << 20)
    tail = _range(url, total - tail_len, total - 1)
    if tail is None:
        return False
    with open(path, "wb") as f:
        f.truncate(total)
        f.seek(total - tail_len); f.write(tail)
    i = tail.rfind(b"PK\x05\x06")
    if i < 0:
        return False
    cd_size, cd_off = struct.unpack("<II", tail[i + 12:i + 20])
    if cd_off == 0xFFFFFFFF or cd_size == 0xFFFFFFFF:
        j = tail.rfind(b"PK\x06\x06")
        if j < 0:
            return False
        cd_size, cd_off = struct.unpack("<QQ", tail[j + 40:j + 56])
    if cd_off < total - tail_len:
        cd = _range(url, cd_off, cd_off + cd_size - 1)
        if cd is None:
            return False
        with open(path, "r+b") as f:
            f.seek(cd_off); f.write(cd)
    return add_member_sparse(url, member, path)


def add_member_sparse(url, member, path):
    """the local header and data of one more member, written at their true offsets into a sparse copy
    that already holds the end of the archive (fetch_member_sparse). False when that fails."""
    import struct
    try:
        with zipfile.ZipFile(path) as z:
            info = z.getinfo(member)
    except (KeyError, zipfile.BadZipFile):
        return False
    hdr = _range(url, info.header_offset, info.header_offset + 29)
    if hdr is None or hdr[:4] != b"PK\x03\x04":
        return False
    n, m = struct.unpack("<HH", hdr[26:30])
    end = info.header_offset + 30 + n + m + info.compress_size - 1
    body = _range(url, info.header_offset, end)
    if body is None:
        return False
    with open(path, "r+b") as f:
        f.seek(info.header_offset); f.write(body)
    return True


def download(loc, workdir, local_root=None):
    """Returns the path of the raw array file (extracted from the zip if needed). A zip archive is
    downloaded once per run, however many of its members the claims name."""
    base, member = check_location(loc, local_root)
    raw = os.path.join(workdir, "download")
    if member and base in _ZIP_CACHE and os.path.isfile(_ZIP_CACHE[base]):
        raw = _ZIP_CACHE[base]
        held = _ZIP_SPARSE.get(base)
        if held is not None and member not in held:
            if add_member_sparse(base, member, raw):
                held.add(member)
            else:
                os.remove(raw)
                fetch_whole(base, raw)
                _ZIP_SPARSE.pop(base, None)
    else:
        sparse = False
        if local_root and base.startswith("local:"):
            shutil.copyfile(os.path.join(local_root, base[len("local:"):]), raw)
        else:
            sparse = bool(member and fetch_member_sparse(base, member, raw))
            if not sparse:
                fetch_whole(base, raw)
        if not member:
            return raw
        if not zipfile.is_zipfile(raw):
            raise ExtError("location names member %r but the file is not a zip archive" % member)
        cached = os.path.join(_zip_dir(), "z%d.zip" % len(_ZIP_CACHE))
        shutil.move(raw, cached)
        _ZIP_CACHE[base] = raw = cached
        if sparse:
            _ZIP_SPARSE[base] = {member}
        else:
            _ZIP_SPARSE.pop(base, None)
    out = os.path.join(workdir, "member")
    with zipfile.ZipFile(raw) as z:
        try:
            info = z.getinfo(member)
        except KeyError:
            raise ExtError("zip archive has no member %r" % member)
        with z.open(info) as src, open(out, "wb") as dst:
            shutil.copyfileobj(src, dst, 1 << 20)
    return out


def _tokens(line):
    return [s for s in cs.TOKEN_SPLIT.split(line) if s]


def canonicalize_stream(src, v, out):
    """Two passes over src, the rules of check_submission.parse_array, writing
    the canonical form to out. Returns (N, k, sha256, shifted)."""
    width, nrow, lo, hi = None, 0, None, None
    with open(src, "r", encoding="utf-8", errors="strict") as f:
        for lineno, line in enumerate(f, 1):
            toks = _tokens(line)
            if not toks:
                continue
            for tok in toks:
                if tok in cs.WILDCARD_TOKENS or tok.upper() == "NA":
                    continue
                if not re.fullmatch(r"-?[0-9]+", tok):
                    raise ExtError("line %d: entry %r is not a symbol or a don't-care mark"
                                   % (lineno, tok[:20]))
                val = int(tok)
                if val < 0:
                    raise ExtError("line %d: negative symbol %d" % (lineno, val))
                lo = val if lo is None or val < lo else lo
                hi = val if hi is None or val > hi else hi
            if width is None:
                width = len(toks)
            elif len(toks) != width:
                raise ExtError("line %d: ragged row, %d entries where the first row has %d"
                               % (lineno, len(toks), width))
            nrow += 1
    if nrow == 0:
        raise ExtError("array file holds no rows")
    if lo is None:
        raise ExtError("every entry of the array is a don't-care")
    if lo == 0 and hi <= v - 1:
        shift = 0
    elif lo >= 1 and hi == v:
        shift = 1
    elif hi > v or (lo == 0 and hi == v):
        raise ExtError("symbols out of range for v=%d (saw %d..%d)" % (v, lo, hi))
    else:
        raise ExtError("symbol range %d..%d is ambiguous for v=%d; write the array 0-based"
                       % (lo, hi, v))
    h = hashlib.sha256()
    with open(src, "r", encoding="utf-8") as f, open(out, "w", encoding="utf-8", newline="\n") as g:
        for line in f:
            toks = _tokens(line)
            if not toks:
                continue
            cells = []
            for tok in toks:
                if tok in cs.WILDCARD_TOKENS or tok.upper() == "NA":
                    cells.append("NA")
                else:
                    cells.append(str(int(tok) - shift))
            s = " ".join(cells) + "\n"
            g.write(s)
            h.update(s.encode("utf-8"))
    return nrow, width, h.hexdigest(), bool(shift)


def canon_has_wildcards(canon):
    with open(canon, "r", encoding="utf-8") as f:
        return any("NA" in line for line in f)


def screen_stream(canon, k, t, v, sha, ca_verify, threads, windows, width, stop_at, tmp):
    wins = cs.screen_windows(k, sha, windows, width)
    sub = os.path.join(tmp, "window.txt")
    for wi, cols in enumerate(wins, 1):
        left = stop_at - time.monotonic()
        if left <= 0:
            raise LeftOut("too large to screen here: %d of %d windows done in the time per array" % (wi - 1, len(wins)))
        with open(canon, "r", encoding="utf-8") as f, open(sub, "w", encoding="utf-8", newline="\n") as g:
            for line in f:
                cells = line.split()
                g.write(" ".join(cells[c] for c in cols) + "\n")
        r = cs.run_ca_verify(ca_verify, sub, t, v, threads, left)
        if r["outcome"] == "gaps":
            raise ExtError("NOT A COVERING ARRAY at strength %d: screen window %d of %d has gaps: %s"
                           % (t, wi, len(wins), r["summary"]))
        if r["outcome"] == "timeout":
            raise LeftOut("too large to screen here: %d of %d windows done in the time per array" % (wi - 1, len(wins)))
        if r["outcome"] != "verified":
            raise ExtError("screen window %d of %d: %s" % (wi, len(wins), r["stderr"] or r["summary"]))
    return dict(windows=len(wins), width=width, seed=sha[:16])


def check_claim(raw, ctx, tmp):
    for fld in ("location", "sha256", "source_detail", "credit", "construction"):
        if not (raw.get(fld) or "").strip():
            raise ExtError("external.csv field %s is empty" % fld)
    t = int(raw["t"]); v = int(raw["v"]); k = int(raw["k"]); N = int(raw["N"])
    if t < 1 or t > k or v < 2 or v > cs.CA_VERIFY_MAX_V:
        raise ExtError("t, v, k out of range")
    if v ** t > (1 << 40) or v ** (t - 1) > cs.CA_VERIFY_MAX_VT1:
        raise ExtError("v^t is too large for ca_verify (it needs v^t <= 2^40 and v^(t-1) <= 2^26)")
    want = raw["sha256"].strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", want):
        raise ExtError("sha256 %r is not 64 hex digits" % want)
    if want in ctx["known_sha"]:
        raise ExtError("duplicate: this array is already recorded in the table")
    if want in ctx["seen_sha"]:
        raise ExtError("duplicate: the same sha256 is claimed twice in this submission")
    ctx["seen_sha"].add(want)
    exact = None
    if deferred(N, t, v, k, ctx["threads"], ctx["budget"]):
        exact = ctx["exact"].get(want)
        if exact is None:
            raise Waiting("its full check does not fit the budget per array here, so it is checked exactly in "
                          "shards by certificate-check.yml, and no result of that check is saved yet")
        if exact[0] == "failed":
            raise ExtError(exact[1])
        if exact[0] == "incomplete":
            raise LeftOut("the sharded exact check did not complete (%s); start certificate-check.yml for this "
                           "submission again" % exact[1])
        if exact[0] == "verified":
            print("note: sharded exact check on main: " + exact[1], file=sys.stderr)
    path = download(raw["location"].strip(), tmp, ctx["local_root"])
    nbytes = os.path.getsize(path)
    canon = os.path.join(tmp, "canon.txt")
    nrow, ncol, sha, shifted = canonicalize_stream(path, v, canon)
    os.remove(path)
    if nrow != N or ncol != k:
        raise ExtError("dimension mismatch: the file has %d rows x %d columns, the claim says N=%d, k=%d"
                       % (nrow, ncol, N, k))
    if sha != want:
        raise ExtError("sha256 of the canonical form is %s, the claim says %s" % (sha, want))
    prev, prev_row = cs.best_known(ctx["table_rows"], t, v, k, ctx["table_dir"])
    if cs.REQUIRE_IMPROVEMENT and prev is not None and N > prev:
        raise ExtError(cs.NOT_IMPROVEMENT % (N, prev, cs.previous_text(dict(previous_best=prev, previous_row=prev_row))))
    why = cs.tie_problem(ctx["table_rows"], t, v, k, N, ctx["table_dir"]) if prev is not None and N == prev else None
    if why:
        raise (LaterTie if cs.MERGED else ExtError)(why)
    comparison = ("exceeds_table" if prev is None or N < prev else
                  "equals_best" if N == prev else "above_table")
    budget = ctx["budget"]
    status, screen, secs, counted, second = None, None, {}, False, None
    wild = canon_has_wildcards(canon)
    if exact and exact[0] == "verified":
        if ctx["keep"]:
            shutil.copyfile(canon, os.path.join(ctx["keep"], "CA_%d_%d_%d_%d_%s.txt" % (N, t, k, v, sha[:8])))
        os.remove(canon)
        return dict(t=t, v=v, k=k, N=N, sha256=sha, bytes=nbytes, status="verified", screen=None,
                    comparison=comparison, previous_best=prev, shifted=shifted, seconds=secs,
                    counted=False, sharded=exact)
    mode, why = cs.full_or_screen(N, t, v, k, ctx["threads"], budget, ctx["window"],
                                  ctx["threshold"], wild)
    if exact and k > ctx["window"]:            # neither verified nor failed: over the budget of the shards
        mode, why = "screen", ("the exact check by both checkers does not fit the budget of the shards of "
                               "certificate-check.yml")
    if why:
        print("note: " + why, file=sys.stderr)
    if mode == "full":
        use = verify_threads(N, t, v, k, ctx["threads"], ctx["memory"], wild)
        if use < ctx["threads"]:
            print("note: ca_verify on %d thread(s), to stay within %.0f GB" % (use, ctx["memory"] / 1024 ** 3),
                  file=sys.stderr)
        r = cs.run_ca_verify(ctx["ca_verify"], canon, t, v, use, budget, memory_limit=ctx["memory"])
        secs["verify"] = r["seconds"]
        counted = r["stderr"].startswith("ca_verify stopped")
        if counted:
            print("note: " + r["stderr"] + "; " + r["summary"], file=sys.stderr)
        if r["outcome"] == "verified":
            status = "verified"
            second = second_check(ctx, canon, t, v, budget)
        elif r["outcome"] == "gaps":
            raise ExtError("NOT A COVERING ARRAY at strength %d: %s" % (t, r["summary"]))
        elif r["outcome"] == "error":
            raise ExtError("ca_verify error: %s" % (r["stderr"] or r["summary"]))
        elif k <= ctx["window"]:
            raise LeftOut("full verification did not finish within the budget and the array is too narrow to screen")
        else:
            mode = "screen"
    if mode == "screen":
        use = verify_threads(N, t, v, min(k, ctx["window"]), ctx["threads"], ctx["memory"], wild)
        s0 = time.monotonic()
        screen = screen_stream(canon, k, t, v, sha, ctx["ca_verify"], use,
                               ctx["windows"], ctx["window"], s0 + budget, tmp)
        secs["screen"] = time.monotonic() - s0
        status = "screened"
    if ctx["keep"]:
        shutil.copyfile(canon, os.path.join(ctx["keep"], "CA_%d_%d_%d_%d_%s.txt" % (N, t, k, v, sha[:8])))
    os.remove(canon)
    return dict(t=t, v=v, k=k, N=N, sha256=sha, bytes=nbytes, status=status, screen=screen,
                comparison=comparison, previous_best=prev, shifted=shifted, seconds=secs,
                counted=counted, second=second)


def second_check(ctx, canon, t, v, budget):
    """ca_crosscheck on an array ca_verify passed (check_submission.second_check, the rule of a submission's own
    files): the array enters only when both pass it. Returns the text for the row's notes."""
    cl = dict(notes_out=[], seconds={})
    end = time.monotonic() + budget
    try:
        cs.second_check(dict(crosscheck=ctx["crosscheck"], threads=ctx["threads"], apply=True), cl, canon, t, v,
                        budget, lambda: end)
    except cs.ClaimError as err:
        if cl.get("crosscheck") == "gaps":
            raise ExtError(str(err))
        raise SecondFault(str(err))
    for n in cl["notes_out"]:
        print("note: " + n, file=sys.stderr)
    return "checked exactly by ca_verify and ca_crosscheck"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("submission", nargs="?")
    ap.add_argument("--fetch", nargs=3, metavar=("LOCATION", "SHA256", "OUT"))
    ap.add_argument("--table-dir", default=os.path.join(cs.REPO, "table"))
    ap.add_argument("--ca-verify", default=os.path.join(cs.REPO, "ca_verify"))
    ap.add_argument("--crosscheck", default=None,
                    help="the second checker (cc -O3 -pthread -o ca_crosscheck tools/ca_crosscheck.c); "
                         "default: ca_crosscheck beside --ca-verify")
    ap.add_argument("--threads", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--budget-minutes", type=float, default=60.0)
    ap.add_argument("--screen-threshold", type=float, default=cs.SCREEN_THRESHOLD,
                    help="deprecated. Also screen when C(k,t)*v^t exceeds this (default 0, off)")
    ap.add_argument("--windows", type=int, default=20)
    ap.add_argument("--window", type=int, default=30)
    ap.add_argument("--memory-gb", type=float, default=MEMORY_GB,
                    help="memory ca_verify may use (default %(default)s, a GitHub-hosted runner)")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--keep", help="also keep the canonical arrays in this directory")
    ap.add_argument("--exact-result", metavar="DIR",
                    help="the result of certificate-check.yml for this submission (sharded exact checks)")
    ap.add_argument("--local-root", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)

    if a.fetch:
        loc, want, out = a.fetch
        with tempfile.TemporaryDirectory(prefix="caext-") as tmp:
            raw = download(loc, tmp, a.local_root)
            v = 127
            # v is not known here: canonical form does not depend on v except for the
            # 1-based shift, so read v from the table row
            rows = [r for r in csv.DictReader(open(os.path.join(a.table_dir, "EXTERNAL.csv"), newline=""))
                    if r["sha256"] == want.lower()]
            if not rows:
                raise SystemExit("no EXTERNAL.csv entry with sha256 %s" % want)
            v = int(rows[0]["v"])
            n, k, sha, _ = canonicalize_stream(raw, v, out)
        if sha != want.lower():
            os.remove(out)
            raise SystemExit("sha256 mismatch: got %s, expected %s" % (sha, want))
        print("OK %s (%d x %d) sha256 %s" % (out, n, k, sha))
        return 0

    if not a.submission:
        ap.error("give a submission directory, or --fetch")
    sub = a.submission.rstrip("/")
    slug = os.path.basename(sub)
    path = os.path.join(sub, "external.csv")
    if not os.path.isfile(path):
        raise SystemExit("%s not found" % path)
    if not (os.path.isfile(a.ca_verify) and os.access(a.ca_verify, os.X_OK)):
        raise SystemExit("ca_verify not built at %s (cc -O3 -pthread -o ca_verify ca_verify.c)" % a.ca_verify)
    crosscheck = os.path.abspath(a.crosscheck or os.path.join(os.path.dirname(os.path.abspath(a.ca_verify)),
                                                              "ca_crosscheck"))
    if not (os.path.isfile(crosscheck) and os.access(crosscheck, os.X_OK)):
        raise SystemExit("ca_crosscheck not built at %s (cc -O3 -pthread -o ca_crosscheck tools/ca_crosscheck.c)"
                         % crosscheck)
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        hdr = [h.strip() for h in hdr]
        if not (hdr == EXT_CLAIMS_HEADER or (hdr == PREV_EXT_CLAIMS_HEADER
                                             and slug in cs.exempt_slugs())):
            raise SystemExit("external.csv header must be %s" % ",".join(EXT_CLAIMS_HEADER))
        claims = [dict(zip(hdr, rec)) for rec in rd if any(x.strip() for x in rec)]
    refs = bo.load(a.table_dir)
    table_path = os.path.join(a.table_dir, "ca_table.csv")
    table_rows = list(csv.DictReader(open(table_path, newline="", encoding="utf-8")))
    for raw in claims:
        if "builds_on" in raw:
            norm, errs, warns, _ = bo.check(
                raw["builds_on"], raw["construction"], refs, rows=table_rows,
                text=" ".join(raw.get(f) or "" for f in ("construction", "source_detail", "notes")),
                me=(raw.get("N"), raw.get("t"), raw.get("k"), raw.get("v")))
            if errs:
                raise SystemExit("builds_on of %s: %s" % (raw.get("location", "")[:80], "; ".join(errs)))
            for w in warns:
                print("note: builds_on: " + w, file=sys.stderr)
            raw["builds_on_value"] = norm
        else:
            raw["builds_on_value"] = ";".join(bo.suggest(raw["construction"], refs))
    ext_path = os.path.join(a.table_dir, "EXTERNAL.csv")
    known = {r["array_sha256"] for r in table_rows if r.get("array_sha256")}
    mine = {r["array_sha256"] for r in table_rows if r.get("array_sha256")
            and "from submissions/%s/external.csv" % slug in (r.get("notes") or "").split("; ")}
    ctx = dict(table_rows=table_rows, known_sha=known, table_dir=a.table_dir, ca_verify=a.ca_verify, crosscheck=crosscheck,
               threads=a.threads,
               budget=a.budget_minutes * 60, threshold=a.screen_threshold, windows=a.windows,
               window=a.window, keep=a.keep, local_root=a.local_root, seen_sha=set(),
               memory=int(a.memory_gb * 1024 ** 3),
               exact=load_exact(a.exact_result, slug) if a.exact_result else {})
    if a.keep:
        os.makedirs(a.keep, exist_ok=True)
    stamp = "external_array %s %s %s" % (cs.git_short_sha(), datetime.date.today().isoformat(),
                                         cs.machine_tag())
    only = None
    if a.exact_result:
        with open(os.path.join(a.exact_result, "result.json"), encoding="utf-8") as f:
            doc = json.load(f)["plan"]
        only = {p["index"] for p in doc["entries"]} if doc.get("long") else None
    results, ok, waiting, faults, left = [], True, 0, 0, []
    for i, raw in enumerate(claims, 1):
        if only is not None and i - 1 not in only:          # tools/long_check.py: a result for one claim
            continue
        print("claim %d: %s" % (i, raw.get("location", "")[:100]), file=sys.stderr, flush=True)
        if (raw.get("sha256") or "").strip().lower() in mine:
            print("  IN THE TABLE already, entered from this submission", flush=True)
            continue
        with tempfile.TemporaryDirectory(prefix="caext-") as tmp:
            try:
                res = check_claim(raw, ctx, tmp)
                res["passed"] = True
            except Waiting as e:
                res = dict(passed=None, reason=str(e))
                waiting += 1
            except SecondFault as e:
                res = dict(passed=None, fault=True, reason=str(e))
                faults += 1
            except LeftOut as e:
                res = dict(passed=None, left=True, reason=str(e))
                left.append((i, raw))
            except (ExtError, ValueError, UnicodeDecodeError, OSError, zipfile.BadZipFile) as e:
                res = dict(passed=False, reason=str(e))
                ok = False
        res["raw"] = raw
        results.append(res)
        print("  %s" % ("PASS %s %s (previous best %s)" % (res["status"], res["comparison"], res["previous_best"])
                        if res["passed"] else ("NOT CHECKED " if res.get("fault") else "LEFT OUT " if res.get("left") else "WAITING ") + res["reason"] if res["passed"] is None
                        else "FAIL " + res["reason"]), flush=True)
    if not ok:
        print("Not every claim passed; nothing applied.")
        return 1
    if faults:
        print("The second check of %d claim%s did not come to a verdict; nothing applied. This says nothing against "
              "the array." % (faults, "" if faults == 1 else "s"))
        return 5
    if waiting:
        print("%d claim%s waiting for the sharded exact check; nothing applied yet." % (waiting, "" if waiting == 1 else "s"))
        return 4
    results = [r for r in results if r["passed"]]
    if left:
        print("%d claim%s left out, which says nothing against the arrays: %s." % (len(left), "" if len(left) == 1 else "s", ", ".join(
            "claim %d, CA(%s; %s, %s, %s)" % (i, r.get("N"), r.get("t"), r.get("k"), r.get("v")) for i, r in left)))
    if a.apply and results:
        today = datetime.date.today().isoformat()
        snap = slug                        # as check_submission.py without --pr
        trows, erows = [], []
        for r in results:
            raw = r["raw"]
            tier = "VERIFIED" if r["status"] == "verified" else "SCREENED"
            # not "submission <slug>": table-page.yml reads that as "claims.csv applied"
            notes = ["credit: " + raw["credit"].strip(),
                     "external array: %s" % raw["location"].strip(),
                     "from submissions/%s/external.csv" % slug]
            if r["status"] == "screened":
                s = r["screen"]
                notes.append("SCREENED, not exhaustively verified: %d random windows of %d columns "
                             "verified in full, seed %s" % (s["windows"], s["width"], s["seed"]))
            if r.get("sharded"):
                notes.append("verified exactly on main by certificate-check.yml: %s" % r["sharded"][1])
            if r.get("second"):
                notes.append(r["second"])
            if r.get("counted"):
                notes.append("verified by exact count of every column t-set (ca_verify stopped for "
                             "memory)")
            if r["comparison"] == "above_table":
                notes.append("above table best, not an improvement")
            if raw.get("notes", "").strip():
                notes.append(raw["notes"].strip())
            trows.append([r["t"], r["v"], r["k"], r["N"], tier, cs.SOURCE_ID,
                          raw["source_detail"].strip(), snap, r["sha256"], stamp, today,
                          "; ".join(notes), "", "", raw["construction"].strip(),
                          raw["builds_on_value"], ""])
            erows.append([r["sha256"], r["t"], r["v"], r["k"], r["N"], r["bytes"],
                          raw["location"].strip(), r["status"], raw["source_detail"].strip(), stamp])
        eol = "\r\n" if b"\r\n" in open(table_path, "rb").read(4096) else "\n"
        cs.append_text(table_path, cs.table_csv_text(trows), eol)
        if not os.path.isfile(ext_path):
            with open(ext_path, "w", newline="", encoding="utf-8") as f:
                csv.writer(f, lineterminator="\n").writerow(EXTERNAL_HEADER)
        with open(ext_path, "a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(erows)
        print("Applied %d rows to %s and %s." % (len(trows), table_path, ext_path))
    elif results:
        print("%s passed. Run again with --apply to enter them." % ("The other claims" if left else "Every claim"))
    else:
        print("Nothing to enter.")
    return 6 if left else 0


if __name__ == "__main__":
    sys.exit(main())
