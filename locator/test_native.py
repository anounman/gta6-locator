import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import ctypes,numpy as np,cv2,sys,time
sys.path.insert(0,ROOT+'/locator')
from sim import *
L=ctypes.CDLL(ROOT+'/locator/loc.so');L.build.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_float];L.out.restype=ctypes.POINTER(ctypes.c_float);L.load_ref.argtypes=[ctypes.c_void_p,ctypes.c_int];L.features.argtypes=[ctypes.c_void_p]+[ctypes.c_int]*3
def build(img,maxk,ct=.012):
    g=np.ascontiguousarray(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY));o=np.zeros(4+maxk*70,np.uint8);n=L.build(g.ctypes.data,g.shape[1],g.shape[0],maxk,o.ctypes.data,ct);return o[:4+n*70]
def run(im,maxk=1500,side=1280):
    k=side/max(im.shape[:2]);s=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else im;k=min(k,1)
    a=np.ascontiguousarray(cv2.cvtColor(s,cv2.COLOR_BGR2RGBA));n=L.features(a.ctypes.data,a.shape[1],a.shape[0],maxk);L.match_begin();L.match_step(99999);c=L.locate(a.shape[1],a.shape[0]);o=np.array([L.out()[i] for i in range(12)]);return n,c,o,k
def test(N,seed,ref,**kw):
    L.load_ref(ref.ctypes.data,len(ref));rng=np.random.default_rng(seed);ok=0;bad=[];good=[]
    for t in range(N):
        im,i=query(rng);n,c,o,k=run(im,**kw);H=o[:9].reshape(3,3);v=H@np.array([i['px'][0]*k,i['px'][1]*k,1]);v=v[:2]/v[2] if c else np.array([9e9,9e9]);e=np.hypot(v[0]-(i['cx']+12288),v[1]-(12288-i['cy']))
        g=e<max(60,.03*i['wm']);ok+=g;(good if g else bad).append((str(i['style']),int(i['wm']),round(float(i['fog']),2),n,int(o[10]) if c else 0,c,int(o[9]) if c else 0,int(min(e,99999))))
    return ok,good,bad
if __name__=='__main__':
    t=time.time();ref=build(day,int(sys.argv[1]));print('ref',(len(ref)-4)//70,len(ref)//1024,'KB',round(time.time()-t));ref.tofile(ROOT+'/locator/ref.bin')
    t=time.time();ok,g,b=test(40,7,ref);print(ok,'/40',round((time.time()-t)/40,2),'s each');print('bad',b);print('weakest good',sorted(g,key=lambda q:q[6])[:8])
