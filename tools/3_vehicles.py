import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json,re,math,unicodedata,collections,csv
S=ROOT+'/site/';J=ROOT+'/sources/gtavimap/'
en=json.load(open(J+'en.json'));nm=lambda k:en.get('base.'+k+'.name','')
# name|speed|accel|handling|offroad rating|tracker|register
ST="""Truffade Thrax|8.7|8.6|7.5|286|A|100000
Andrew Node's Thrax|9.2|8.9|7.5|287|N|70000
Progen Emerus|8.3|8.3|8.4|210|A|59900
Black Widow Emerus|8.9|8.6|8.4|212|V|29900
Seaspray Emerus|8.9|8.6|8.4|213|A|59900
Honeycomb Emerus|8.9|8.6|8.4|213|A|59900
Royal Ruby Emerus|8.6|8.4||| N|29900
Purple Drank Emerus|8.5|8.4|8.8|157|N|29900
Pegassi Vitello|8.2|8.4|8.2|297|A|43750
Dante's Vitello|8.6|8.9|8.6|297|A|43750
Splattered Vitello|8.4|8.6|8.2|296|A|43750
Lipgloss Vitello|8.2|8.4|8.2|297|A|
Grotti Itali RSX|7.5|||| A|40650
Status RSX|8.7|8.7|7.0|270|A|40650
Dolce Vita RSX|8.6|8.7|7.0|270|S|40650
Granforma Zorrusso|7.5|7.8|7.1|301|A|87400
Tsunami Zorrusso|8.3|8.6|7.3|302|A|87400
Piccia Furia|7.8|8.2|7.3|239|A|66250
Dragon Gate Furia|8.5|8.6|7.3|239|S|
Pegassi Tempesta|7.6|7.8|6.9|284|A|38750
Raul's Tempesta|8.1||||?|11600
Mojito Tempesta|8.2||||A|38750
Gold Rush Tempesta|||||A|
Valiant Tempesta|7.6||||A|
'96 Pegassi Infernus|7.1||||A|34750
Gold Rope Infernus|8.3|8.0|6.6|240|A|34750
'95 Grotti Cheetah|6.6|5.9|6.5|350|A|32750
Nagasaki SFB 1000|7.1|8.1|8.1|121|V|
Principe Alvino V1|6.9|7.9|7.9|120|?|
Burnished Alvino|7.6|8.3|7.9||?|9000
Nagasaki Carbon RS|6.7|7.7|7.6|120|V|
Principe Lectro|6.4|7.4|7.5|117|?|
Emilio's Lectro|7.4||||?|
Dinka Double-T|6.3|7.9|7.4|120|N|
Principe Esskey|5.7|6.8|6.5||N|
Booty FCR 1000|5.9||||?|
Western Sovereign 107|4.9|5.8|5.8|183|?|
Western Nightblade|4.4|5.9|5.8|176|N|
Western Zombie Bobber|4.4|5.3|5.5||?|
Searing Zombie Bobber|5.6||||N|
LCC Avarus|3.6|4.7|4.8||?|
Monarch Avarus|4.9||||N|
Hellraiser Avarus|4.6||||N|
'72 Western Cliffhanger|4.9||||N|
Maibatsu Sanchez|3.9|5.9|5.2|715|N|
Maibatsu Manchez|3.9|5.8|5.2|711|N|
'72 Dinka Enduro|3.9|5.7|5.2|706|?|
Taci Ragno|2.6|3.6|3.6|84|N|
Nagasaki Nimbe|2.6|3.5|3.6|81|?|
Shift-E FAN-E|0.7|0.2|1.1|57|N|
Lowrider Boomazoom|0.2||||N|
Devil's Rope Gauntlet|8.3|8.3|6.4|169|N|8500
Bravado Gauntlet Hellfire|7.8|7.8|5.7|240|S|28400
DriveShaft Gauntlet|6.3||||N|
'69 Bravado Gauntlet Custom|5.4||||S|23750
Class Act Comet|8.5|8.4|6.1|296|A|34250
Pfister Comet S2|7.7|8.0|||A|31250
'88 Pfister Comet|6.1||||A|34250
Invetero Coquette D10|7.0|7.5|6.5|238|A|28150
Enforcer Coquette|7.2|7.6|6.5|238|A|
Invetero Coquette|6.1|6.8|5.5|272|S|24000
'64 Invetero Coquette|5.9|5.7|3.3||S|29150
Pfister Neon|7.1|7.4|5.9|357|A|24250
Ocelot Jugular|6.5|7.3|5.8|394|S|28550
Bloodless Jugular|7.4||||S|28550
Grotti Carbonizzare|6.3|7.1|6.0|236|A|28300
Coil Raiden|6.7|7.7|4.7|445|S|27750
Pfister Growler|5.5|6.3|6.8|279|S|29450
Bubblegum Growler|5.4|6.1|6.5|274|?|
Hornet Growler|||||S|
Vapid Dominator GT|6.3|6.8|5.7|283|S|10750
Declasse Vigero ZX Convertible|6.6|6.8|5.4|272|S|28750
Übermacht Cypher|6.5|7.2|4.9|369|S|23000
Albany V-STR|7.0|7.2|4.5|373|S|14750
Bravado Banshee|6.0|6.3|5.8|279|S|24500
Pegassi Toros|6.0|7.0|4.6|472|A|29900
Lustrous Toros|6.0||||A|29900
Charred Toros|6.8|7.9|||N|8950
Buckingham Windsor Drop|6.0|6.9|4.7|366|A|31650
Bourbon Windsor|7.3||||N|9500
Pfister Astron|5.3|6.5|5.1|352|S|15500
Pink Licorice Astron|5.3|6.5|5.1|353|?|
Benefactor Schafter V12|6.0|6.6|4.5|376|S|10650
Nightlight Schafter|7.3|7.6|||N|3650
'90 Annis Elegy|5.5|6.4|4.8|286|S|14250
Drifter Elegy|7.1||||S|14250
'19 Bravado Buffalo|5.5|6.4|4.7|358|S|11250
'07 Bravado Buffalo|5.2||||N|
Vapid Dominator ASP|5.7|6.2|4.6|337|S|11250
Schyster PMP 700|5.8|6.4|4.3|353|N|
Gallivanter Baller ST-D|5.3|6.4|4.2|441|S|27600
Gallivanter Baller|5.1||||S|10000
Buckingham Jubilee|5.4|6.1|4.4|440|A|34900
Princess Jubilee|5.1|6.0|4.1|663|A|
Diamond Jubilee|||||A|
Vapid Dominator|5.6|6.0|4.4|275|N|9900
Firebug Dominator|6.5||||N|2950
Emperor Sultan|4.9|6.1|4.4|352|N|5400
Obey Tailgater S|4.8|5.9|4.4|344|N|7650
Dinka Sugoi|5.0|5.8|4.3|317|S|11650
Fathom FR36|5.3|5.8|4.2|321|N|
Übermacht Rebla GTS|4.7|5.8|4.5|404|S|19150
Vapid Lowline|4.8|5.6|4.5|318|N|
Benefactor Schafter S|4.8|5.7|4.4|330|S|12150
'97 Maibatsu Penumbra FF|5.1|5.5|4.4|314|N|6750
Maibatsu Penumbra|5.3||||N|
Albany Cavalcade XL|4.7|5.8|4.2|409|S|28250
Narcos Cavalcade|4.7||||S|28250
Verdant Buccaneer|5.7|6.3|3.2|360|N|
Obey Animus|4.6|5.6|4.4|333|N|8650
Dinka Chavos XS|5.2|5.7|3.9|315|N|
Übermacht APOC|4.8|5.4|4.3|292|N|
Glitterbomb APOC|4.8|5.4|4.3|292|?|
'98 Karin Feroci|5.0|5.4|4.0|336|N|
'65 Vapid Dominator|5.1|5.6|3.7|343|N|
Benefactor Dubsta|4.7|5.5|3.9|398|S|20750
Freddie's Dubsta|6.5||||?|
Fatstaks Dubsta|6.2||||?|
Gilded Dubsta|4.7||||S|
'71 Declasse Parkland|4.8|5.5|3.7|329|N|
Ghosts Exposed Parkland|4.8||||N|
'77 BF Bandito|3.7|6.3|3.5|726|N|
'72 Declasse Picador|5.3|4.9|4.0|313|N|
'20 Declasse Impaler|4.5|5.3|4.0|313|N|
Vapid Aleutian|4.3|5.1|4.3|367|N|
Willard Transient|4.8|5.2|3.9|312|N|
Dundreary Landstalker XL|4.4|5.2|3.9|384|S|15500
'70 Vapid Ganado|4.7|5.3|3.6|330|N|
Karin Contender|4.5|5.5|3.4|631|D|29150
Vapid Stanier G2|4.5|4.7|4.2|294|N|3650
BF Greta|4.2|4.7|4.1|283|N|
Bravado Sojourn|4.5|4.8|3.9|279|N|
'90 Willard Lasso|4.7|4.9|3.7|291|S|13750
'93 Dundreary Arcturus|4.7|5.0|3.6|316|N|
'95 Declasse Impaler SZ|4.5|4.8|3.8|285|N|
Canis Mesa|4.4|5.4|3.2|623|N|
'98 Vapid Stanier|4.5|4.6|4.0|284|N|
'85 Dinka Blista|4.5|4.7|3.8|291|N|
She's All That Blista|4.5|4.7|3.8|291|?|
'72 Declasse Tulip|5.0|4.8|3.3|260|S|9400
Pink Gin Tulip|4.6||||N|
Mer-Can Outlaw|3.3|5.8|3.2|727|N|
Vapid Montagne|4.0|4.6|4.0|351|N|
Declasse Akane|4.3|5.0|3.5|296|N|
Vapid Reclaimer|4.0|5.3|3.2|613|S|10750
Vapid Caracara 4x4|4.2|5.1|3.3|611|S|18500
Smuggler Caracara|5.9||||N|5550
Truth & Justice Caracara|5.0||||N|5550
Bravado Bison|4.2|4.6|3.8|355|N|
Karin Vivanite|4.5|4.2|4.0|209|N|
'77 Imponte Phoenix|4.3|4.7|3.4|294|S|11900
Bloodbath Phoenix|6.2||||N|
Declasse Granger 3600LX|4.0|4.5|3.8|319|S|8150
Nagasaki Street Blazer|2.8|5.4|3.4|663|N|
Azalea Street Blazer|2.8|5.4|3.4|660|?|
Cotton Candy Devanity|4.5|4.6|3.2|293|S|21750
'59 Albany Devanity|4.4|4.5|3.2||S|21750
'95 Bravado Bison 900|4.3|4.8|3.2|319|N|
'85 Karin Futo|4.3|4.5|3.5|287|N|
Karin Asterope GZ|4.4|4.5|3.4|291|N|
Karin Allander|3.6|4.4|3.9|322|N|
Karin Intruder|5.5||||N|
Bravado Bison 1800|4.0|4.7|3.2|352|S|8250
'84 Declasse Bobcat XL|4.2|4.7|3.2|368|N|
'84 Karin Rebel|3.9|4.4|3.5|473|N|
Vapid Montagne Pickup|3.5|4.3|3.8|318|N|
Declasse Yosemite 1500|4.0|4.3|3.4|568|N|
Vapid Shifter|3.6|4.2|3.6|206|V|7250
Declasse Granger|3.6|4.0|3.7|289|?|6400
Vapid Sandking XL|3.6|4.3|3.4|312|S|14750
Vapid Sandking XT|3.6|4.3|3.0|311|S|21000
Cultivator Sandking|3.7||||N|6300
Bravado Bogan|4.2|4.1|3.3|253|N|
'81 Declasse Walton|3.8|3.8|3.6|274|N|
Fruit Outlet Walton|3.8||||N|
Gravekeeper Walton|4.6||||N|
Dinka Verus|2.8|4.6|3.3|620|N|3500
Albany Primo|4.0|4.1|3.0|266|N|
Bravado Bison 3800|3.5|4.1|3.3|315|S|13500
Vapid Montagne XL|3.8|3.7|3.5|282|N|3400
'92 Willard Grouse|4.1|3.8|3.1|214|N|1400
'98 Declasse Burrito|3.4|3.8|3.4|203|N|8000
'78 Declasse Tulip M-100|3.7|3.7|3.2|246|N|
Bravado Dorado|3.7|3.6|3.1|528|N|
Vapid Rumpo|3.2|3.7|3.1|203|N|
Vapid Speedo|3.4|3.6|3.1|230|S|6750
Vapid Shuttle|2.9|3.1|3.6|181|N|
HVY Wastelander|3.1|3.8|2.6|535|N|
'95 Annis Hellion|3.1|3.4|3.0|506|N|
'86 Declasse Rancher|3.1|3.1|3.1|481|N|
'82 Canis Crawler|2.7|3.0|3.3|475|N|
'85 Albany Emperor|3.3|3.0|2.7|191|N|5650
Mer-Can Blast|2.0|3.4|2.5|516|N|
Brute Boxville|2.6|2.7|2.7|189|N|
Cherry Popper Boxville|2.6||||N|
Bravado Swamp Blaster|1.7|2.9|2.1|459|N|
'78 Osprey Journey|2.4|1.8|2.5|114|N|
'83 Willard Moocher|2.5|1.4|2.8|124|S|
Pink Champagne Caddy|1.0|0.9|1.2|171|?|
'95 Willard Trotter|2.4||||S|
Benefactor Spritz|2.3||||S|
Emperor Vectre|5.6||||D|14750
Obey 8F Drafter|5.3||||S|18650
'32 Vapid Hustler|3.2|2.7|3.3||S|21900
'68 Classique Stallion|5.5||||S|10650
Emancipator Stallion|6.3||||N|
'56 Vapid Slamvan|3.2||||S|17500
'55 Declasse Bobcat 500|3.0||||S|14750
Vapid Marshall|3.3||||S|
Bravado Gresley XT|4.3||||S|14500
Canis Kamacho|3.7||||S|22250
Black Moth Kamacho|5.4||||N|6700
Gunrunner Kamacho|5.0||||N|
Benefactor XLS|||||S|16000
'61 Sirius Sungrazer|3.6||||S|15500
'82 Imponte Ruiner|4.5||||N|6400
'85 Übermacht Sentinel|4.7||||N|
Ascot Paragon|6.2||||A|31400
Queen Bee Paragon|6.2||||A|31400
Benefactor Schutzen|6.7|7.1|5.9||A|31750
'65 Dundreary Chino|3.9|4.2|3.3||S|17750
Cherry Bomb Chino|6.0||||N|
'74 Declasse Vamos|4.4||||N|
'65 Albany Buccaneer|4.2|4.1|3.2||N|9400
'67 Declasse Yosemite|3.7||||N|
'77 Albany Manana|3.7||||N|
Teniente Manana|4.8||||N|
'80 Declasse Impaler|4.1|4.0|3.4||N|3500
'85 Schyster Woodland|3.8||||N|
'73 BF Injection|5.0||||N|
'70 Vapid Reclaimer|2.6||||N|
Battler Picador|||||?|
'79 Bravado Youga XL|3.2|3.1|||N|10650
'74 Bravado Youga|3.0||||N|
DriveShaft Youga|4.1||||N|
Declasse Ambulance|3.0||||N|
Bravado Aphid|2.1||||N|
'92 Mammoth Patriot|2.5||||M|
Hauners APC|1.6||||M|
Hauners Rhino Tank|0.8||||M|
Bottcher Buzzard|||||M|
MTL CR5013|0.3||||N|
Pop Art Cypher|||||?|
Cheetah 1010|7.7||||N|"""
def n(s): return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFD',s.replace('Ü','U').replace("’","'")).encode('ascii','ignore').decode().lower().replace("'",'')).strip()
stats={}
for l in ST.split('\n'):
    a=[q.strip() for q in l.split('|')]; a+=['']*(7-len(a))
    f=lambda q:float(q) if q else None
    stats[n(a[0])]=[f(a[1]),f(a[2]),f(a[3]),f(a[4]),a[5] or '?',int(a[6]) if a[6] else None]
C={'sedan':'Sedans','classic':'Classics','sport_classic':'Sports cars','muscle':'Muscle cars','pickup':'Pickups','off_road':'Off-road','compact':'Coupes & compacts','coupe':'Coupes & compacts','convertible':'Coupes & compacts','sport':'Sports cars','suv':'SUVs','luxury':'Luxury','electric':'Electric','hyper':'Supercars','super':'Supercars','custom':'Classics'}
D={'motorbikes':'Motorbikes','vans':'Vans','trucks':'Trucks & buses','bus':'Trucks & buses','utility':'Work vehicles','industrial':'Work vehicles','law':'Police & military','boats':'Boats','planes':'Planes','bicycles':'Bicycles & scooters','helicopters':'Helicopters','quadbikes':'Quad bikes','other':'Pickups'}
def cls(g):
    g=g.replace('native_vehicle_','')
    return C.get(g[5:]) if g.startswith('cars_') else D.get(g)
OV={'Taci Ragno':'Bicycles & scooters','Nagasaki Nimbe':'Bicycles & scooters'}
FIX={'schafter':'Sedans',"rsx":'Supercars','fcr 1000':'Motorbikes','l35p':'Boats','cb69':'Boats','baller std':'SUVs','boomazoom':'Bicycles & scooters','bmx':'Bicycles & scooters','cheetah':'Supercars','slamvan':'Muscle cars','squalo':'Boats','comet retro':'Sports cars','mud club rentals':'Quad bikes','stockyard speedshop rentals':'Sports cars'}
raw=collections.defaultdict(list);kind={};stand=set()
FN=['native-vehicle-spawns','native-additional-vehicle-spawns','native-vehicle-locations','native-vehicle-variants','native-vehicle-scene-models','native-excavator-spawns']
for f in FN:
    for c in json.load(open(J+f+'.json')):
        name=nm(c['key'])
        if not name or 'trailers' in c['group'] or 'drones' in c['group'] or name.startswith('Inflatable') or 'DZY' in name: continue
        if c['group']=='native_vehicle_unique': stand.add(name)
        else: kind[name]=OV.get(name) or cls(c['group'])
        raw[name]+=[(m['x'],m['y']) for m in c['markers']]
for f,k in (('native-safes-vehicles','native_vehicle_spawns'),('native-story-standout-vehicles','standout_vehicles')):
    for c in json.load(open(J+f+'.json')):
        if c['key']!=k: continue
        for m in c['markers']:
            name=nm(m['key'])
            if name in('','Standout Vehicle'): continue
            if name in kind: raw[name].append((m['x'],m['y']));continue
            stand.add(name);raw[name].append((m['x'],m['y']))
wish=collections.defaultdict(set)
for c in json.load(open(J+'native-contact-vehicles.json')):
    for m in c['markers']:
        name=nm(m['key']); name={"Annis Hellion":"'95 Annis Hellion"}.get(name,name)
        if name in kind: raw[name].append((m['x'],m['y']));wish[name].add((round(m['x']),round(m['y']),c['key'][:5]))
        else: kind[name]='Off-road';raw[name].append((m['x'],m['y']));wish[name].add((round(m['x']),round(m['y']),c['key'][:5]))
# what was found later: sources/finds/ (one-offs, ratings and trackers, faster cars, places). Each file says where it comes from
J2=lambda f:json.load(open(ROOT+'/sources/finds/'+f+'.json'))
ONES,RATE=J2('standouts'),J2('ratings')['cars'];NEWC={q['name']:q for q in ONES['cars']};MOVED=ONES['moved'];assert not set(NEWC)&(set(raw)|set(kind))
P0=json.load(open(S+'places.json'));m0=json.load(open(S+'meta.json'));ci={c[0]:i for i,c in enumerate(m0['cats'])}
for p in P0:   # standouts only in the earlier dataset
    if p[1]==ci['standout-vehicles'] and n(p[0]) not in {n(q) for q in raw}: raw[p[0]].append((p[2],p[3]));stand.add(p[0])
tw={t[0]:t for t in m0['towns']}
APX={'Black Widow Emerus':('Port Vice City',160,120),'Splattered Vitello':('Capri',-60,430),'Status RSX':('Gellhorn International Raceway',0,0),'Tsunami Zorrusso':('Peacock Bay',80,-80),'Valiant Tempesta':('Washington Beach',0,-350),'Gold Rope Infernus':('Ambrosia',0,350),'Enforcer Coquette':('Capri',0,0),'Class Act Comet':('Starfish Island',-120,-120)}
for k,(t,dx,dy) in APX.items():
    raw[k].append((tw[t][1]+dx,tw[t][2]+dy));stand.add(k)
for k,q in ONES['second'].items(): assert k in raw,k;raw[k].append(tuple(q))
for k,q in NEWC.items():
    raw[k]=([(q['x'],q['y'])] if q['x'] is not None else [])+[(x,y) for x,y,_ in q.get('more',[])];stand.add(k)
last={}
for k,v in kind.items():
    for t in n(k).split()[1:]:
        if len(t)>2 and not t.isdigit(): last.setdefault(t,(k,v))
base=lambda s:next((last[t] for t in reversed(n(s).split()) if t in last),None)
src=open(ROOT+'/tools/1_places.py').read()
r=list(csv.DictReader(open(ROOT+'/sources/places.csv')))
exec(src[src.index('def clean'):src.index('cats=[]')])
areas=[];ai={};models=[];pts=[]
grid=collections.defaultdict(list)
for l in lm: grid[(int(l[0]//600),int(l[1]//600))].append(l)
def nr(X,Y):
    c=[l for i in(-1,0,1) for j in(-1,0,1) for l in grid[(int(X//600)+i,int(Y//600)+j)]]
    return near2(c,X,Y) if c else near(X,Y)
def near2(c,X,Y):
    b=min(c,key=lambda l:(l[0]-X)**2+(l[1]-Y)**2);return b[2],math.hypot(b[0]-X,b[1]-Y)
miss=[]
raw.pop('Standout Vehicle',None);stand.discard('Standout Vehicle')
for name in sorted(raw):
    s=1 if name in stand else 0;k=kind.get(name);est=0;st=stats.get(n(name))
    if s:
        k=next((v for t,v in FIX.items() if t in n(name)),None);b=base(name)
        k=NEWC[name]['class'] if name in NEWC else k or (b and b[1])
        if k is None: miss.append(name);k='Other'
        if name in NEWC: st=NEWC[name]['stats']
        elif (st is None or st[0] is None) and b and stats.get(n(b[0])):
            q=stats[n(b[0])];st=[q[0],q[1],q[2],q[3],st[4] if st else '?',st[5] if st else None];est=1
    st=st or [None,None,None,None,'?',None]
    if st[4]=='D': st=st[:4]+['V']+st[5:]
    st=list(st);q=RATE.get(name,{})        # fills what is empty. The own ratings of a one-off replace those of its regular version
    if est and q.get('own'): st[:4]=q['own'];est=0
    for i,t in enumerate(('speed','acceleration','handling','offroad','tracker','register')):
        if st[i] in (None,'?') and t in q: st[i]=q[t]
    if k is None: print('none class',name);k='Other'
    got=[]
    for X,Y in raw[name]:
        if any(abs(X-a)<4 and abs(Y-b)<4 for a,b in got): continue
        got.append((X,Y))
    mi=len(models);models.append([name,k]+st+[s,est])
    for X,Y in got:
        a,dd=nr(X,Y); a=a if dd<1200 else 'Off the coast, nearest: '+a
        if a not in ai: ai[a]=len(areas);areas.append(a)
        w=next((q[2] for q in wish.get(name,()) if abs(q[0]-X)<3 and abs(q[1]-Y)<3),None)
        pt=[mi,round(X),round(Y),ai[a]]+([{'randy':1,'moses':2}[w]] if w else [3] if NEWC.get(name,{}).get('approx') else [])
        if name in MOVED:                  # the exact place is known now. The old one stays as the key, or people lose their ticks
            X1,Y1=MOVED[name];a,dd=nr(X1,Y1);assert dd<1200
            if a not in ai: ai[a]=len(areas);areas.append(a)
            pt=[mi,X1,Y1,ai[a],0,f'{pt[1]}:{pt[2]}']
        pts.append(pt)
print('unclassed',miss);print(len(models),len(pts),collections.Counter(m[1] for m in models));print(collections.Counter(m[6] for m in models))
un=[k for k in stats if k not in {n(q[0]) for q in models}];print('stats unused',un)
print('no speed',[m[0] for m in models if m[2] is None and m[1] not in('Boats','Planes','Helicopters','Work vehicles','Trucks & buses','Bicycles & scooters')])
open(S+'vehicle-models.json','w').write('[\n'+',\n'.join(json.dumps(q,ensure_ascii=False,separators=(',',':')) for q in models)+'\n]')
open(S+'vehicles.json','w').write('{"areas":'+json.dumps(areas,ensure_ascii=False)+',"pts":[\n'+',\n'.join(json.dumps(q,separators=(',',':')) for q in pts)+'\n]}')
# ---- extra hidden things
def cat(key,name,g):
    if key in ci: return ci[key]
    m0['cats'].append([key,name,g]);ci[key]=len(m0['cats'])-1;return ci[key]
def put(name,c,X,Y,note=''):
    a,dd=nr(X,Y);a=a if dd<1200 else 'Off the coast / remote, nearest: '+a
    if a not in m0['areas']: m0['areas'].append(a)
    P0.append([name,c,round(X),round(Y),m0['areas'].index(a),note])
old=[(p[2],p[3]) for p in P0 if p[1]==ci['unique-weapons']]
def load(f): return json.load(open(J+f+'.json'))
for m in load('native-unique-weapons')[0]['markers']:
    if any(math.hypot(a-m['x'],b-m['y'])<40 for a,b in old): continue
    put(nm(m['key']) or 'Unique weapon',ci['unique-weapons'],m['x'],m['y'])
c=cat('bottles','Messages in bottles','hidden')
for m in load('native-messages-in-bottles')[0]['markers']: put(nm(m['key']),c,m['x'],m['y'])
for q in load('native-catalog-locations'):
    if q['key']=='kirk_effigy':
        c=cat('effigies',"Kirk's effigies",'hidden')
        for m in q['markers']: put("Kirk's "+nm(m['key']),c,m['x'],m['y'])
    if q['key']=='native_wyman_cars':
        c=cat('wyman',"Wyman's car parts",'cars')
        for m in q['markers']: put(nm(m['key']),c,m['x'],m['y'])
c=cat('keypads','Keypad doors with codes','hidden')
for m in load('native-keypad-doors')[0]['markers']:
    if m.get('doorCode'): put(nm(m['key']) or 'Keypad door',c,m['x'],m['y'],'Code '+m['doorCode'])
for q in load('native-yellow-loot-boxes'):
    b='loot' in q['key'];c=cat('loot-boxes' if b else 'payphones','Yellow loot boxes' if b else 'Yellow payphones','collect')
    for m in q['markers']: put('Yellow loot box' if b else 'Yellow payphone',c,m['x'],m['y'])
F=J2('pins')
for k,t,g in F['types']: cat(k,t,g)
for t,name,X,Y,note,_ in F['pins']:
    if t!='stash': put(name,ci[t],X,Y,note)      # the stashes go to money.json, see 9_money.py
KEYS=[(q[6] if len(q)>6 else f'{m0["cats"][q[1]][0]}:{q[2]}:{q[3]}') for q in P0]
two=[k for k,c in collections.Counter(KEYS).items() if c>1];assert len(two)<=3,two
G=json.load(open(S+'guide.json'));bad=[(g['t'],k) for g in G for k in g['p']+([g['e']] if 'e' in g else []) if k not in KEYS];assert not bad,bad
# ---- extra.json: what the page shows about single cars, loaded after the first screen. ones: name -> what is known (s set, t where, n needs, c code, ed edition, x can be missed, g its secret), tuned: faster with parts, needs: what finding things gives
ones={k:{'s':v} for k,v in ONES['sets'].items()}
for k,q in NEWC.items(): ones[k]={'s':q['set'],'t':q['note'],**{a:q[b] for a,b in (('c','code'),('n','needs'),('sp','spoiler'),('ed','edition')) if b in q},**({'m':[[x,y,t] for x,y,t in q['more']]} if 'more' in q else {})}
for k,q in ONES['how'].items(): ones[k]|={'t':q['note'],'n':q['needs']}      # one-offs we had, with what guides say about getting them
for q in ONES['cars']:
    if q.get('miss'): ones[q['name']]['x']=1      # guides say it can be missed for good
LED={"Vanessa's Growler":"Vanessa's laptop and the pink Growler","Nancy's Crawler":'The voice on the cell tower','Beast Chino':'Code 7304 and the cabin','Circles of Hell Youga':'Circles of Hell','Pixel Elegy':'Free Pixel Elegy in Capri'}   # one-offs with a secret of their own
for k,t in LED.items(): assert t in [g['t'] for g in G];ones[k]['g']=t
T=J2('tuned');need=[]
for q in J2('needs')['needs']:
    l=q.get('p') or [k for k in KEYS if k.startswith(q['cat']+':')];assert len(l)>=q['n'] and set(l)<=set(KEYS),q;need.append({k:q[k] for k in ('id','c','k','n','cat','p','d') if k in q})
json.dump({'ones':ones,'kit':T['kit'],'tuned':[[c.get('show') or c['name'],c['from'],c['to'],c['way'],c['price'],c['handling'],c['sure'],c.get('with','')] for c in T['cars']],'needs':need},open(S+'extra.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(m0,open(S+'meta.json','w'),ensure_ascii=False,separators=(',',':'))
open(S+'places.json','w').write('[\n'+',\n'.join(json.dumps(q,ensure_ascii=False,separators=(',',':')) for q in P0)+'\n]')
print('places',len(P0))
