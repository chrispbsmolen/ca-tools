'use strict';
// parallel runner: node run.js jobs.json seconds workers totalSeconds tag
const fs = require('fs'), zlib = require('zlib'), path = require('path');
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');
const { reduce } = require('./opt.js');
const ROOT = path.join(__dirname, '..');
const cache = new Map();
function load(f, v) {
  let s = fs.readFileSync(path.join(ROOT, f)); if (f.endsWith('.gz')) s = zlib.gunzipSync(s);
  const rows = s.toString().split(/\r?\n/).filter(x => x.trim()).map(l => l.trim().split(/[\s,]+/).map(x => /^(-|\*|x|na|-1)$/i.test(x) ? -1 : +x));
  let mn = 1e9, mx = -1; for (const r of rows) for (const a of r) if (a >= 0) { if (a < mn) mn = a; if (a > mx) mx = a; }
  if (mn === 1 && mx === v) for (const r of rows) for (let i = 0; i < r.length; i++) if (r[i] > 0) r[i]--;
  return rows;
}
function shuffle(n) { const a = [...Array(n).keys()]; for (let i = n - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; }
function build(job) {
  const { op, k, t, v } = job; const out = [];
  if (job.from || op === 'cols') {
    const A = load(job.from || job.src, v); const n = A[0].length;
    for (let z = 0; z < 3; z++) { const c = z ? shuffle(n).slice(0, k) : [...Array(k).keys()]; out.push(A.map(r => c.map(i => r[i]))); }
  } else if (op === 'fuse') {
    const A = load(job.src, v + 1); const n = A[0].length;
    for (let z = 0; z < 3; z++) {
      const c = z ? shuffle(n).slice(0, k) : [...Array(k).keys()];
      const pick = A[Math.random() * A.length | 0];
      const gone = c.map(i => pick[i] >= 0 ? pick[i] : v);
      out.push(A.map(r => c.map((i, j) => { const a = r[i]; if (a < 0 || a === gone[j]) return -1; return a > gone[j] ? a - 1 : a; })).filter(r => r.some(a => a >= 0)));
    }
  } else if (op === 'derive') {
    const A = load(job.src, v); const n = A[0].length;
    const opts = [];
    for (let c = 0; c < n; c++) { const h = new Array(v).fill(0); for (const r of A) if (r[c] >= 0) h[r[c]]++; for (let s = 0; s < v; s++) opts.push([h[s], c, s]); }
    opts.sort((a, b) => a[0] - b[0]);
    for (const [, c, s] of opts.slice(0, 3)) {
      const cols = shuffle(n).filter(i => i !== c).slice(0, k);
      out.push(A.filter(r => r[c] === s).map(r => cols.map(i => r[i])));
    }
  }
  return out;
}
if (!isMainThread) {
  parentPort.on('message', job => {
    const t0 = Date.now(); const res = { t: job.t, v: job.v, k: job.k, table: job.table, all: job.all, op: job.op, src: job.src };
    try {
      const vars = build(job);
      let pickRows = null, pickN = 1e9;
      const { colsets } = require('./opt.js');
      // cheap pre-choice among variants by one short reduction
      for (const rows of vars) {
        try { const r = reduce(rows, job.k, job.t, job.v, { goal: job.goal, seconds: 0.3, stall: 30, tabu: false, seed: 1 + (Math.random() * 1e9 | 0) }); if (r.N < pickN) { pickN = r.N; pickRows = r.best; } }
        catch (e) { res.err = e.message; }
        if (job.cost > 3e5) break;
      }
      if (pickRows) {
        const r = reduce(pickRows, job.k, job.t, job.v, { goal: job.goal, seconds: job.seconds, seed: 1 + (Math.random() * 1e9 | 0), reach: Math.max(3, 0.04 * job.goal), stall: 1500 });
        res.N = r.N; res.first = pickN; res.left = r.trace.leftAtBest; delete res.err;
        if (r.N < job.table) {
          const f = `candidates/raw/CA_${r.N}_${job.t}_${job.k}_${job.v}.txt`;
          fs.writeFileSync(path.join(ROOT, f), r.best.map(x => Array.from(x, a => a < 0 ? 'NA' : a).join(' ')).join('\n') + '\n'); res.file = f;
        }
      }
    } catch (e) { res.err = e.message; }
    res.sec = (Date.now() - t0) / 1000; parentPort.postMessage(res);
  });
} else {
  const [jf, sec, W, total, tag] = process.argv.slice(2);
  const jobs = JSON.parse(fs.readFileSync(path.join(ROOT, jf)));
  const end = Date.now() + +total * 1000; let next = 0, done = 0, alive = +W;
  const won = new Map();
  for (let w = 0; w < +W; w++) {
    const wk = new Worker(__filename, { workerData: 0, resourceLimits: { maxOldGenerationSizeMb: 1500 } });
    const give = () => {
      while (next < jobs.length) {
        const j = jobs[next++]; const key = `${j.t}_${j.v}_${j.k}`;
        if (won.has(key)) continue;
        if (Date.now() > end) break;
        return wk.postMessage({ ...j, seconds: +sec });
      }
      wk.terminate(); if (--alive === 0) console.log(`finished: jobs ${done}/${jobs.length}, winning cells ${won.size}`);
    };
    wk.on('message', r => {
      done++; r.tag = tag; fs.appendFileSync(path.join(ROOT, 'attempts.jsonl'), JSON.stringify(r) + '\n');
      if (r.N < r.table) { won.set(`${r.t}_${r.v}_${r.k}`, r.N); console.log(`WIN t=${r.t} v=${r.v} k=${r.k} ${r.table}->${r.N} (all ${r.all}) ${r.op}`); }
      give();
    });
    give();
  }
}
