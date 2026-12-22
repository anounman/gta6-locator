"""Mask + corrections + clean edge + even light -> build/work/c/<id>.png (full quality). make.py [ids]"""
import sys
from net import *;from pick import PICK,B;from edits import E as ED
F={i:f for l in PICK.values() for i,f in l};os.makedirs(B+'work/c',exist_ok=True)
def poly(ps,shape):
    m=np.zeros((shape[0]*2,shape[1]*2),'u1')
    for p in ps:cv2.fillPoly(m,[np.array(p,'i4')*2],255)
    return cv2.GaussianBlur(cv2.resize(m,(shape[1],shape[0]),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),1)
def light(rgb,a):
    """Lift dark photos to the brightness of the studio pictures. One curve for the whole picture, no painting."""
    L=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)[a>.9].astype('f4');hi=np.percentile(L,98);m=L.mean();x=rgb.astype('f4')
    g=np.clip(232/max(hi,1),1,1.55);x=x*g;x=np.where(x>220,220+35*(1-np.exp(-(x-220)/35)),x);m2=min(m*g,250)
    if m2<88:q=max(.68,np.log(88/255)/np.log(m2/255));x=255*(np.clip(x,0,255)/255)**q
    return x.clip(0,255).astype('u1')
def make(i):
    e=ED[i];im=photo(F[i]);a=np.asarray(Image.open(f'{B}work/m1/{i}.png')).astype('f4')/255
    a=np.clip((a-.15)/.7,0,1) if e.get('soft') else np.clip((a-.38)/.42,0,1)
    if e.get('add'):a=np.maximum(a,poly(e['add'],a.shape))
    if e.get('cut'):a=a*(1-poly(e['cut'],a.shape))
    if e.get('then'):a=np.maximum(a,poly(e['then'],a.shape))
    if not e.get('open'):      # close small holes inside the body
        n,l,st,_=cv2.connectedComponentsWithStats((a<.5).astype('u1'),connectivity=4);big=(a>.5).sum()*.012
        for k in range(1,n):
            x,y,w,h,s=st[k]
            if s<big and x>0 and y>0 and x+w<a.shape[1] and y+h<a.shape[0]:a=np.maximum(a,cv2.GaussianBlur(cv2.dilate((l==k).astype('f4'),np.ones((5,5))),(0,0),.8))
    if not e.get('soft'):a=cv2.GaussianBlur(cv2.morphologyEx(a,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))) if not e.get('open') else a,(0,0),.7)
    if not e.get('many'):a=biggest(a,.3)
    solid=cv2.erode((a>.95).astype('u1'),np.ones((3,3)));f=im.astype('f4')*solid[...,None];w=cv2.GaussianBlur(solid.astype('f4'),(0,0),3)[...,None];fill=cv2.GaussianBlur(f,(0,0),3)/np.maximum(w,.02)
    rgb=np.where((solid[...,None]>0)|(w<=.02),im,fill*.8+im*.2).clip(0,255).astype('u1');rgb=light(rgb,a);x0,y0,x1,y1=bbox(a,.5);p=5;H,W=a.shape;x0=max(0,x0-p);y0=max(0,y0-p);x1=min(W,x1+p);y1=min(H,y1+p)
    return Image.fromarray(np.dstack([rgb,(a*255).astype('u1')])[y0:y1,x0:x1])
if __name__=='__main__':
    for i in sys.argv[1:] or [k for k in ED if k[0]!='x']:
        try:make(i).save(f'{B}work/c/{i}.png')
        except Exception as x:print(i,repr(x))
