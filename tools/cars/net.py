import sys,os,numpy as np
S='./';sys.path.append(S+'design/cinema-work/py')
import onnxruntime as ort,cv2
from PIL import Image
cv2.setNumThreads(1);_s=None
def net(im):
    global _s
    if _s is None:o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1;_s=ort.InferenceSession(S+'design/cinema-work/onnx/isnet.onnx',o)
    H,W=im.shape[:2];x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_CUBIC if W<1024 else cv2.INTER_AREA).astype('f4');x=(x/255-.5).transpose(2,0,1)[None]
    a=_s.run(None,{_s.get_inputs()[0].name:x})[0][0,0];a=(a-a.min())/(a.max()-a.min()+1e-6);return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
def photo(f):
    for d in('up/','build/up2/'):
        if os.path.exists(S+d+f):return np.asarray(Image.open(S+d+f).convert('RGB'))
def bbox(a,t=.5,pad=0):
    ys,xs=np.where(a>t);H,W=a.shape;p=int(pad*max(xs.max()-xs.min(),ys.max()-ys.min()));return max(0,xs.min()-p),max(0,ys.min()-p),min(W,xs.max()+1+p),min(H,ys.max()+1+p)
def biggest(a,t=.35):
    n,l,st,_=cv2.connectedComponentsWithStats((a>t).astype('u1'));
    if n<2:return a*0
    k=1+st[1:,4].argmax();return a*(cv2.dilate((l==k).astype('u1'),np.ones((5,5)))>0)
