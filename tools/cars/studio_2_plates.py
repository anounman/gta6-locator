"""Empty backdrop for each photo set (studio, sky, sea): the median of all photos of the set where no vehicle stands, filled in smoothly
where one always stands. usage: studio_2_plates.py <sets.json {set:[vehicle]}> <src.json {vehicle:photo}> <enlarged dir> <isnet dir> <out dir>"""
import sys,os,json,numpy as np,cv2
cv2.setNumThreads(2)
def fit(im,pl,ok):
    """bring the plate to this photo's brightness: smooth gain per channel"""
    H,W=ok.shape;yy,xx=np.mgrid[0:H,0:W].astype('f4');X=xx/W-.5;Y=yy/H-.5;PO=np.stack([np.ones_like(X),X,Y,X*X,X*Y,Y*Y],-1);s=np.zeros_like(ok);s[::max(1,W//200),::max(1,W//200)]=1;s&=ok;A=PO[s];g=[]
    for c in range(3):
        r=np.log((im[s][:,c]+4)/(pl[s][:,c]+4));w=np.ones(len(r),bool)
        for _ in range(4):
            k=np.linalg.lstsq(A[w],r[w],rcond=None)[0];e=np.abs(r-A@k);w=e<max(.012,2*np.median(e))
        g.append(PO@k)
    return np.exp(np.dstack(g))
if __name__=='__main__':
    sets,src,up,net,out=sys.argv[1:6];S=json.load(open(sets));src=json.load(open(src));os.makedirs(out,exist_ok=True)
    for k,names in S.items():
        st=[f for f in dict.fromkeys(os.path.basename(src[n]).rsplit('.',1)[0] for n in names) if os.path.exists(f'{net}/{f}.npz')]
        if len(st)<3:print(k,'too few masks yet');continue
        scale=q=1 if k=='sky' else 4;W,H=1280//q,720//q;yy=np.mgrid[0:H,0:W][0];R=lambda a:a if q==1 else cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)   # studio and sea are smooth: quarter size will do
        I=np.stack([R(cv2.imread(f'{up}/{f}.png')) for f in st]);M=[]
        for f in st:
            z=np.load(f'{net}/{f}.npz');a=R(np.maximum(z['full'],z['crop']))>8;a=cv2.dilate(a.astype('u1'),np.ones((40//q+1,)*2))
            if k!='sky':a|=cv2.dilate(a,np.ones((1,120//q+1)))&(yy>H*.45).astype('u1');a|=np.roll(a,40//q,0)
            M.append(a>0)
        M=np.stack(M);s=1 if k=='sky' else 2
        def med(I,M):
            o=np.zeros((H,W,3),'f4');n=(~M).sum(0)
            for y in range(0,H,40):
                b=I[:,y:y+40].astype('f4');b[M[:,y:y+40]]=np.nan
                with np.errstate(all='ignore'):
                    import warnings;warnings.simplefilter('ignore');o[y:y+40]=np.nanmedian(b,0) if k=='sky' else np.nanpercentile(b,62,0)
            return o,n
        def fill(p,n,need):   # the backdrop is banded, so fill sideways first
            fx,fy=(1,1) if k=='sky' else (3,.6);m=(n>=need).astype('f4');q=np.nan_to_num(p)*m[...,None]
            for sg in [v/scale for v in(4,12,30,80,200)]:
                w=cv2.GaussianBlur(m,(0,0),sg*fx,sigmaY=sg*fy);b=cv2.GaussianBlur(q,(0,0),sg*fx,sigmaY=sg*fy)/np.maximum(w,1e-5)[...,None];t=(m==0)&(w>.03);q[t]=b[t];m[t]=1
            return q
        p,n=med(I,M);p=fill(p,n,min(5,len(st)))
        J=I.astype('f4')
        for i in range(len(st)):J[i]/=fit(J[i],p,~M[i])
        for _ in range(2 if k=='sky' else 1):
            if k=='sky':
                for i in range(len(st)):
                    d=np.abs(J[i]-p).max(-1)>14;M[i]|=cv2.dilate(cv2.morphologyEx(d.astype('u1'),cv2.MORPH_OPEN,np.ones((2,2))),np.ones((9,9)))>0
            p,n=med(J,M);p=fill(p,n,2 if k=='sky' else 5)
        if q>1:p=cv2.GaussianBlur(cv2.resize(p,(1280,720),interpolation=cv2.INTER_CUBIC),(0,0),5)
        np.save(f'{out}/{k}.npy',p.astype('f4'));cv2.imwrite(f'{out}/{k}.png',p.clip(0,255).astype('u1'));cv2.imwrite(f'{out}/{k}-n.png',(n*255//max(1,n.max())).astype('u1'));print(k,len(st),(n<3).mean())
