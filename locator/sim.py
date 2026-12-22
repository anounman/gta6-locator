import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import cv2,numpy as np
day=np.load(ROOT+'/sources/day.npy');night=np.load(ROOT+'/sources/night.npy')
land=None
def landmask():
    global land
    if land is None:
        h=cv2.resize(day,(512,672),interpolation=cv2.INTER_AREA).astype(int)
        land=(h[...,0]-h[...,2]<70)&(h.sum(2)>0)
        land=cv2.erode(land.astype(np.uint8),np.ones((3,3)))
    return land
def query(rng,style=None,wm=None,fog=None,photo=True):
    L=landmask();ys,xs=np.nonzero(L);i=rng.integers(len(ys))
    cx,cy=xs[i]*32-12288,12288-ys[i]*32
    style=style or rng.choice(['day','night']);src=day if style=='day' else night
    wm=wm or float(np.exp(rng.uniform(np.log(1500),np.log(13000))))
    W,H=1600,900;s=W/wm            # px per metre on the game screen
    M=np.array([[s*2,0,W/2-(cx+12288)*s],[0,s*2,H/2-(12288-cy)*s]],float)  # src px(0.5px/m)->screen
    im=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA if s<.5 else cv2.INTER_CUBIC,borderValue=(180,145,45)) if s>=.45 else None
    if im is None:
        k=s*2;sm=cv2.GaussianBlur(src,(0,0),max(.01,.45/k))
        im=cv2.warpAffine(sm,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(180,145,45))
    fog=rng.uniform(0,.55) if fog is None else fog
    n=np.zeros((9,16),np.float32);n[:]=rng.random((9,16));n=cv2.resize(cv2.GaussianBlur(n,(0,0),1.3),(W,H),interpolation=cv2.INTER_CUBIC)
    mask=(n<np.quantile(n,fog)).astype(np.float32);mask=cv2.GaussianBlur(mask,(0,0),12)[...,None]
    im=(im*(1-mask)+np.array([70,62,58])*mask+rng.normal(0,1,im.shape)).clip(0,255).astype(np.uint8)
    for _ in range(rng.integers(10,60)):
        p=(int(rng.integers(W)),int(rng.integers(H)));c=tuple(int(v) for v in rng.integers(0,255,3));cv2.circle(im,p,int(rng.integers(8,16)),(255,255,255),-1);cv2.circle(im,p,int(rng.integers(5,11)),c,-1)
    cv2.rectangle(im,(0,0),(int(rng.integers(0,420)),H),(20,20,20),-1);cv2.rectangle(im,(0,H-50),(W,H),(15,15,15),-1)
    A=np.vstack([M,[0,0,1]])
    if photo:
        PW,PH=1600,1200;f=rng.uniform(.62,1.0);w=PW*f;h=w*9/16;ox,oy=(PW-w)*rng.uniform(.2,.8),(PH-h)*rng.uniform(.2,.8)
        q=np.array([[ox,oy],[ox+w,oy],[ox+w,oy+h],[ox,oy+h]],np.float32)+rng.uniform(-.055,.055,(4,2)).astype(np.float32)*w
        R=cv2.getRotationMatrix2D((PW/2,PH/2),rng.uniform(-9,9),1);q=(q@R[:,:2].T+R[:,2]).astype(np.float32)
        P=cv2.getPerspectiveTransform(np.array([[0,0],[W,0],[W,H],[0,H]],np.float32),q)
        bg=np.full((PH,PW,3),int(rng.integers(15,120)),np.uint8)
        im=cv2.warpPerspective(im,P,(PW,PH),dst=bg.copy(),borderMode=cv2.BORDER_TRANSPARENT,flags=cv2.INTER_AREA)
        im=cv2.GaussianBlur(im,(0,0),rng.uniform(.6,1.8))
        g=rng.uniform(.65,1.6);im=(((im/255.)**g)*np.array([rng.uniform(.8,1.15),1,rng.uniform(.8,1.15)])*255)
        yy,xx=np.mgrid[:PH,:PW];im=im*(1+.05*np.sin(xx*rng.uniform(.6,1.6)+yy*rng.uniform(-.4,.4)))[...,None]
        gx=rng.integers(PW);gy=rng.integers(PH);im=im+80*np.exp(-((xx-gx)**2+(yy-gy)**2)/(2*150**2))[...,None]
        im=(im+rng.normal(0,5,im.shape)).clip(0,255).astype(np.uint8);A=P@A
        im=cv2.imdecode(cv2.imencode('.jpg',im,[1,70])[1],1)
    ctr=np.array([W/2,H/2]);scr=A@np.linalg.inv(np.vstack([M,[0,0,1]]))@np.array([W/2,H/2,1]);scr=scr[:2]/scr[2]
    return im,dict(style=style,wm=wm,fog=fog,cx=cx,cy=cy,px=scr,A=A)
if __name__=='__main__':
    rng=np.random.default_rng(3);o=[]
    for _ in range(4):
        q,i=query(rng);print({k:v for k,v in i.items() if k!='A'});o.append(cv2.resize(q,(700,525)))
    cv2.imwrite(ROOT+'/sources/simq.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]))
