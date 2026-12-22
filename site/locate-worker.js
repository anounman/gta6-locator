// Web Worker: finds where a photo of the in-game map was taken. No network calls apart from loc.wasm and the reference.
// The reference is ref.json in the page: ref.bin as base64, because claude.ai refuses .bin files. locate-worker.js?ref.bin loads the raw file.
// in:  {id, rgba: ArrayBuffer, w, h}   (photo scaled so that its longest side is about 1280 px)
// out: {id, progress: 0..1}  then  {id, ok, inliers, cells, matches, H, ms}  or {id, error}
// H is a 3x3 row-major matrix: photo pixel -> [X, Y] with world x = X - 12288 and world y = 12288 - Y (metres).
let ex, ready;
const REF = self.location?.search.slice(1) || 'ref.json';
// a file can fail once on a weak connection: try again twice before giving up
const grab = async (f, n = 2) => { try { const r = await fetch(f); if (!r.ok) throw new Error(f + ' did not load: ' + r.status); return r; } catch (e) { if (!n) throw e; await new Promise(a => setTimeout(a, n > 1 ? 1200 : 3500)); return grab(f, n - 1); } };
const get = async f => (await grab(f)).arrayBuffer();
async function reference() {
  const b = await get(REF); if (!REF.endsWith('.json')) return b;
  const s = atob(JSON.parse(new TextDecoder().decode(b)).base64), a = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
  return a.buffer;
}
async function init() {
  const none = () => 0;
  const [mod, ref] = await Promise.all([get('loc.wasm'), reference()]);
  const { instance } = await WebAssembly.instantiate(mod, { wasi_snapshot_preview1: { fd_close: none, fd_seek: none, fd_write: none } });
  ex = instance.exports; ex._initialize();
  const p = ex.alloc(ref.byteLength); new Uint8Array(ex.memory.buffer).set(new Uint8Array(ref), p);
  const n = ex.load_ref(p, ref.byteLength); ex.release(p); if (!n) throw new Error('reference did not load');
}
// A photo of a flat map can only be turned, scaled and tilted a little. A false match usually folds, mirrors, stretches or
// squashes the photo to a point, so look at the shape as well as the number of agreeing features.
// fit = scale found by voting, which the final transform must still agree with.
function plausible(H, fit, w, h) {
  const at = (x, y) => {
    const z = H[6] * x + H[7] * y + H[8], X = (H[0] * x + H[1] * y + H[2]) / z, Y = (H[3] * x + H[4] * y + H[5]) / z;
    const a = (H[0] - H[6] * X) / z, b = (H[1] - H[7] * X) / z, c = (H[3] - H[6] * Y) / z, d = (H[4] - H[7] * Y) / z;
    const det = a * d - b * c, q = (a * a + b * b + c * c + d * d) / 2, r = Math.sqrt(Math.max(0, q * q - det * det));
    return { z, det, scale: Math.sqrt(Math.abs(det)), stretch: Math.sqrt((q + r) / Math.max(q - r, 1e-12)) };
  };
  const mid = at(w / 2, h / 2), all = [mid, at(0, 0), at(w, 0), at(w, h), at(0, h)], s = all.map(p => p.scale);
  return all.every(p => p.det > 0 && p.z / mid.z > .4 && p.stretch < 2.2) && mid.stretch < 1.6
    && mid.scale / fit > .6 && mid.scale / fit < 1.6 && Math.max(...s) / Math.min(...s) < 2.5;
}
// cells = how many separate parts of the photo agree
const trust = (inliers, cells, H, fit, w, h) => inliers >= 10 && cells >= 8 && plausible(H, fit, w, h);
onmessage = async e => {
  const { id, rgba, w, h } = e.data;
  try {
    await (ready ??= init());
    const t = performance.now(), p = ex.alloc(w * h * 4);
    new Uint8Array(ex.memory.buffer).set(new Uint8Array(rgba), p);
    const n = ex.features(p, w, h, 1500); ex.release(p); postMessage({ id, progress: .15, features: n });
    ex.match_begin(); for (let d = 0; d < n;) { d = ex.match_step(100); postMessage({ id, progress: .15 + .8 * d / n }); }
    const inliers = ex.locate(w, h), o = [...new Float32Array(ex.memory.buffer, ex.out(), 12)], H = o.slice(0, 9);
    postMessage({ id, ok: trust(inliers, o[9], H, o[11], w, h), inliers, cells: o[9], matches: o[10], H, ms: Math.round(performance.now() - t) });
  } catch (err) { ready = undefined; postMessage({ id, error: String(err) }); }
};
