// Web Worker: finds where a photo of the in-game map was taken. No network calls apart from loc.wasm and ref.bin.
// in:  {rgba: ArrayBuffer, w, h}   (photo scaled so that its longest side is about 1280 px)
// out: {progress: 0..1}  then  {ok, inliers, cells, matches, H, ms}  or {error}
// H is a 3x3 row-major matrix: photo pixel -> [X, Y] with world x = X - 12288 and world y = 12288 - Y (metres).
let ex, ready;
async function init() {
  const none = () => 0;
  const [mod, ref] = await Promise.all([fetch('loc.wasm').then(r => r.arrayBuffer()), fetch('ref.bin').then(r => r.arrayBuffer())]);
  const { instance } = await WebAssembly.instantiate(mod, { wasi_snapshot_preview1: { fd_close: none, fd_seek: none, fd_write: none } });
  ex = instance.exports; ex._initialize();
  const p = ex.alloc(ref.byteLength); new Uint8Array(ex.memory.buffer).set(new Uint8Array(ref), p);
  const n = ex.load_ref(p, ref.byteLength); ex.release(p); if (!n) throw new Error('reference did not load');
}
onmessage = async e => {
  try {
    await (ready ??= init());
    const t = performance.now(), { rgba, w, h } = e.data, p = ex.alloc(w * h * 4);
    new Uint8Array(ex.memory.buffer).set(new Uint8Array(rgba), p);
    const n = ex.features(p, w, h, 1500); ex.release(p); postMessage({ progress: .15, features: n });
    ex.match_begin(); for (let d = 0; d < n;) { d = ex.match_step(100); postMessage({ progress: .15 + .8 * d / n }); }
    const inliers = ex.locate(w, h), o = [...new Float32Array(ex.memory.buffer, ex.out(), 12)];
    // cells = how many separate parts of the photo agree. Fewer than 7 means: do not trust it.
    postMessage({ ok: inliers >= 10 && o[9] >= 7, inliers, cells: o[9], matches: o[10], H: o.slice(0, 9), ms: Math.round(performance.now() - t) });
  } catch (err) { ready = undefined; postMessage({ error: String(err) }); }
};
