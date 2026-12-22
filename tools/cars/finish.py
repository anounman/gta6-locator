"""Last step, after studio_3_matte.py, cut_game.py and repair.py do: merge both indexes into cuts.json, drop what cannot be used, check everything, draw best.jpg.
The hue in the two working indexes is in full degrees; cuts.json holds hue/2, which is what the page expects (it multiplies by 2)."""
import json,os
from PIL import Image,ImageDraw,ImageFont
B='./build/';L=lambda f:json.load(open(f))
DROP=["Blazing Mallard","Vice Vinyl Coquette","Mer-Can Blast"]
BEST=["Gold Rush Tempesta","Raul's Tempesta","Bubblegum Growler","Gentrifier Comet","Status RSX","Dolce Vita RSX","Honeycomb Emerus","Dante's Vitello","Pop Art Cypher","Chameleon Elegy","Citrus Ganado","Cotton Candy Devanity","Cherry Bomb Chino","Soaring Phoenix","Rampant Stallion","DriveShaft Gauntlet","Rocket Slamvan","Blue Silk Walton","Broken Oak Bobcat","DIY Chavos","Acid Youga","Love Fist Youga","Gravekeeper Walton","Smuggler Caracara","Tap-Tap Walton","'73 BF Injection","Venomous Marshall","Narcos Cavalcade","Murica Dominator","Burnished Alvino","Crushed Velvet Double-T","Donk Boomazoom","Black Dragon Maverick","Ocean Pearl CB69"]
s,g=L(B+'cuts-studio.json'),L(B+'cuts-game.json');assert not set(s)&set(g);A={**s,**g}
for n in DROP:
    v=A.pop(n,None)
    if v and os.path.exists(f'{B}car/{v[0]}.webp'):os.remove(f'{B}car/{v[0]}.webp')
A={n:[v[0],v[1],v[2],v[3]//2,v[4]] for n,v in sorted(A.items())}
K={m[0] for m in L('site/vehicle-models.json')};bad=[n for n in A if n not in K]+[n for n in BEST if n not in A];tot=0
for n,v in A.items():
    p=f'{B}car/{v[0]}.webp';im=Image.open(p);im.load();tot+=os.path.getsize(p)
    if im.size!=(v[1],v[2]) or im.mode!='RGBA' or im.getchannel('A').getextrema()[0]>0 or not 0<=v[3]<180:bad.append((n,im.size,im.mode))
f={x[:-5] for x in os.listdir(B+'car')};u=[v[0] for v in A.values()];bad+=list(f^set(u));assert len(u)==len(set(u))
print(len(A),'cut-outs',len(f),'files',round(tot/1e6,2),'MB, problems:',bad)
json.dump({'cuts':A,'best':BEST},open(B+'cuts.json','w'),ensure_ascii=False,separators=(',',':'))
def sheet(names,out,cols,W,H,bgs):
    F=ImageFont.load_default(14);S=Image.new('RGB',(cols*W,-(-len(names)//cols)*(H+20)),'white');d=ImageDraw.Draw(S)
    for i,n in enumerate(names):
        x,y=i%cols*W,i//cols*(H+20);bg=bgs[(i//cols+i%cols)%len(bgs)];d.rectangle((x,y,x+W-1,y+H+19),fill=bg);im=Image.open(f'{B}car/{A[n][0]}.webp');k=min((W-20)/im.width,(H-14)/im.height);im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS);S.paste(im,(x+(W-im.width)//2,y+8+(H-14-im.height)//2),im);d.text((x+6,y+H+1),f'{n}  {A[n][1]}x{A[n][2]}',fill='white' if sum(bg)<450 else 'black',font=F)
    S.save(out,quality=88)
if __name__=='__main__':
    C=[(8,11,24),(237,240,245),(212,18,79)];sheet(BEST,B+'best.jpg',4,480,300,C)
    R=[n for n in L(B+'tools/repairs.json')]+["Western Zombie Bobber","Pink Licorice Astron","Rugger Rhode"];sheet(R,B+'work/rv/rep1.jpg',4,480,300,C);sheet(R,B+'work/rv/rep2.jpg',4,480,300,C[1:]+C[:1]);sheet(R,B+'work/rv/rep3.jpg',4,480,300,C[2:]+C[:2])
