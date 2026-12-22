"""Cut-outs from in-game photos -> build/car/<slug>.webp and build/cuts-game.json (same format as "cuts" in design/cinema/cinema.json).
Order from scratch: cands.py, sharp.py, pass1.py (IS-Net masks on hand-drawn regions, boxes.py), then this. edits.py holds the corrections drawn by eye; ids starting with x were tried and dropped."""
import json
from net import *;from edits import E;from make import make;from pick import PICK,B
ONLY={'74':["'70 Vapid Reclaimer"]}   # the photo's own caption says '70
slug=lambda n:''.join(c if c.isalnum() else '-' for c in n.lower().replace("'",'')).strip('-')
have=json.load(open(B+'../design/cinema/cinema.json'))['cuts'];os.makedirs(B+'car',exist_ok=True)
old=json.load(open(B+'cuts-game.json')) if os.path.exists(B+'cuts-game.json') else {}
out={}
for i in E:
    if i[0]=='x':continue
    names=ONLY.get(i) or [n for n,l in PICK.items() if any(j==i for j,f in l)];im=make(i);assert names,i
    if max(im.size)>1000:
        q=1000/max(im.size);a=np.asarray(im).astype('f4');al=a[...,3:]/255;p=np.dstack([a[...,:3]*al,a[...,3:]]);size=(round(im.width*q),round(im.height*q))
        p=cv2.resize(p,size,interpolation=cv2.INTER_AREA);al=p[...,3:]/255;im=Image.fromarray(np.dstack([np.where(al>.004,p[...,:3]/np.maximum(al,.004),0),p[...,3:]]).clip(0,255).astype('u1'))
    r=np.asarray(im);hsv=cv2.cvtColor(r[...,:3][r[...,3]>230][None],cv2.COLOR_RGB2HSV)[0].astype('f4');wt=(hsv[:,1]/255)**2*(hsv[:,2]/255);h=np.histogram(hsv[:,0],36,(0,180),weights=wt)[0]
    for n in names:
        assert n not in have and n not in out,n
        s=slug(n);im.save(f'{B}car/{s}.webp',quality=82,alpha_quality=90,method=5);out[n]=[s,im.width,im.height,int(h.argmax()*10+5),round(float(wt.mean()),3)]
for n,v in old.items():
    if n not in out and os.path.exists(f'{B}car/{v[0]}.webp'):os.remove(f'{B}car/{v[0]}.webp')
json.dump(dict(sorted(out.items())),open(B+'cuts-game.json','w'),ensure_ascii=False,separators=(',',':'));print(len(out))
