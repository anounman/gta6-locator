"""Cut the studio vehicles out of their photos.
usage: studio_3_matte.py --data <folder with src.json, studio.json and up/> --isnet <dir> --plates <dir> --fixes <studio_fixes.json>
                         --out <car dir> --index <cuts-studio.json> [--redo] [vehicle name...]
Because every studio photo shares one backdrop, the empty plate (studio_2_plates.py) tells which part of an edge pixel is backdrop.
 1. IS-Net gives the certain inside and outside; plate difference adds thin parts (aerials, spokes, blades) and opens holes.
 2. The band between is solved by closed-form matting (Levin et al.) with the plate estimate as data term.
 3. Edge colours: backdrop is subtracted, pale rings left by the enlarger are replaced by the colour just inside.
Stops after 50 s; run again to go on."""
import sys,os,re,shutil,json,time,argparse,numpy as np,cv2
import scipy.sparse as sp,scipy.sparse.linalg as sl
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from studio_2_plates import fit
cv2.setNumThreads(1);G=cv2.GaussianBlur
def slug(n):return ''.join(c if c.isalnum() else '-' for c in n.lower().replace("'",'')).strip('-')
K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
dil=lambda m,r:cv2.dilate(m.astype('u1'),K(r))>0
ero=lambda m,r:cv2.erode(m.astype('u1'),K(r),borderValue=1)>0
def spread(v,m,sig=(2,5,12,40,120)):
    """carry the values of v known in m into the rest of the picture"""
    m=m.astype('f4');q=v*m[...,None];done=m.copy()
    for s in sig:
        w=G(m,(0,0),s);b=G(v*m[...,None],(0,0),s)/np.maximum(w,1e-6)[...,None];t=(done==0)&(w>.004);q[t]=b[t];done[t]=1
    return q
def big(m,n,conn=8):
    k,l,s,_=cv2.connectedComponentsWithStats(m.astype('u1'),connectivity=conn);g=s[:,4]>=n;g[0]=False;return g[l]
def touching(m,seed):
    k,l=cv2.connectedComponents(m.astype('u1'));g=np.zeros(k,bool);g[np.unique(l[seed&m])]=1;g[0]=False;return g[l]
def closed_form(I,known,val,data,wdata,eps=1e-5):
    """alpha for the unknown pixels; I in 0..1, data term wdata*(a-data)^2"""
    h,w=known.shape;act=cv2.dilate((~known).astype('u1'),np.ones((3,3)))>0;act[[0,-1]]=0;act[:,[0,-1]]=0;c=np.flatnonzero(act)
    off=np.array([dy*w+dx for dy in(-1,0,1) for dx in(-1,0,1)]);ind=c[:,None]+off;X=I.reshape(-1,3)[ind].astype('f8');mu=X.mean(1,keepdims=True);D=X-mu
    C=np.linalg.inv(np.einsum('nki,nkj->nij',D,D)/9+eps/9*np.eye(3));V=(1+np.einsum('nki,nij,nlj->nkl',D,C,D))/9;V=np.eye(9)-V
    use=np.unique(ind);mp=np.full(h*w,-1);mp[use]=np.arange(len(use));r=mp[np.repeat(ind,9,1)].ravel();cc=mp[np.tile(ind,(1,9))].ravel()
    L=sp.coo_matrix((V.ravel(),(r,cc)),shape=(len(use),)*2).tocsr();kn=known.ravel()[use];d=np.where(kn,100.,wdata.ravel()[use]);b=np.where(kn,val.ravel()[use],data.ravel()[use])
    x,_=sl.cg(L+sp.diags(d),d*b,x0=b,rtol=1e-5,maxiter=600,M=sp.diags(1/(L.diagonal()+d)));o=val.astype('f8').copy().ravel();u=use[~kn];o[u]=x[~kn];return o.reshape(h,w).clip(0,1).astype('f4')
def poly(m,pts,v):
    t=np.zeros(m.shape,'u1');cv2.fillPoly(t,[np.round(np.array(pts)*16).astype('i4')],1,cv2.LINE_8,4);m[t>0]=v
def cut(im,a0,pl,kind,fx,dbg=None):
    H,W=a0.shape;im=im.astype('f4');P=(pl*fit(im,pl,~dil(a0>.03,30))).astype('f4');ys,xs=np.where(a0>.5);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();bh=y1-y0;Y=np.arange(H)[:,None]*np.ones((1,W));m=36
    X0,X1,Y0,Y1=max(0,x0-m-40*(kind=='sky')),min(W,x1+m+40*(kind=='sky')),max(0,y0-m-30),min(H,y1+m)
    ex=fx.get('box')
    if ex:X0,Y0,X1,Y1=ex
    s=np.s_[Y0:Y1,X0:X1];I,P,a0,Y=im[s],P[s],a0[s],Y[s]
    # the plate is good to about ten levels; take the slow remaining error out where the backdrop is plainly in view
    ho=fx.get('hole',0);gx=G(I,(0,0),1).mean(-1);gr=np.hypot(cv2.Sobel(gx,cv2.CV_32F,1,0),cv2.Sobel(gx,cv2.CV_32F,0,1));dm=np.abs(I-P).max(-1)
    see=(dm<30)&(gr<fx.get('calm',10))&((a0<.04)|((a0<.999)&bool(ho)&(Y<y0+bh*fx.get('holeto',.45))&(Y>y0+bh*fx.get('holefrom',0))));see=ero(see,2);see=big(see,60)
    lr=np.log((I+3)/(P+3));c=np.zeros_like(lr);w=np.zeros_like(gr)
    for sg in(6,14,40):
        g=G(see.astype('f4'),(0,0),sg);t=(w==0)&(g>.12);c[t]=(G(lr*see[...,None],(0,0),sg)/np.maximum(g,1e-5)[...,None])[t];w[t]=1
    P=(P*np.exp(cv2.GaussianBlur(c,(0,0),4))).astype('f4')
    d=np.sqrt(((I-P)**2).mean(-1));dm=np.abs(I-P).max(-1);th=fx.get('thin',16)
    # shadow and floor light: the backdrop made darker without its own detail
    rat=(I+3)/(P+3);chroma=rat.max(-1)-rat.min(-1);lum=rat.mean(-1);low=Y>y0+bh*(.5 if kind=='studio' else 0)
    floorish=low&(chroma<.24+.25*(1-lum).clip(0,1))&(lum<1.06)
    sf=a0>.93;sb=a0<.04
    # thin parts IS-Net missed
    if kind!='sea' or fx.get('thin'):
        lim=Y<y0+bh*(1.2 if kind=='sky' else fx.get('thinto',.62))
        t=(dm>th)&lim&(a0<.5)&~(floorish if kind=='studio' else np.zeros_like(low));
        if kind=='studio' and not fx.get('pale'):t&=~((chroma<.2)&(lum>.985))        # pale rings the enlarger draws around dark edges
        if kind=='sky':t&=~(((I-P).min(-1)>-3)&(a0<.5))
        t=touching(t|(a0>.5),a0>.5)&t;far=cv2.distanceTransform((a0<.5).astype('u1'),cv2.DIST_L2,5)>fx.get('reach',7)
        t=touching(t,far&t)&t;t=big(t,18);sb&=~dil(t,3);thin=t
    else:thin=np.zeros_like(sf)
    # floor shadow taken for vehicle: navy, and reachable from the outside floor
    shade=np.zeros_like(sf)
    if kind=='studio':
        me=I.mean(-1);q=(Y>y0+bh*.55)&((((I[...,0]-I[...,2])/(me+8)>.3)&(me<125)&(a0<fx.get('shade',.985)))|(floorish&(a0<.8)))
        shade=touching(q|(a0<.04),a0<.04)&q;shade=big(cv2.morphologyEx(shade.astype('u1'),cv2.MORPH_OPEN,K(2))>0,60);sb|=shade;sf&=~shade
    # holes: enclosed places where the backdrop shows
    hole=np.zeros_like(sf)
    if ho:
        hole=(d<ho)&(cv2.blur(d,(3,3))<ho*1.3);hole=big(cv2.morphologyEx(hole.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3)))>0,fx.get('holemin',40))
        if 'holeto' in fx:hole&=Y<y0+bh*fx['holeto']
        if 'holefrom' in fx:hole&=Y>y0+bh*fx['holefrom']
    offs=lambda pts:[(x-X0,y-Y0) for x,y in pts]
    r=fx.get('band',4);sf=ero(sf,r)&~dil(hole,r-1);sb=(ero(sb,r)&~dil(thin,2))|ero(hole,1)|ero(shade,2)
    if not ho and kind=='studio':     # a dark patch wholly inside a closed car is a grille, not a hole
        nl,lb,st,_=cv2.connectedComponentsWithStats((~sf).astype('u1'),connectivity=8)
        for i in range(1,nl):
            g=lb==i
            if not (sb&g).any() and st[i,0]>0 and st[i,1]>0 and (np.median(dm[g])>25 or np.median(a0[g])>.35):sf|=g
    inn=np.zeros_like(sf);outm=np.zeros_like(sf)
    for p in fx.get('in',[]):poly(inn,offs(p),True)
    if 'water' in fx:w=fx['water'];poly(outm,offs(w+[[w[-1][0],H],[w[0][0],H]]),True)     # hull line: everything under it is water
    for p in fx.get('out',[]):poly(outm,offs(p),True)
    for w,p in fx.get('line',[]):cv2.polylines(inn8:=inn.astype('u1'),[np.round(np.array(offs(p))*16).astype('i4')],False,1,w+2,cv2.LINE_8,4);inn|=inn8>0     # chrome bars and aerials, traced by hand
    # inside a hand-drawn part the outline is the drawn one
    sf=(sf&~dil(outm,2))|ero(inn,1);sb=(sb&~dil(inn,2))|ero(outm,1);sf&=~sb
    # backdrop with its shadows, carried in from the certain outside
    lr=np.log(rat.clip(.05,3));bgk=sb&~thin;B=((P+3)*np.exp(spread(lr.astype('f4'),bgk,(2,4,9,25,80)))-3).clip(0,255)
    F=spread(I,sf,(3,7,16,50,150));fb=F-B;n2=(fb**2).sum(-1);ac=(((I-B)*fb).sum(-1)/np.maximum(n2,1)).clip(0,1)
    dB=np.sqrt(((I-B)**2).sum(-1));wide=dB>60;conf=(n2/70**2).clip(0,1)
    data=conf*ac+(1-conf)*a0
    if kind=='sky' or thin.any():data=np.where(thin&(a0<.6),np.maximum(data,(dB/fx.get('thinfull',70)).clip(0,1)),data)
    # far darker or more colourful than the backdrop: it is vehicle, whatever the guess of its colour says
    data=np.where((a0>.5)&wide&~floorish,np.maximum(data,(dB/90).clip(0,1)),data)
    # well inside, a pale panel looks like backdrop to the plate: there the network's word counts
    deep=np.zeros_like(sf)
    if kind!='sky':
        deep=(cv2.distanceTransform((~sb).astype('u1'),cv2.DIST_L2,5)>fx.get('deep',7))&~dil(hole,3)&(a0>.35);data=np.where(deep,np.maximum(data,((a0-.3)/.4).clip(0,1)),data)
    known=sf|sb;val=np.where(sf,1.,0.);wd=.02+.12*np.maximum(conf,deep)+.05*(kind=='sky')
    a=closed_form(I/255,known,val,data,wd)
    for p in fx.get('glass',[]):     # clear pane: the even part goes see-through, whatever shows in or behind it stays
        g=np.zeros(a.shape,'u1');poly(g,offs(p),1);q=(g>0)&(I.min(-1)>120);med=np.median(I[q],0);k=np.clip((np.sqrt(((I-med)**2).sum(-1))-32)/60,fx.get('pane',.42),1).astype('f4')
        g=cv2.GaussianBlur(ero(g>0,2).astype('f4'),(0,0),1);a=a*(1-g)+np.minimum(a,cv2.GaussianBlur(k,(0,0),.8))*g
    for x,y,rx,ry in fx.get('gaps',[]):     # between spokes: pale means backdrop
        g=np.zeros(a.shape,'f4');cv2.ellipse(g,(int(x-X0),int(y-Y0)),(rx,ry),0,0,360,1.,-1,cv2.LINE_AA);thin|=g>.5;l=(I.mean(-1)+3)/(P.mean(-1)+3)
        a=a*(1-g)+np.minimum(a,G(np.clip(np.maximum((.9-l)/.18,(chroma-.24)/.25),0,1).astype('f4'),(0,0),.9))*g
    if dbg is not None:dbg.update(sf=sf,sb=sb,thin=thin,hole=hole,data=data,raw=a.copy(),B=B,F=F,I=I)
    return a,I,B,sf,thin,(X0,Y0),inn,outm
def finish(a,I,B,thin,fx,kind,scale_to=1000):
    # calm the outline, pull it in a little
    a=np.clip((a-.06)/.88,0,1);sm=G(a,(0,0),fx.get('smooth',1.1));t=G(thin.astype('f4'),(0,0),3).clip(0,1);e=fx.get('pull',.56);st=fx.get('steep',1.5)
    a=np.where(t>.25,a,np.clip((sm-e)*st+.5,0,1)).astype('f4')
    a[a<.03]=0;m=a>.2;keep=big(m,max(90,int(m.sum()*fx.get('minpart',.012))));a*=G(dil(keep,2).astype('f4'),(0,0),.7)
    # colours
    A=a[...,None];f=np.where(A>.02,(I-(1-A)*B)/np.maximum(A,.35),I).clip(0,255);core=ero(a>.97,2);inn=spread(I,core,(1.5,3,6,14,40))
    dist=cv2.distanceTransform((a>.5).astype('u1'),cv2.DIST_L2,5)
    db=lambda c:np.sqrt(((c-B)**2).sum(-1));pale=((db(inn)-db(f))/np.maximum(db(inn),20)).clip(0,1)
    near=np.clip((fx.get('ring',4.5)-dist)/2.5,0,1)*(1-t);wt=np.maximum(near*np.clip(pale*2.2,0,1),(1-a)*.85*(1-t))[...,None]
    ft=np.where(A>.02,(I-(1-A)*B)/np.maximum(A,.2),I).clip(0,255);f=np.where(t[...,None]>.25,ft,f*(1-wt)+inn*wt)
    f=np.where((a<.02)[...,None],spread(f.astype('f4'),a>.3,(1.5,4,10)),f)
    return a,f.clip(0,255)
def save(a,f,out,sl):
    ys,xs=np.where(a>.12);y0,y1,x0,x1=max(0,ys.min()-3),ys.max()+4,max(0,xs.min()-3),xs.max()+4;a,f=a[y0:y1,x0:x1],f[y0:y1,x0:x1];h,w=a.shape;q=min(1000/max(h,w),1.3)
    W,H=round(w*q),round(h*q);A=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1);C=(cv2.resize(f*np.maximum(a,.004)[...,None],(W,H),interpolation=cv2.INTER_CUBIC)/np.maximum(cv2.resize(np.maximum(a,.004),(W,H),interpolation=cv2.INTER_CUBIC),.004)[...,None]).clip(0,255)
    rgb=C[...,::-1].round().astype('u1');pic=Image.fromarray(np.dstack([rgb,(A*255).round().astype('u1')]))
    for q in(86,83,80,77):     # busy ones a little lower, so that no file weighs much more than the rest
        pic.save(f'{out}/{sl}.webp',quality=q,alpha_quality=95 if q>80 else 85,method=6)
        if os.path.getsize(f'{out}/{sl}.webp')<46*1024:break
    hsv=cv2.cvtColor(rgb[A>.9][None],cv2.COLOR_RGB2HSV)[0].astype('f4');wt=(hsv[:,1]/255)**2*(hsv[:,2]/255);hh=np.histogram(hsv[:,0],36,(0,180),weights=wt)[0]
    return [sl,W,H,int(hh.argmax()*10+5),round(float(wt.mean()),3)]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for q in('data','isnet','plates','fixes','out','index'):p.add_argument('--'+q,required=True)
    p.add_argument('--redo',action='store_true');p.add_argument('--debug');p.add_argument('names',nargs='*');A=p.parse_args();t0=time.time()
    L=lambda f:json.load(open(f));src=L(A.data+'/src.json');sets=L(A.data+'/studio.json');FX=L(A.fixes) if os.path.exists(A.fixes) else {};idx=L(A.index) if os.path.exists(A.index) else {};os.makedirs(A.out,exist_ok=True)
    kind={n:k for k,v in sets.items() for n in v};PL={};left=0;first={}
    for n in kind:first.setdefault(src[n],n)     # two vehicles that share a photo share the cut-out; corrections belong to the first name
    for n in A.names or list(kind):
        if FX.get(n,{}).get('drop'):idx.pop(n,None);continue
        if n in idx and not A.redo:continue
        p=first[src[n]]
        if p!=n:
            if FX.get(p,{}).get('drop'):idx.pop(n,None)
            elif p in idx:shutil.copy(f'{A.out}/{slug(p)}.webp',f'{A.out}/{slug(n)}.webp');idx[n]=[slug(n)]+idx[p][1:]
            json.dump(idx,open(A.index,'w'),ensure_ascii=False);continue
        stem=os.path.basename(src[n]).rsplit('.',1)[0]
        if not os.path.exists(f'{A.isnet}/{stem}.npz'):continue
        if time.time()-t0>44:left+=1;continue
        k=kind[n];PL.setdefault(k,np.load(f'{A.plates}/{k}.npy'));z=np.load(f'{A.isnet}/{stem}.npz');fx={**FX.get('*'+k,{}),**{a:b for g,b2 in FX.items() if g[0]=='~' and re.search(g[1:],n) for a,b in b2.items()},**FX.get(n,{})}
        a0=z['crop'].astype('f4')/255
        if fx.get('full'):a0=np.maximum(a0,z['full']/255.)
        im=cv2.imread(f'{A.data}/up/{stem}.png');dbg={} if A.debug else None
        a,I,B,sf,thin,o,inn,outm=cut(im,a0,PL[k],k,fx,dbg);a,f=finish(a,I,B,thin,fx,k);idx[n]=save(a,f,A.out,slug(n))
        if A.debug:
            g=lambda q:cv2.cvtColor((q*255).astype('u1'),8);tri=np.where(sf,255,np.where(dbg['sb'],0,128)).astype('u1');tri=cv2.cvtColor(tri,8);tri[thin]=(0,0,255);tri[dbg['hole']]=(255,0,0)
            cv2.imwrite(f'{A.debug}/{slug(n)}.jpg',np.vstack([np.hstack([I.astype('u1'),tri]),np.hstack([g(dbg['data']),g(a)]),np.hstack([B.astype('u1'),f.astype('u1')])]))
        json.dump(idx,open(A.index,'w'),ensure_ascii=False)
        print(slug(n),o,idx[n][1:],os.path.getsize(f'{A.out}/{slug(n)}.webp')//1024,'KB',round(time.time()-t0,1))
    print('left',left)
