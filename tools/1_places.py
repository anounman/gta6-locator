import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import csv,json,re,collections,math
r=list(csv.DictReader(open(ROOT+'/sources/places.csv')))
G=[('cards','Collectible cards',1),('hidden','Hidden & secret',1),('collect','Other collectibles',0),('loot','Safes, heists & crime',0),('cars','Cars & garages',0),('stunt','Stunts & races',0),('fun','Activities',0),('shop','Shops & services',0),('food','Food & drink',0),('build','Buildings & landmarks',0)]
HID={'easter-eggs','underwater','waink-scans','rare-animals','unique-weapons','kenton-treasures','doubloons','standout-vehicles','contact-cars','book-swaps','murals','playlists','meditations'}
def grp(x):
    c,g=x['category'],x['group']
    if c in HID: return 'cars' if c in('contact-cars','standout-vehicles') else 'hidden'
    return {'Collectible cards':'cards','Collectibles':'collect','Crime':'loot','Cars and travel':'cars','Stunts and races':'stunt','Activities':'fun','Shops and services':'shop','Clothing and shoe stores':'shop','Food and drink':'food','Landmarks':'build'}[g]
def clean(a):
    a=(a or '').strip()
    p=[]
    for s in [q.strip() for q in a.split(',')]:
        if s and s not in p: p.append(s)
    if len(p)>1 and p[0]=='Capri' : p=p[:1]
    return ', '.join(p[-2:])
lm=[(float(x['x']),float(x['y']),clean(x['area'])) for x in r if x['source']=='gtadb' and clean(x['area']) not in('','Leonida')]
def near(X,Y):
    b=min(lm,key=lambda l:(l[0]-X)**2+(l[1]-Y)**2); return b[2],math.hypot(b[0]-X,b[1]-Y)
cats=[];ci={};areas=[];ai={};rows=[];ids=set()
NM={'Two Pricks':''}
for x in r:
    if x['category']=='landmark-unnamed' or x['name']=='Unnamed building': continue
    X,Y=round(float(x['x'])),round(float(x['y']))
    c=x['category']
    if c in('landmark-named','landmark-real'): c='landmark';cn='Buildings'
    else: cn=x['categoryName']
    if c not in ci: ci[c]=len(cats);cats.append([c,cn,grp(x)])
    a=clean(x['area']) if x['source']!='gtavimap' else ''
    a=a or clean(x['near'])
    if not a or a=='Leonida':
        q,d=near(X,Y); a=q if d<1200 else 'Off the coast / remote, nearest: '+q
    if a not in ai: ai[a]=len(areas);areas.append(a)
    k=f"{c}:{X}:{Y}"
    while k in ids: k+='b'
    ids.add(k)
    n=x['name'].strip()
    # singular generic names
    n={'Doubloons':'Doubloon','Scoop Containers':'SCOOP Container','Scoop Crate':'SCOOP Crate','Book Swaps':'Book Swap','ATMs':'ATM','Electric chargers':'EV charger','Pool tables':'Pool table','Arcade machines':'Arcade machine','Basketball hoops':'Basketball hoop'}.get(n,n)
    note=x['note'].strip()
    rows.append([n,ci[c],X,Y,ai[a],note]+([k] if k.endswith('b') else []))
# towns: median centre of main areas, from landmark positions
T=collections.defaultdict(list)
for X,Y,a in lm:
    for s in {a,a.split(', ')[0],a.split(', ')[-1]}: T[s].append((X,Y))
skip={'SW 4th St','Cicada Ave','Peach Palm Dr','Vickery Dr','Route 1','Historic Route 628','Prison','Decor District','Goliath','Shoreline','Leonida',}
towns=[]
for s,p in T.items():
    if s in skip or len(p)<3 or ',' in s: continue
    xs=sorted(q[0] for q in p);ys=sorted(q[1] for q in p);m=len(p)//2
    towns.append([s,round(xs[m]),round(ys[m]),len(p)])
towns.sort(key=lambda t:-t[3])
json.dump({'groups':G,'cats':cats,'areas':areas,'towns':towns},open(''+ROOT+'/site/meta.json','w'),ensure_ascii=False,separators=(',',':'))
open(''+ROOT+'/site/places.json','w').write('[\n'+',\n'.join(json.dumps(q,ensure_ascii=False,separators=(',',':')) for q in rows)+'\n]')
print(len(rows),len(cats),len(areas)); print([t[0] for t in towns])
print([(c[1],c[2],sum(1 for q in rows if q[1]==i)) for i,c in enumerate(cats)])
print([ (q[0],q[5]) for q in rows if q[5]][:70])
print([q for q in rows if 'nearest' in areas[q[4]]][:5], sum('nearest' in areas[q[4]] for q in rows))
print(collections.Counter(q[0] for q in rows if cats[q[1]][0]=='landmark').most_common(30))
