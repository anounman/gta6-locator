// Web Worker: routes on the game's roads, and facts for hints. No network calls apart from roads.json.
// in:  {id, route: [[x, y], [x, y]]}  out: {id, path: [[x, y, kind], ...], steps: [...], metres, road}   kind: 0 highway, 1 main, 2 street, 3 track, 4 off road
// in:  {id, ways: 1}               out: {id, ways: [[x, y, x, y, ...], ...]}   all highways
// in:  {id, facts: [x, y]}            out: {id, highway: {d, dx, dy, name}, coast: {d, dx, dy, inland}, road: {d}}   dx, dy point from the thing to the spot
let G, ready;
const COST = [1, 1.2, 1.4, 2.2], CELL = 250, cellOf = (x, y) => Math.floor(x / CELL) + ',' + Math.floor(y / CELL);
function build(d) {
  const n = d.n, N = n.length / 2, adj = Array.from({ length: N }, () => []), E = [], cells = new Map(), comp = new Int32Array(N).fill(-1);
  for (const r of d.e) {
    let x = n[r[0] * 2], y = n[r[0] * 2 + 1]; const p = [[x, y]];
    for (let i = 3; i < r.length; i += 2) { x += r[i]; y += r[i + 1]; p.push([x, y]); }
    p.push([n[r[1] * 2], n[r[1] * 2 + 1]]);
    let len = 0; for (let i = 1; i < p.length; i++) len += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    const e = { a: r[0], b: r[1], k: r[2], p, len }, id = E.push(e) - 1; adj[e.a].push(id); adj[e.b].push(id);
    const seen = new Set();
    for (let i = 1; i < p.length; i++) { const m = Math.max(1, Math.ceil(Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]) / (CELL / 2))); for (let j = 0; j <= m; j++) seen.add(cellOf(p[i - 1][0] + (p[i][0] - p[i - 1][0]) * j / m, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * j / m)); }
    for (const c of seen) { if (!cells.has(c)) cells.set(c, []); cells.get(c).push(id); }
  }
  let c = 0, best = [0, 0];
  for (let s = 0; s < N; s++) { if (comp[s] >= 0) continue; const st = [s]; comp[s] = c; let size = 0; while (st.length) { const v = st.pop(); size++; for (const i of adj[v]) { const w = E[i].a === v ? E[i].b : E[i].a; if (comp[w] < 0) { comp[w] = c; st.push(w); } } } if (size > best[0]) best = [size, c]; c++; }
  return { n, N, adj, E, cells, comp, main: best[1], coast: d.c || [], signs: d.s || [] };
}
// a file can fail once on a weak connection: try again twice before giving up
const grab = async (f, n = 2) => { try { const r = await fetch(f); if (!r.ok) throw new Error(f + ' did not load: ' + r.status); return r; } catch (e) { if (!n) throw e; await new Promise(a => setTimeout(a, n > 1 ? 1200 : 3500)); return grab(f, n - 1); } };
const load = () => ready ??= grab('roads.json').then(r => r.json()).then(d => { G = build(d); }).catch(e => { ready = undefined; throw e; });
// closest point on a line of points
function onLine(p, x, y) {
  let b = { d: 1e9 }, run = 0;
  for (let i = 1; i < p.length; i++) {
    const [ax, ay] = p[i - 1], ux = p[i][0] - ax, uy = p[i][1] - ay, L = ux * ux + uy * uy, t = L ? Math.max(0, Math.min(1, ((x - ax) * ux + (y - ay) * uy) / L)) : 0, px = ax + ux * t, py = ay + uy * t, d = Math.hypot(px - x, py - y);
    if (d < b.d) b = { d, x: px, y: py, i, at: run + Math.sqrt(L) * t }; run += Math.sqrt(L);
  }
  return b;
}
// roads near a point, nearest first. more: also those up to this much farther than the nearest
function snap(x, y, reach, more = 0, ok = () => true) {
  const R = Math.ceil(reach / CELL), X = Math.floor(x / CELL), Y = Math.floor(y / CELL), out = [], seen = new Set(); let near = 1e9;
  for (let r = 0; r <= R; r++) {
    if ((r - 1) * CELL > near + more) break;
    for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) {
      if (Math.max(Math.abs(i), Math.abs(j)) !== r) continue;
      for (const id of G.cells.get((X + i) + ',' + (Y + j)) || []) {
        if (seen.has(id) || !ok(G.E[id])) continue; seen.add(id); const q = onLine(G.E[id].p, x, y); q.id = id; near = Math.min(near, q.d); out.push(q);
      }
    }
  }
  return out.filter(q => q.d <= near + more).sort((a, b) => a.d - b.d);
}
function cut(p, a, b) {               // part of a line between two distances, in the order a -> b
  if (a > b) return cut(p, b, a).reverse();
  const out = []; let run = 0;
  for (let i = 1; i < p.length; i++) {
    const L = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]), at = t => [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * t, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * t];
    if (run + L >= a && run <= b && L) { if (!out.length) out.push(at(Math.max(0, (a - run) / L))); out.push(at(Math.min(1, (b - run) / L))); }
    run += L;
  }
  return out;
}
const WALK = 3;                       // leaving the road costs this much per metre
function search(As, Bs, x1, y1) {     // A*, from any road near the start to any road near the goal
  const { E, adj, n, N } = G, g = new Float64Array(N).fill(Infinity), from = new Int32Array(N).fill(-1), seedOf = new Map(), done = new Uint8Array(N), heap = [], goals = new Map();
  const h = v => Math.hypot(n[v * 2] - x1, n[v * 2 + 1] - y1);
  const push = (f, v) => { let i = heap.push([f, v]) - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
  const pop = () => { const t = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[i][0] <= heap[c][0]) break; [heap[c], heap[i]] = [heap[i], heap[c]]; i = c; } } return t; };
  let best = Infinity, end = null;
  for (const A of As) {
    const e = E[A.id], seed = (v, d) => { if (d < g[v]) { g[v] = d; from[v] = -2; seedOf.set(v, A); push(d + h(v), v); } };
    seed(e.a, A.d * WALK + A.at * COST[e.k]); seed(e.b, A.d * WALK + (e.len - A.at) * COST[e.k]);
    for (const B of Bs) if (B.id === A.id) { const c = (A.d + B.d) * WALK + Math.abs(A.at - B.at) * COST[e.k]; if (c < best) { best = c; end = { A, B, v: -1 }; } }
  }
  for (const B of Bs) { const e = E[B.id]; for (const [v, d] of [[e.a, B.at], [e.b, e.len - B.at]]) { if (!goals.has(v)) goals.set(v, []); goals.get(v).push([B, B.d * WALK + d * COST[e.k]]); } }
  while (heap.length) {
    const [f, v] = pop(); if (f >= best) break; if (done[v]) continue; done[v] = 1;
    for (const [B, c] of goals.get(v) || []) if (g[v] + c < best) { best = g[v] + c; end = { B, v }; }
    for (const i of adj[v]) { const e = E[i], w = e.a === v ? e.b : e.a, c = g[v] + e.len * COST[e.k]; if (c < g[w]) { g[w] = c; from[w] = i; push(c + h(w), w); } }
  }
  if (!end) return null;
  const { B } = end, eb = E[B.id]; if (end.v < 0) return { A: end.A, B, legs: [{ k: eb.k, p: cut(eb.p, end.A.at, B.at) }] };
  let v = end.v; const legs = [{ k: eb.k, p: cut(eb.p, v === eb.a ? 0 : eb.len, B.at), node: v }];
  while (from[v] !== -2) { const e = E[from[v]], w = e.a === v ? e.b : e.a; legs.push({ k: e.k, p: e.a === w ? e.p : [...e.p].reverse(), node: w }); v = w; }
  const A = seedOf.get(v), ea = E[A.id]; legs.push({ k: ea.k, p: cut(ea.p, A.at, v === ea.a ? 0 : ea.len) }); return { A, B, legs: legs.reverse() };
}
const lineLen = p => { let s = 0; for (let i = 1; i < p.length; i++) s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return s; };
const DIRS = ['east', 'north-east', 'north', 'north-west', 'west', 'south-west', 'south', 'south-east'], dir = (x, y) => DIRS[Math.round(Math.atan2(y, x) / (Math.PI / 4) + 8) % 8];
// heading over the first or last metres of a line
function heading(p, end) { const q = end ? [...p].reverse() : p; let run = 0, i = 1; for (; i < q.length - 1; i++) { run += Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]); if (run > 22) break; } const s = end ? -1 : 1; return [(q[i][0] - q[0][0]) * s, (q[i][1] - q[0][1]) * s]; }
const ROAD = ['the highway', 'the main road', 'the street', 'the track'];
function route([x0, y0], [x1, y1]) {
  const air = Math.hypot(x1 - x0, y1 - y0), direct = () => ({ path: [[x0, y0, 4], [x1, y1, 4]], steps: [{ x: x0, y: y0, t: 'Go straight ' + dir(x1 - x0, y1 - y0), d: air }], metres: air, road: false });
  const found = search(snap(x0, y0, 5000, 260).slice(0, 14), snap(x1, y1, 5000, 260).slice(0, 14), x1, y1);
  if (!found || found.A.d + found.B.d > air * 1.1) return direct();
  const { A, B } = found, legs = found.legs.filter(l => l.p.length > 1 && lineLen(l.p) > .5); if (!legs.length) return direct();
  const path = [], steps = [], add = (p, k) => p.forEach(q => { const l = path[path.length - 1]; if (!l || Math.hypot(l[0] - q[0], l[1] - q[1]) > .5) path.push([Math.round(q[0]), Math.round(q[1]), k]); });
  if (A.d > 12) { path.push([x0, y0, 4]); steps.push({ x: x0, y: y0, t: `Get to the road, ${dir(A.x - x0, A.y - y0)} of you`, d: A.d }); }
  legs.forEach((l, i) => {
    add(l.p, l.k); const len = lineLen(l.p), [hx, hy] = heading(l.p), o = { x: l.p[0][0], y: l.p[0][1], d: len, k: l.k };
    if (!i) { steps.push({ ...o, t: `Follow ${ROAD[l.k]} ${dir(hx, hy)}` }); return; }
    const [px, py] = heading(legs[i - 1].p, true), turn = Math.atan2(px * hy - py * hx, px * hx + py * hy) * 180 / Math.PI, s = steps[steps.length - 1], cross = l.node === undefined || G.adj[legs[i - 1].node ?? l.node]?.length > 2, a = Math.abs(turn);
    const on = l.k === 0 && s.k !== 0, offH = l.k !== 0 && s.k === 0;
    if (a > 150 && len > 40) steps.push({ ...o, t: 'Turn around' });
    else if (cross && a > 38) steps.push({ ...o, t: `Turn ${turn > 0 ? 'left' : 'right'}` + (on ? ' onto the highway' : '') });
    else if ((on || offH) && len > 60) steps.push({ ...o, t: on ? `Join the highway ${dir(hx, hy)}` : `Leave the highway, keep ${turn > 6 ? 'left' : turn < -6 ? 'right' : 'straight'}` });
    else { s.d += len; if (len > 60) s.k = l.k; }
  });
  // tiny pieces are drawing noise: fold them into the step before
  for (let i = steps.length - 1; i > 0; i--) if (steps[i].d < 14 && i < steps.length - 1) { steps[i - 1].d += steps[i].d; steps.splice(i, 1); }
  if (B.d > 12) { path.push([x1, y1, 4]); steps.push({ x: B.x, y: B.y, t: `Leave the road: it is ${dir(x1 - B.x, y1 - B.y)} of here`, d: B.d }); }
  steps.forEach(s => { s.d = Math.round(s.d); s.x = Math.round(s.x); s.y = Math.round(s.y); delete s.k; });
  return { path, steps, metres: Math.round(legs.reduce((t, l) => t + lineLen(l.p), 0) + (A.d > 12 ? A.d : 0) + (B.d > 12 ? B.d : 0)), road: true, water: A.d > 400 || B.d > 400 };
}
function facts([x, y]) {
  const out = {}; const h = snap(x, y, 4000, 0, e => e.k === 0 && e.len > 60)[0];
  if (h) { let s = null, sd = 1500; for (const g of G.signs) { const d = Math.hypot(g[1] - h.x, g[2] - h.y); if (d < sd) { sd = d; s = g[0]; } } out.highway = { d: h.d, dx: x - h.x, dy: y - h.y, name: s, x: h.x, y: h.y }; }
  const r = snap(x, y, 1500)[0]; if (r) out.road = { d: r.d, k: G.E[r.id].k };
  let c = null, inland = false;
  for (const o of G.coast) { const p = []; for (let i = 0; i < o.length; i += 2) p.push([o[i], o[i + 1]]); const q = onLine(p, x, y); if (!c || q.d < c.d) c = q; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i][1] > y !== p[j][1] > y && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) inland = !inland; }
  if (c) out.coast = { d: c.d, dx: x - c.x, dy: y - c.y, inland };
  return out;
}
onmessage = async ({ data: q }) => { try { await load(); postMessage({ id: q.id, ...(q.route ? route(...q.route) : q.ways ? { ways: G.E.filter(e => e.k === 0).map(e => e.p.flat()) } : facts(q.facts)) }); } catch (e) { postMessage({ id: q.id, error: String(e) }); } };
