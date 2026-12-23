'use strict';
// Covering array reducer: NCK-style don't-care post-optimisation + row removal with tabu repair.
// Exports reduce(rows,k,t,v,{goal,seconds,seed}) -> {best: rows|null, N}
function rng(seed) { let s = seed >>> 0 || 1; return n => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s % n; }; }

function colsets(k, t) {
  const out = []; const c = Array.from({ length: t }, (_, i) => i);
  for (;;) {
    out.push(...c);
    let i = t - 1; while (i >= 0 && c[i] === k - t + i) i--;
    if (i < 0) break;
    c[i]++; for (let j = i + 1; j < t; j++) c[j] = c[j - 1] + 1;
  }
  return Int32Array.from(out);
}

class State {
  constructor(k, t, v) {
    this.k = k; this.t = t; this.v = v; this.cs = colsets(k, t); this.M = this.cs.length / t;
    this.vt = v ** t; this.cnt = new Int32Array(this.M * this.vt);
    this.pow = Array.from({ length: t }, (_, j) => v ** (t - 1 - j));
    const by = Array.from({ length: k }, () => []);
    for (let m = 0; m < this.M; m++) for (let j = 0; j < t; j++) by[this.cs[m * t + j]].push(m);
    this.by = by.map(a => Int32Array.from(a));
    this.stamp = new Int32Array(this.M); this.clock = 0;
  }
  idx(row, m) {
    const t = this.t, cs = this.cs; let x = 0;
    for (let j = 0; j < t; j++) { const a = row[cs[m * t + j]]; if (a < 0) return -1; x = x * this.v + a; }
    return m * this.vt + x;
  }
}

// one marking pass: entries not needed by any first occurrence become -1; unneeded rows vanish
function mark(S, rows) {
  const { M, t, cs, k } = S; const seen = S.cnt; seen.fill(0); const out = [];
  let covered = 0;
  for (const r of rows) {
    const need = new Uint8Array(k); let any = 0;
    for (let m = 0; m < M; m++) {
      const i = S.idx(r, m);
      if (i >= 0 && !seen[i]) { seen[i] = 1; covered++; any = 1; for (let j = 0; j < t; j++) need[cs[m * t + j]] = 1; }
    }
    if (any) out.push(Int16Array.from(r, (a, c) => need[c] ? a : -1));
  }
  if (covered !== S.M * S.vt) throw new Error('input not covering: ' + covered + '/' + S.M * S.vt);
  return out;
}

function nck(S, rows, R, deadline, maxStall) {
  let cur = mark(S, rows), best = cur, stall = 0;
  while (Date.now() < deadline && stall < maxStall) {
    const order = cur.map(r => { let d = 0; for (const a of r) if (a < 0) d++; return [r, d, R(1000)]; });
    // random order, rows with many free entries last so they are likeliest to vanish
    const mode = R(3);
    for (const o of order) o[2] = mode === 0 ? R(1e6) : mode === 1 ? o[1] * 1000 + R(1000) : o[1] * 1000 + R(20000);
    order.sort((a, b) => a[2] - b[2]);
    const filled = order.map(o => Int16Array.from(o[0], a => a < 0 ? R(S.v) : a));
    cur = mark(S, filled);
    if (cur.length < best.length) { best = cur; stall = 0; } else stall++;
  }
  return best;
}

// remove one row then repair by tabu search; returns covering rows or null
function tabu(S, rows, R, deadline, maxIter) {
  const { M, t, v, k, cs, cnt, vt } = S;
  const A = rows.map(r => Int16Array.from(r, a => a < 0 ? R(v) : a)); const N = A.length;
  cnt.fill(0); for (const r of A) for (let m = 0; m < M; m++) cnt[S.idx(r, m)]++;
  const total = M * vt;
  const un = new Int32Array(total), pos = new Int32Array(total).fill(-1); let nu = 0;
  const add = i => { pos[i] = nu; un[nu++] = i; };
  const del = i => { const p = pos[i]; const last = un[--nu]; un[p] = last; pos[last] = p; pos[i] = -1; };
  for (let i = 0; i < total; i++) if (!cnt[i]) add(i);
  const T = new Int32Array(N * k);
  const want = new Int16Array(t), col = new Int32Array(t), tmp = new Int16Array(k);
  // score of changing row r to carry tuple in columns col[0..d)
  function score(r, d, apply) {
    const row = A[r]; let delta = 0; const clk = ++S.clock;
    for (let j = 0; j < k; j++) tmp[j] = row[j];
    for (let j = 0; j < d; j++) tmp[col[j]] = want[j];
    for (let j = 0; j < d; j++) {
      const ms = S.by[col[j]];
      for (let q = 0; q < ms.length; q++) {
        const m = ms[q]; if (S.stamp[m] === clk) continue; S.stamp[m] = clk;
        let o = 0, n = 0;
        for (let h = 0; h < t; h++) { const c = cs[m * t + h]; o = o * v + row[c]; n = n * v + tmp[c]; }
        if (o === n) continue;
        o += m * vt; n += m * vt;
        if (cnt[o] === 1) delta++;
        if (cnt[n] === 0) delta--;
        if (apply) { if (--cnt[o] === 0) add(o); if (cnt[n]++ === 0) del(n); }
      }
    }
    if (apply) for (let j = 0; j < d; j++) row[col[j]] = want[j];
    return delta;
  }
  let bestU = nu;
  const Q = new Int32Array(t), W = new Int16Array(t);
  for (let it = 1; it <= maxIter && nu > 0; it++) {
    if ((it & 255) === 0 && Date.now() > deadline) break;
    const target = un[R(nu)]; const m = Math.floor(target / vt); let x = target % vt;
    for (let j = t - 1; j >= 0; j--) { W[j] = x % v; x = Math.floor(x / v); Q[j] = cs[m * t + j]; }
    let bs = 1e9, br = -1, ties = 0; const start = R(N);
    // prefer rows already matching most of the tuple
    let mind = t + 1;
    const dist = new Uint8Array(N);
    for (let r = 0; r < N; r++) { let d = 0; for (let j = 0; j < t; j++) if (A[r][Q[j]] !== W[j]) d++; dist[r] = d; if (d < mind) mind = d; }
    for (let z = 0; z < N; z++) {
      const r = (start + z) % N; if (dist[r] > mind) continue;
      let d = 0, tabooed = false;
      for (let j = 0; j < t; j++) if (A[r][Q[j]] !== W[j]) { col[d] = Q[j]; want[d] = W[j]; d++; if (T[r * k + Q[j]] > it) tabooed = true; }
      const s = score(r, d, false);
      if (tabooed && !(nu + s < bestU)) continue;
      if (s < bs) { bs = s; br = r; ties = 1; } else if (s === bs && R(++ties) === 0) br = r;
    }
    if (br < 0 || (bs > 0 && R(100) < 1)) br = R(N);
    let d = 0; for (let j = 0; j < t; j++) if (A[br][Q[j]] !== W[j]) { col[d] = Q[j]; want[d] = W[j]; d++; }
    for (let j = 0; j < d; j++) T[br * k + col[j]] = it + 5 + R(10);
    score(br, d, true);
    if (nu < bestU) bestU = nu;
  }
  return { rows: nu === 0 ? A : null, left: bestU };
}

function uniqueCounts(S, rows) {
  const { M, cnt } = S; cnt.fill(0);
  for (const r of rows) for (let m = 0; m < M; m++) { const i = S.idx(r, m); if (i >= 0) cnt[i]++; }
  return rows.map(r => { let u = 0; for (let m = 0; m < M; m++) { const i = S.idx(r, m); if (i >= 0 && cnt[i] === 1) u++; } return u; });
}

function reduce(rows, k, t, v, o = {}) {
  const goal = o.goal || 0, R = rng(o.seed || 12345), start = Date.now();
  const deadline = start + (o.seconds || 20) * 1000;
  const S = new State(k, t, v);
  const nckEnd = start + (o.seconds || 20) * 1000 * (o.nckShare ?? 0.5);
  let best = nck(S, rows, R, nckEnd, o.stall || 3000);
  const trace = { afterMark: best.length, leftAtBest: null };
  // tabu phase: only worth it when NCK got within reach of the goal
  if (o.tabu !== false && best.length <= goal + (o.reach ?? 12)) {
    while (Date.now() < deadline) {
      const u = uniqueCounts(S, best);
      let w = 0; for (let i = 1; i < u.length; i++) if (u[i] < u[w] || (u[i] === u[w] && R(2))) w = i;
      const res = tabu(S, best.filter((_, i) => i !== w), R, deadline, o.iters || 200000);
      if (!res.rows) { trace.leftAtBest = res.left; if (Date.now() >= deadline) break; continue; }
      best = nck(S, res.rows, R, Math.min(deadline, Date.now() + 2000), 200);
    }
  }
  return { best, N: best.length, trace };
}
module.exports = { reduce, colsets };
