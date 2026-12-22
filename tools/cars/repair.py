"""Last repairs, drawn by eye in pixels of the 1280x720 photo (repairs.json: {vehicle: [step,...]}). Works on both sets.
steps: ["add",pts] part of the vehicle, solid; ["cut",pts] not vehicle; ["line",width,pts] thin bar or wire; ["fill",pts] close every hole inside this region;
["solid",pts,floor] raise alpha that is already above floor to full; ["loose",min px,pts?] delete loose bits smaller than this (inside pts); ["matte",pts,lo,hi,sign?] alpha from difference to the backdrop colour; ["feather",n] edge blur for later steps
usage: repair.py base <names>   get the unrepaired cut-out in photo pixels -> work/rp/<slug>.npz
       repair.py do <names>     apply repairs.json, write build/car/<slug>.webp and the index entry"""
import sys,os,json,re,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2
from PIL import Image
cv2.setNumThreads(1)
S='./';B=S+'build/';W_=S+'design/cinema-work/';L=lambda f:json.load(open(f))
slug=lambda n:''.join(c if c.isalnum() else '-' for c in n.lower().replace("'",'')).strip('-')
SRC=L(W_+'src.json');SETS=L(W_+'studio.json');KIND={n:k for k,v in SETS.items() for n in v}
def base_studio(n):
    import studio_3_matte as M
    FX=L(B+'tools/studio_fixes.json');k=KIND[n];stem=os.path.basename(SRC[n]).rsplit('.',1)[0];first=next(q for q in KIND if SRC[q]==SRC[n])
    z=np.load(f'{B}st/isnet/{stem}.npz');fx={**FX.get('*'+k,{}),**{a:b for g,b2 in FX.items() if g[0]=='~' and re.search(g[1:],first) for a,b in b2.items()},**FX.get(first,{})}
    a0=z['crop'].astype('f4')/255
    if fx.get('full'):a0=np.maximum(a0,z['full']/255.)
    im=cv2.imread(f'{W_}up/{stem}.png');a,I,Bk,sf,thin,o,inn,outm=M.cut(im,a0,np.load(f'{B}st/plates/{k}.npy'),k,fx);a,f=M.finish(a,I,Bk,thin,fx,k)
    H,W=im.shape[:2];A=np.zeros((H,W),'f4');F=im.astype('f4').copy();P=im.astype('f4').copy();h,w=a.shape;s=np.s_[o[1]:o[1]+h,o[0]:o[0]+w];A[s]=a;F[s]=f;P[s]=Bk
    return A,F[...,::-1],im[...,::-1],P[...,::-1]
def game_id(n):
    from pick import PICK;from edits import E
    l=[i for i in E if i[0]!='x' and any(i==j for j,f in PICK.get(n,[]))];return l[0]
def base_g(n):
    import make as K;i=game_id(n);K.bbox=lambda a,*x:(0,0,a.shape[1],a.shape[0]);r=np.asarray(K.make(i));im=K.photo(K.F[i]);a=r[...,3].astype('f4')/255
    # the same brightening for the untouched photo
    return a,r[...,:3].astype('f4'),K.light(im,a),None
def base(n):
    f=f'{B}work/rp/{slug(n)}.npz'
    if not os.path.exists(f):
        A,F,I,P=base_studio(n) if n in KIND else base_g(n)
        np.savez_compressed(f,a=(A*255).round().astype('u1'),f=F.clip(0,255).astype('u1'),i=I.astype('u1'),p=(P if P is not None else I*0).clip(0,255).astype('u1'))
    z=np.load(f);return z['a'].astype('f4')/255,z['f'].astype('f4'),z['i'].astype('f4'),z['p'].astype('f4')
def mask(shape,pts,blur=.8):
    t=np.zeros(shape,'f4');cv2.fillPoly(t,[np.round(np.array(pts)*16).astype('i4')],1.,cv2.LINE_AA if 0 else cv2.LINE_8,4);return cv2.GaussianBlur(t,(0,0),blur) if blur else t
def apply(n,steps):
    a,f,I,P=base(n);bl=.8
    def put(m):
        nonlocal a,f
        # take the photo where it was not solid before
        g=((m>a)*np.clip((m-a)*1.5,0,1))[...,None];f=f*(1-g)+I*g;a=np.maximum(a,m)
    for st in steps:
        k=st[0]
        if k=='feather':bl=st[1]
        elif k=='add':put(mask(a.shape,st[1],bl))
        elif k=='cut':a=a*(1-mask(a.shape,st[1],bl))
        elif k=='line':
            t=np.zeros(a.shape,'u1');cv2.polylines(t,[np.round(np.array(st[2])*16).astype('i4')],False,255,max(1,int(round(st[1]))),cv2.LINE_AA,4);put(cv2.GaussianBlur(t.astype('f4')/255,(0,0),.6))
        elif k=='wire':      # a dark wire: like line, but the colour is the darkest right there (the edge pixels are half backdrop)
            t=np.zeros(a.shape,'u1');cv2.polylines(t,[np.round(np.array(st[2])*16).astype('i4')],False,255,max(1,int(round(st[1]))),cv2.LINE_AA,4);t=cv2.GaussianBlur(t.astype('f4')/255,(0,0),.5);r=(cv2.dilate(t,np.ones((5,5)))>.05)[...,None]
            f=np.where(r,cv2.erode(I,np.ones((5,5))),f);a=np.maximum(a,t)
        elif k=='hair':      # thin dark lines (spokes) that the photo shows
            r=mask(a.shape,st[1],.8);l=I.mean(-1);bh=cv2.morphologyEx(l,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))-l;m=np.clip((bh-st[2])/(st[3]-st[2]),0,1)*r
            g=((m>a)&(m>.02))[...,None];f=np.where(g,cv2.erode(I,np.ones((3,3)))*.8,f);a=np.maximum(a,m)
        elif k=='pane':      # clear glass: a faint veil in the photo's own colour
            m=mask(a.shape,st[1],bl)*st[2];g=(m>a)[...,None];f=np.where(g,I,f);a=np.maximum(a,m)
        elif k=='gap':       # pale means backdrop: lo..hi brightness goes from solid to open
            r=mask(a.shape,st[1],.8);l=cv2.GaussianBlur(I.mean(-1),(0,0),.6);a=a*(1-r)+np.minimum(a,1-np.clip((l-st[2])/(st[3]-st[2]),0,1))*r
        elif k=='fill':
            r=mask(a.shape,st[1],0)>0;q=(a<.93).astype('u1');nl,lb=cv2.connectedComponents(q,connectivity=4);t=np.zeros(a.shape,'f4')
            for c in np.unique(lb[r]):
                if c and not (lb[~r]==c).any():t[lb==c]=1
            t=cv2.GaussianBlur(cv2.dilate(t,np.ones((3,3))),(0,0),.7);put(np.where(a>.0,np.maximum(a,t),t))
        elif k=='solid':
            r=mask(a.shape,st[1],1);put(a*(1-r)+np.clip(a/st[2],0,1)*r)
        elif k=='loose':
            r=mask(a.shape,st[2],0)>0 if len(st)>2 else np.ones(a.shape,bool);nl,lb,s,_=cv2.connectedComponentsWithStats((a>.25).astype('u1'),connectivity=8);t=np.zeros(a.shape,'f4')
            for c in range(1,nl):
                if s[c,4]<st[1] and (r&(lb==c)).any():t[lb==c]=1
            a=a*(1-(cv2.dilate(t,np.ones((7,7)))>0)*(cv2.dilate(((lb>0)&(t==0)).astype('u1'),np.ones((3,3)))==0))
        elif k=='matte':     # inside the region, dark or coloured against the pale backdrop is vehicle
            r=mask(a.shape,st[1],.8);bg=P if len(st)<5 else np.array(st[4],'f4');d=np.sqrt(((I-bg)**2).mean(-1));m=np.clip((d-st[2])/(st[3]-st[2]),0,1)*r;put(m)
        else:raise ValueError(k)
    return a.clip(0,1),f.clip(0,255)
def save_game(a,f,s):
    r=np.dstack([f,a*255]);y,x=np.where(a>.12);y0,y1,x0,x1=max(0,y.min()-5),y.max()+6,max(0,x.min()-5),x.max()+6;r=r[y0:y1,x0:x1].astype('f4');h,w=r.shape[:2]
    if max(h,w)>1000:
        q=1000/max(h,w);al=r[...,3:]/255;p=cv2.resize(np.dstack([r[...,:3]*al,r[...,3:]]),(round(w*q),round(h*q)),interpolation=cv2.INTER_AREA);al=p[...,3:]/255;r=np.dstack([np.where(al>.004,p[...,:3]/np.maximum(al,.004),0),p[...,3:]])
    r=r.clip(0,255).round().astype('u1');im=Image.fromarray(r);hsv=cv2.cvtColor(r[...,:3][r[...,3]>230][None],cv2.COLOR_RGB2HSV)[0].astype('f4');wt=(hsv[:,1]/255)**2*(hsv[:,2]/255);h=np.histogram(hsv[:,0],36,(0,180),weights=wt)[0]
    im.save(f'{B}car/{s}.webp',quality=82,alpha_quality=90,method=5);return [s,im.width,im.height,int(h.argmax()*10+5),round(float(wt.mean()),3)]
if __name__=='__main__':
    R=L(B+'tools/repairs.json') if os.path.exists(B+'tools/repairs.json') else {}
    for n in sys.argv[2:] or list(R):
        if sys.argv[1]=='base':base(n);print(n);continue
        same=[q for q in (KIND if n in KIND else [])if SRC[q]==SRC[n]] or [n]
        a,f=apply(n,R[n]);np.savez_compressed(f'{B}work/rp/{slug(n)}.done.npz',a=(a*255).astype('u1'),f=f.astype('u1'))
        if n in KIND:
            import studio_3_matte as M
            for q in same:
                e=M.save(a,f[...,::-1],B+'car',slug(q));ix=L(B+'cuts-studio.json');ix[q]=e;json.dump(ix,open(B+'cuts-studio.json','w'),ensure_ascii=False)
        else:
            e=save_game(a,f,slug(n));ix=L(B+'cuts-game.json');ix[n]=e;json.dump(ix,open(B+'cuts-game.json','w'),ensure_ascii=False,separators=(',',':'))
        print(n,e)
