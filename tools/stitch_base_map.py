import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import os,sys
Image.MAX_IMAGE_PIXELS=None
S=ROOT+'/sources/gtadb/maps/tiles/6/yanis,18'
# region: x -12288..4096 (16 tiles of 1024m), y 12288..-9216 (21)
X0,Y0=-12288,12288; W,H=16,21
im=Image.new('RGB',(W*1024,H*1024),(42,103,168))
for ty in range((16384-Y0)//256,(16384-Y0)//256+H*4):
    for tx in range((X0+16384)//256,(X0+16384)//256+W*4):
        p=f'{S}/5/5,{ty},{tx}.jpg'
        if os.path.exists(p): im.paste(Image.open(p),((tx*256-16384-X0),(ty*256-(16384-Y0))))
print(im.getpixel((100,100)),im.getpixel((3000,3000)))
# cover side panel
import PIL.ImageDraw as D
sea=im.getpixel((16384-420,11000)); print('sea',sea)
im.save(ROOT+'/sources/full.bmp')
im.resize((800,1050)).save(ROOT+'/sources/full_s.jpg')
im.crop((15600,8000,16384,11000)).save(ROOT+'/sources/edge.jpg')
