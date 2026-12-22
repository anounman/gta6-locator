"""Does the locator refuse what it should? Simulated map photos must be found, mirrored ones (they look like the map but fit nowhere) refused.
python3 locator/test_trust.py [photos of each kind, default 60] [first seed]   Needs loc.so, ref.bin, day.npy, night.npy (see CLAUDE.md) and node.
Uses the real rule, trust() in locate-worker.js."""
import json, multiprocessing as mp, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(0)  # OpenCV threads hang after a fork
import sim, test_native as T
HERE = os.path.dirname(os.path.abspath(__file__))
def init():
    global ref; ref = np.fromfile(HERE + '/ref.bin', np.uint8); T.L.load_ref(ref.ctypes.data, len(ref))
def one(a):
    kind, seed = a; im, i = sim.query(np.random.default_rng(seed))
    if kind == 'mirrored': im = im[:, ::-1].copy()
    n, c, o, k = T.run(im); right = False
    if c and kind == 'map':
        v = o[:9].reshape(3, 3) @ [i['px'][0] * k, i['px'][1] * k, 1]; v = v[:2] / v[2]
        right = bool(np.hypot(v[0] - (i['cx'] + 12288), v[1] - (12288 - i['cy'])) < max(60, .03 * i['wm']))
    return dict(kind=kind, seed=seed, right=right, n=int(c), o=[float(v) for v in o], w=im.shape[1] * k, h=im.shape[0] * k)
JS = """const fs=require('fs'),trust=new Function('let onmessage;const self={};'+fs.readFileSync(process.argv[1],'utf8')+';return trust')();let bad=0;
const r=JSON.parse(fs.readFileSync(0)).map(x=>({...x,ok:x.n>0&&trust(x.n,x.o[9],x.o.slice(0,9),x.o[11],x.w,x.h)}));
for(const k of ['map','mirrored']){const a=r.filter(x=>x.kind===k),y=a.filter(x=>x.ok),wrong=y.filter(x=>!x.right);bad+=wrong.length;console.log(k+':',a.length,'photos,',y.length-wrong.length,'found,',a.length-y.length,'refused,',wrong.length,'WRONG',wrong.map(x=>x.seed).join(' '))}
process.exit(bad?1:0)"""
if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 60; S = int(sys.argv[2]) if len(sys.argv) > 2 else 0; sim.landmask()
    with mp.Pool(max(1, os.cpu_count() - 1), init) as p: r = p.map(one, [(k, s) for s in range(S, S + N) for k in ('map', 'mirrored')], 1)
    sys.exit(subprocess.run(['node', '-e', JS, HERE + '/locate-worker.js'], input=json.dumps(r), text=True).returncode)
