/** Grid pathfinding on a 1 m world-aligned grid. */
export const N = 500, HALF = N / 2
export const cell = (x: number, y: number) => {
  const i = Math.floor(x + HALF), j = Math.floor(y + HALF)
  return i < 0 || j < 0 || i >= N || j >= N ? -1 : j * N + i
}
/** The widest water anybody swims, in metres. */
export const SWIM = 45
export interface Rect { x0: number; y0: number; x1: number; y1: number }
export const rectDist = (x: number, y: number, r: Rect) => Math.hypot(Math.max(r.x0 - x, 0, x - r.x1), Math.max(r.y0 - y, 0, y - r.y1))

export class Grid {
  /** 1 when terrain is walkable. */
  base = new Uint8Array(N * N)
  /** Building id occupying a cell, 0 when free. */
  occ = new Int32Array(N * N)
  /** Gate owner + 1, or 0. */
  gate = new Uint8Array(N * N)
  /** Cells taken by anything, including walkable farms. */
  taken = new Uint8Array(N * N)
  /** Water a swimmer may cross: 1 when wet. How far the search has swum without touching ground, and whether the last path has water in it. */
  wet = new Uint8Array(N * N); private far = new Float32Array(N * N); swam = false
  private g = new Float32Array(N * N); private from = new Int32Array(N * N); private seen = new Uint32Array(N * N); private done = new Uint32Array(N * N)
  /** Cells the last search looked at: what it cost. */
  work = 0; private mark = new Uint32Array(N * N); private marks = 0
  private stamp = 0; private heap = new Int32Array(N * N * 4); private key = new Float32Array(N * N * 4); private hn = 0

  /** 1 while the battle is turned round for the second player. */
  turned = 0
  open(c: number, team: number) { return c >= 0 && this.base[c] === 1 && (this.occ[c] === 0 || this.gate[c] === (team ^ this.turned) + 1) }
  openAt(x: number, y: number, team: number) { return this.open(cell(x, y), team) }

  private push(c: number, k: number) {
    let i = this.hn++; const h = this.heap, q = this.key
    while (i > 0) { const p = (i - 1) >> 1; if (q[p] <= k) break; h[i] = h[p]; q[i] = q[p]; i = p }
    h[i] = c; q[i] = k
  }
  private pop() {
    const h = this.heap, q = this.key, top = h[0], c = h[--this.hn], k = q[this.hn]; let i = 0
    for (;;) { let s = i * 2 + 1; if (s >= this.hn) break; if (s + 1 < this.hn && q[s + 1] < q[s]) s++; if (q[s] >= k) break; h[i] = h[s]; q[i] = q[s]; i = s }
    h[i] = c; q[i] = k; return top
  }

  /** How near to the goal anybody from outside can come. Ground around it that is walled in, or no ground at all, does not count. `from` is known to lie outside. */
  private nearest(goal: Rect, reach: number, from: number, pass: (c: number) => boolean) {
    const m = ++this.marks, { mark } = this, R = 40, cx = (goal.x0 + goal.x1) / 2, cy = (goal.y0 + goal.y1) / 2, l: [number, number][] = [], x0 = Math.floor(goal.x0 - R), x1 = Math.ceil(goal.x1 + R), y0 = Math.floor(goal.y0 - R), y1 = Math.ceil(goal.y1 + R); if (cx - cx || cy - cy) return reach
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const c = cell(x + .5, y + .5), d = rectDist(x + .5, y + .5, goal); if (c >= 0 && d <= R && pass(c)) l.push([d, c]) }
    l.sort((a, b) => a[0] - b[0]); let left = 12000
    for (const [d, c] of l) { if (mark[c] === m) continue; const q = [c]; mark[c] = m; let out = false
      for (let i = 0; i < q.length && !out; i++) { const k = q[i]; if (k === from || --left < 0) { out = true; break } for (const e of [k + 1, k - 1, k + N, k - N]) if (e >= 0 && e < N * N && mark[e] !== m && pass(e)) { mark[e] = m; q.push(e) } }
      if (out) return Math.max(reach, d) }
    return reach
  }

  /** Path from a point to within `reach` of a rectangle. With `breach`, structures cost extra instead of blocking. */
  find(sx: number, sy: number, goal: Rect, reach: number, team: number, breach = false, cap = 110000, swim = false): number[] | null {
    let s = cell(sx, sy); if (s < 0) return null
    const st = ++this.stamp, { g, from, seen, done, wet, far } = this, pass = (c: number) => this.open(c, team) || swim && wet[c] === 1; this.hn = 0; this.swam = false; far[s] = 0
    const hx = (c: number) => { const x = c % N - HALF + .5, y = (c / N | 0) - HALF + .5; return rectDist(x, y, goal) }, K = 1.35 // a slightly greedy search is several times faster and the result is smoothed anyway
    g[s] = 0; from[s] = -1; seen[s] = st; this.push(s, hx(s) * K); let best = s, bd = hx(s), n = 0, end = -1
    while (this.hn && n++ < cap) {
      // a long search asks once whether the goal can be reached at all, and is content with the nearest place if not
      if (n === 5000 && !breach) { reach = this.nearest(goal, reach, s, pass); if (bd <= reach) { end = best; break } }
      const c = this.pop(); if (done[c] === st) continue; done[c] = st
      const d = hx(c); if (d < bd) { bd = d; best = c }
      if (d <= reach) { end = c; break }
      const ci = c % N
      for (let k = 0; k < 8; k++) {
        const dx = k < 4 ? [1, -1, 0, 0][k] : [1, 1, -1, -1][k - 4], dy = k < 4 ? [0, 0, 1, -1][k] : [1, -1, 1, -1][k - 4]
        if (ci + dx < 0 || ci + dx >= N) continue
        const e = c + dx + dy * N; if (e < 0 || e >= N * N || done[e] === st || !this.base[e] && !(swim && wet[e])) continue
        let w = k < 4 ? 1 : 1.414; const sea = swim && wet[e] === 1, run = sea ? far[c] + w : 0; if (run > SWIM) continue
        if (!pass(e)) { if (!breach) continue; w += 14 } else if (k > 3 && !breach && (!pass(c + dx) || !pass(c + dy * N))) continue; if (sea) w *= 3.2
        const q = g[c] + w
        if (seen[e] !== st || q < g[e] - 1e-4) { seen[e] = st; g[e] = q; from[e] = c; far[e] = run; this.push(e, q + hx(e) * K) }
      }
    }
    this.work = n; if (end < 0) end = best
    const cs: number[] = []; for (let c = end; c >= 0; c = from[c]) cs.push(c)
    cs.reverse(); const pts = cs.map(c => [c % N - HALF + .5, (c / N | 0) - HALF + .5]); if (breach) return pts.flat()
    // where the way goes through water, corners are only cut within the water or within the land
    const w = swim ? cs.map(c => wet[c]) : null; if (w?.includes(1)) this.swam = true
    const out: number[] = []; let a = 0; pts[0] = [sx, sy]
    while (a < pts.length - 1) { let b = Math.min(pts.length - 1, a + 40); if (this.swam) { let e = a + 1; while (e < b && w![e + 1] === w![a + 1]) e++; b = e } while (b > a + 1 && !this.los(pts[a][0], pts[a][1], pts[b][0], pts[b][1], team, this.swam)) b--; out.push(pts[b][0], pts[b][1]); a = b }
    return out
  }
  /** Clear straight walk, with body width. */
  los(x0: number, y0: number, x1: number, y1: number, team: number, swim = false) {
    const d = Math.hypot(x1 - x0, y1 - y0), n = Math.ceil(d / .45); if (!n) return true
    const nx = -(y1 - y0) / d * .4, ny = (x1 - x0) / d * .4
    for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n; for (const k of [1, -1]) { const c = cell(x + nx * k, y + ny * k); if (!this.open(c, team) && !(swim && this.wet[c] === 1)) return false } }
    return true
  }
  /** Closest open cell centre to a point. */
  near(x: number, y: number, team: number, max = 30): [number, number] {
    if (this.openAt(x, y, team)) return [x, y]
    for (let r = 1; r < max; r++) for (let k = 0; k < 8 * r; k++) { const a = k / (8 * r) * Math.PI * 2, px = Math.floor(x + Math.cos(a) * r) + .5, py = Math.floor(y + Math.sin(a) * r) + .5; if (this.openAt(px, py, team)) return [px, py] }
    return [x, y]
  }
}
