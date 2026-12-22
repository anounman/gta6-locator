"""Rough masks for the studio photos: IS-Net on the whole picture, then again on a tight crop (plain and mirrored), which
doubles the detail. usage: studio_1_isnet.py <isnet.onnx> <enlarged photo dir> <out dir> <onnxruntime dir> [stem...]
Stops after 50 s; run again to go on."""
import sys,os,time,glob
model,up,out,ortdir=sys.argv[1:5];sys.path.append(ortdir)
import numpy as np,cv2,onnxruntime as ort
cv2.setNumThreads(1);t0=time.time();os.makedirs(out,exist_ok=True)
o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1;s=ort.InferenceSession(model,o);inp=s.get_inputs()[0].name
def net(im):
    H,W=im.shape[:2];x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA if W>1024 else cv2.INTER_CUBIC).astype('f4')
    a=s.run(None,{inp:(x/255-.5).transpose(2,0,1)[None]})[0][0,0];a=(a-a.min())/(a.max()-a.min()+1e-6)
    return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA if W<1024 else cv2.INTER_CUBIC).clip(0,1)
left=0
for st in sys.argv[5:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(up+'/*.png')):
    f=f'{out}/{st}.npz'
    if os.path.exists(f):continue
    if time.time()-t0>45:left+=1;continue
    im=cv2.cvtColor(cv2.imread(f'{up}/{st}.png'),cv2.COLOR_BGR2RGB);H,W=im.shape[:2];a=net(im)
    ys,xs=np.where(a>.4);m=40;x0,x1,y0,y1=max(0,xs.min()-m),min(W,xs.max()+m),max(0,ys.min()-m),min(H,ys.max()+m)
    c=im[y0:y1,x0:x1];b=(net(c)+net(c[:,::-1].copy())[:,::-1])/2;d=np.zeros_like(a);d[y0:y1,x0:x1]=b
    np.savez_compressed(f,full=(a*255).astype('u1'),crop=(d*255).astype('u1'))
print('left',left,round(time.time()-t0))
