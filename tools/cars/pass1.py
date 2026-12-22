"""IS-Net on the region around each vehicle -> alpha masks in build/work/m1. Stops after 48 s, start again to go on."""
import time
from net import *;from pick import PICK,B;from boxes import BOX
os.makedirs(B+'work/m1',exist_ok=True);t0=time.time();left=0;F={i:f for l in PICK.values() for i,f in l}
for i,b in BOX.items():
    o=f'{B}work/m1/{i}.png'
    if os.path.exists(o):continue
    if time.time()-t0>48:left+=1;continue
    im=photo(F[i]);H,W=im.shape[:2];k=H/180;x0,y0,x1,y1=[int(v*k) for v in b];x1=min(W,x1);y1=min(H,y1);a=np.zeros((H,W),'f4');a[y0:y1,x0:x1]=net(im[y0:y1,x0:x1]);Image.fromarray((a*255).astype('u1')).save(o)
print('left',left)
