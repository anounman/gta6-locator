"""Bake the night map site/n/ from site/g/ (same file names): roads become street light, water ink, cities glow.
python3 tools/7_night_tiles.py [tile ...]   without names: only the missing tiles, about 50 s at a time, run again until it says 73"""
import cv2,os,sys,glob,time,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));G=ROOT+'/site/g/';N=os.environ.get('OUT',ROOT+'/site/n')+'/';os.makedirs(N,exist_ok=True);t0=time.time();cv2.setNumThreads(2)
def ld(z,x,y):
    p=f'{G}{z}_{x}_{y}.webp';return cv2.imread(p) if os.path.exists(p) else None
def blur(m,s):
    if s<6:return cv2.GaussianBlur(m,(0,0),s)
    k=int(s/2.5);h,w=m.shape;q=cv2.GaussianBlur(cv2.resize(m,(max(1,w//k),max(1,h//k)),interpolation=cv2.INTER_AREA),(0,0),s/k);return cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC)
def grade(b,z):
    f=b.astype('f4')/255;B,Gc,R=f[...,0],f[...,1],f[...,2];mn=f.min(-1);mx=f.max(-1);L=.114*B+.587*Gc+.299*R
    px={1:8,2:4,3:2,4:1}[z]
    # masks; colour is noisy in the source, so smooth it before deciding what is a highway
    q=cv2.blur(R-B,(0,0) if 0 else (max(3,int(9/px)|1),)*2)
    road=np.clip((mn-.735)/.1,0,1)                                  # near white lines
    hwy=np.clip((q-.025)/.05,0,1)*np.clip((mn-.66)/.08,0,1)          # cream highways
    water=np.clip((B-R-.22)/.12,0,1)*np.clip((B-Gc+.02)/.1,0,1)
    sand=np.clip((R-B-.16)/.12,0,1)*np.clip((R-.62)/.1,0,1)*(1-hwy)
    urban=np.clip(1-np.abs(L-.68)/.13,0,1)*np.clip(1-(mx-mn-.06)/.08,0,1)*(1-road)
    green=np.clip((Gc-R-.03)/.08,0,1)*(1-water)
    def c(h):return np.array([int(h[i:i+2],16)/255 for i in(5,3,1)],'f4')
    shade=np.clip((L-.45)/.35,-.6,1)[...,None]
    out=np.ones_like(f)*c('#141a2e')*(1+.35*shade)
    land=c('#0f2226')*(1+1.3*np.clip((L-.45)/.3,-.55,1.2))[...,None]
    def mix(o,m,t):m=m[...,None];return o*(1-m)+t*m
    out=mix(out,green,land)
    deep=np.clip((L-.44)/.2,0,1)[...,None];w=c('#070c1f')*(1-deep)+c('#0f2f52')*deep
    out=mix(out,water,w)
    out=mix(out,urban,c('#272445')*(1+1.1*(L-.66)[...,None]*3))
    out=mix(out,sand,c('#7a4b4d'))
    r=np.maximum(road,hwy)
    if z>1:
        k=max(3,int(46/px)|1);d=max(1,k//9);sm=cv2.resize(r,None,fx=1/d,fy=1/d,interpolation=cv2.INTER_AREA);wide=cv2.morphologyEx(sm,cv2.MORPH_OPEN,np.ones((k//d,k//d)));wide=cv2.resize(cv2.GaussianBlur(wide,(0,0),1),(r.shape[1],r.shape[0]))
        r=r*(1-.62*np.clip(wide*1.3,0,1))
    else:
        wide=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((5,5)));r=r*(1-.62*np.clip(cv2.GaussianBlur(wide,(0,0),1)*1.3,0,1))
    dens=blur(urban*.8,90/px*1.6);dens=np.clip(dens*1.5,0,1)
    lamp=c('#ff9a5c');cool=c('#5a6d93')
    rc=cool*(1-dens[...,None])*.95+lamp*dens[...,None]*.92
    rc=mix(rc,hwy,c('#ffc27a'))
    out=mix(out,r*(.55+.4*np.maximum(dens,hwy)),rc)
    g1=blur(r*(.25+dens+.6*hwy),max(1.2,14/px));g2=blur(r*dens+hwy*r*.4,max(3,60/px))
    out+=g1[...,None]*c('#ff7a3c')*.17+g2[...,None]*c('#e8236a')*.55
    # shoreline glow
    sh=blur(1-water,max(1.5,30/px))*water;out+=sh[...,None]*c('#1b8fa8')*.38
    if z==1:out=out*(1+.34*(1-water))[...,None]
    return (np.clip(out,0,1)*255+.5).astype('u1')
P=160
def run(z,x,y):
    o=f'{N}{z}_{x}_{y}.webp'
    if os.path.exists(o) and len(sys.argv)<2:return 0
    c=ld(z,x,y);h,w=c.shape[:2]
    if z==1:a=grade(c,1)
    else:
        big=np.zeros((h+2*P,w+2*P,3),'u1');big[:]=c[2,2]
        big=cv2.copyMakeBorder(c,P,P,P,P,cv2.BORDER_REPLICATE)
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                if dx or dy:
                    q=ld(z,x+dx,y+dy)
                    if q is None or q.shape!=c.shape:continue
                    ys=slice(0,P) if dy<0 else slice(P,P+h) if dy==0 else slice(P+h,None);xs=slice(0,P) if dx<0 else slice(P,P+w) if dx==0 else slice(P+w,None)
                    sy=slice(h-P,h) if dy<0 else slice(0,h) if dy==0 else slice(0,P);sx=slice(w-P,w) if dx<0 else slice(0,w) if dx==0 else slice(0,P)
                    big[ys,xs]=q[sy,sx]
        a=grade(big,z)[P:P+h,P:P+w]
    cv2.imwrite(o,a,[cv2.IMWRITE_WEBP_QUALITY,80]);return 1
if __name__=='__main__':
    todo=[tuple(map(int,os.path.basename(p)[:-5].split('_'))) for p in sorted(glob.glob(G+'*.webp'))]
    if len(sys.argv)>1:todo=[t for t in todo if '_'.join(map(str,t)) in sys.argv[1:]]
    for t in todo:
        if time.time()-t0>46:print('more');break
        run(*t)
    print(len(os.listdir(N)),time.time()-t0)
