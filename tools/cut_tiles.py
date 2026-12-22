import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import os,json
Image.MAX_IMAGE_PIXELS=None
im=Image.open(ROOT+'/sources/full.bmp'); sea=(44,104,166)
W,H=im.size; d=ImageDraw.Draw(im)
d.rectangle([3930+12288,0,W,H],fill=sea); d.rectangle([-1500+12288,12288+7950,W,12288+8900],fill=sea)
cur=im; idx=[]; tot=0
for z in (4,3,2,1):
    n=0
    if z==1:
        cur.save(ROOT+'/site/t/1_0_0.webp',quality=72); n=1
    else:
        for y in range(0,(cur.height+2047)//2048):
            for x in range(0,(cur.width+2047)//2048):
                t=Image.new('RGB',(2048,2048),sea); t.paste(cur.crop((x*2048,y*2048,min(cur.width,x*2048+2048),min(cur.height,y*2048+2048))),(0,0))
                ex=t.convert('L').getextrema()
                if ex[1]-ex[0]<26: continue
                f=ROOT+f'/site/t/{z}_{x}_{y}.webp'; t.save(f,quality=68,method=3); n+=1; idx.append(f'{z}_{x}_{y}')
    print(z,cur.size,n)
    if z>1: cur=cur.resize((cur.width//2,cur.height//2),Image.BOX)
print(' '.join(idx)); json.dump(idx,open(ROOT+'/sources/idx.json','w'))
im.resize((800,1050),Image.BOX).save(ROOT+'/sources/full_s.jpg')
