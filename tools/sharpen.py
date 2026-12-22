"""Enlarge the small 320x180 game photos four times with Real-ESRGAN, so they look sharp on a phone. Run before 4_photos.py.
python3 tools/sharpen.py <Leonida-Map>/public/screenshots <realesr-general-x4v3.pth> <output folder> [threads]
Model: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth (BSD 3-Clause). Needs: pip install torch spandrel pillow numpy
Only the files that site/photos.json uses are done, vehicles first. Finished files are kept, so it can be stopped and started again."""
import glob, json, os, sys
import numpy as np, torch
from PIL import Image
from spandrel import ModelLoader
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHOTS, MODEL, OUT = sys.argv[1:4]
torch.set_num_threads(int(sys.argv[4]) if len(sys.argv) > 4 else os.cpu_count()); os.makedirs(OUT, exist_ok=True)
d = json.load(open(ROOT + '/site/photos.json')); src = {f.rsplit('.', 1)[0].replace('gta6-', 'g-'): f for f in sorted(os.listdir(SHOTS))}
names = list(dict.fromkeys(v[0][:-5] for k in ('models', 'spots', 'pins') for v in d[k].values() if v[0] and not v[0].startswith('b-')))
net = ModelLoader().load_from_file(MODEL).eval(); n = 0
for name in names:
    out = f'{OUT}/{name}.webp'
    if os.path.exists(out): continue
    im = Image.open(f'{SHOTS}/{src[name]}').convert('RGB')
    if im.width > 700: continue                       # large enough already
    a = torch.from_numpy(np.array(im)).permute(2, 0, 1)[None].float() / 255
    with torch.inference_mode(): o = net(a).clamp(0, 1)[0]
    Image.fromarray((o.permute(1, 2, 0).numpy() * 255).round().astype('uint8')).save(out + '.tmp', 'WEBP', quality=92, method=2); os.replace(out + '.tmp', out); n += 1
    if n % 200 == 0: print(n, 'of', len(names), flush=True)
print('done', n)
