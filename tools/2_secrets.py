import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json,re
S=ROOT+'/site/'
m=json.load(open(S+'meta.json'));P=json.load(open(S+'places.json'))
cid=[c[0] for c in m['cats']]
def find(rx,cat=None):
    return [p for p in P if re.search(rx,p[0]) and (cat is None or cid[p[1]]==cat)]
key=lambda p:p[6] if len(p)>6 else f"{cid[p[1]]}:{p[2]}:{p[3]}"
def add(name,x,y,area,note='',cat='easter-eggs'):
    if area not in m['areas']: m['areas'].append(area)
    p=[name,cid.index(cat),x,y,m['areas'].index(area),note]; P.append(p); return p
G=[]
# need: (how many, of what) when things must be found before the car on the list can be taken
def g(t,when,how,get,pins,route=0,need=None): G.append({'t':t,'w':when,'h':how,'r':get,'p':[key(q) for q in pins],'o':route,**({'n':need[0],'k':need[1]} if need else {})})
subs=sorted(find('LPL Substation'),key=lambda p:re.search(r'(\d\d)\.',p[0])[1]); assert len(subs)==12
tower=find('Badger R&D Tower','easter-eggs');react=find('Reactor 2')
g('Portal to 2002 Vice City','Finish between 7 PM and 6 AM',['Climb the Badger R&D tower in Key Lento. Pull the power lever upstairs, then press the button next to the TV.','Visit the 12 LPL substations in the order below and hit the marked switch at each one.','Go to Reactor 2 at the power station and pull the lever.','Do not fast travel, use auto-drive or switch character on the way, or the run resets. A helicopter is quickest.'],"Tommy Vercetti's shirt and a motorcycle",tower+subs+react,1)
g('UFO abduction','At night, best after 2 AM, Chapter 2 or later, on your own',['Drive the road north-west of the Starlet Motel and look for a stopped car with its lights flashing.','Follow the trail into the woods and help the woman under the light.','Go back for her car. No car there? Try another night. Guides give different hours: some saw it from midnight on.'],'The Truth Is Out There trophy, plus stat boosts later on',find('UFO Abduction'))
g('Skunk Ape','At night, from Chapter 1',["Find Kirk's flyer at Skeeter's in Hamlet and get in touch with him.",'Search the swamp around Cottonmouth Lake.','His last job unlocks in Chapter 2.'],'Cash, and a tranquiliser rifle on the last job',find('^Skunk Ape:'))
g('Giant crab','Any time',['Turn the power on at the fuse box in the research station.','Log in to the computer with the password CLEAVES and read the journal, then step away.','Follow the button prompts to throw the crab off.','Lab safe code: 0072. Boathouse safe code: 0212.'],'Crabshack VF5 SMG and cash',find('^Giant Crab'))
g('Ghost ship and the Cursed Knife','After 10 PM',['Bring a boat with scuba gear and a metal detector.','Start at the St. Lucia lighthouse, then read the journal in the ruin on the small island.','Sail east into the fog and dive to the wreck.'],'Cursed Knife',find('St. Lucia Lighthouse','waink-scans')+find('Ghost Ship|Cursed Knife'))
g('President Russo conspiracy','Chapter 3',['Talk to Jose Bermudez at the Friends of Freedom Memorial. He lives on the west side of Little Cuba: salmon-coloured house on NW 4th Avenue, stairs on the right.','Bunker on Sharktooth Island: the door code is 010317.','Inside, the paper on the desk says 2341 and the tape says 5297. Together they give the safe code: 2975.','Go on to the bunker near Big Pine. The hatch at Tola Bay opens with 085355. Save before you sit down in the chair.'],'Two rare guns, a tank and a Focus boost',find('^Presidential Bunkers'))
g('Code 7304 and the cabin','After Chapter 2',['Four sites each hide one digit: the Monument (4), Blanco Memorial (7), Big Entrance (3) and Tallaloko Amphitheater (0).','You also need photos of two emails: one in the underwater BURG facility, one at Poppers Convenience in Watson Bay.','Enter 7304 at the Evergreen Cabin on the west side of Lake Tallaloko.'],'Tallaloko Knife, jewellery worth over $60,000, and the Beast Chino on the driveway',find('Monument of Leonidan Supremacy|Blanco Memorial|Big Entrance|Tallaloko Amphitheater','waink-scans')+find('^Poppers'))
nest=add('Easter egg nest on the radio mast',-2550,-2335,'Bluegrass','Climb to the top platform')
g('The literal Easter egg','Any time',['Hop the fence at the Bluegrass radio mast and climb to the top. It takes about 6 or 7 minutes.','Pick up an egg from the nest and throw it as far as you can.','Bring a parachute: you can BASE jump down.'],'A short scene. It is also one step towards the Gentrifier Comet',[nest])
g('Marbelle Hotel','Best at night',['Explore the abandoned hotel in southern Crosstown. It is full of Silent Hill nods.','Guides disagree on what you get here, so check every room. There is a card on the top floor.'],'A luxury watch is listed here',find('Marbelle Hotel','easter-eggs')+find('Marbelle Hotel','luxury-watches'))
cap=find('Lawton Co. Paper Mill','waink-scans')
g('Mario and Luigi caps','Any time',['Go to the paper mill ruins and use the bong on the tarp.','Climb up and jump into the floating block.'],'Two caps, marked J and L',cap)
hy=add('Hyde Island manhunt',-2791,8816,'Lummox County','Reach it by boat')
g('Hyde Island manhunt','Reach it by boat',['Go ashore and you get darted, then wake up wearing an explosive collar.','Beat the Hunter and his dog Caesar.'],'Island Poacher rifle, a knife and cash',[hy])
pe=add('Pentagram warehouse',-6620,470,'Capri','Approximate position: north-west side of Tortoise Lake')
g('Capri pentagram','Bring a Molotov',['Find the abandoned warehouse north-west of Tortoise Lake.','Knock out the vagrant outside and carry him to the pentagram.','Burn what turns up.'],'No reward found so far',[pe])
kk=add('Killer Karen, Lake Bonner',48,3512,'Waning Sands','Approximate position: around the lake')
g('Killer Karen','After midnight',['Look for the four bodies around Lake Bonner. The last container needs the cut-off tool from Chapter 3.',"Use the side door of Karen's house and take the notebook."],'Loot and a dirt bike',[kk])
no=[p for p in find('^No Flusher Tags')]
g('Free Truffade Thrax','Any time',['Scan any 10 of the 15 No Flusher toilet tags in Vice Beach with the WAiNK app.','A message sends you to a lock-up off Portside Lane in Ocean Beach. The code is on the back of the note by the door: 8554013.','The laptop inside gives you an address: the house in the south of Starfish Island. The car stands there.'],"Andrew Node's Thrax, a free supercar",no+find("Andrew Node's Thrax"),need=(10,'No Flusher tags'))
g('Fast & Furious car','From the start',['Break into the villa garage on Vespucci Island.','Inside is the green Penumbra FF.'],'The car',find('Penumbra'))
yard=add('Construction site, free Pixel Elegy',-7040,-120,'Capri','Approximate position: by the start of the long pier, next to a white apartment block')
g('Free Pixel Elegy in Capri','Needs the cut-off tool from Chapter 3',['Go to the construction yard beside the Capri pier and find the yellow SCOOP container.','Use the excavator to push the toilet and pallet away from its doors.','Cut the doors open.'],'Annis Pixel Elegy',[yard])
sv=find('^Sunrise Premium Autos')
sun=add('Blue Banshee showroom',-1618,-1810,'Southside, Vice City','Sunrise Premium Autos')
g('Capital Offense','After you get the Key Cloner in Chapter 3',['Take the blue Banshee at Sunrise Premium Autos and drive it out through the showroom glass.','Only the blue one counts.'],'Hidden trophy',[sun])
sh=find('Spaceship House','waink-scans')
ver=find('^Vercetti Estate')
g('Vercetti Estate','Any time',["Tommy's old mansion from the 2002 game is on Starfish Island."],'Just a nod to Vice City',ver)
ov=find('^Ocean View Rooftop Bar')
g('Ocean View Hotel','Reported from Chapter 4',['Go up to the rooftop bar in Ocean Beach and have a cocktail.'],'In The Beginning trophy',ov)
for e in G: assert e['p'],e['t']
# more secrets from sources/finds/secrets.json. They go to the end, because links hold the number. Some of their pins are made by 3_vehicles.py, which checks them all
for e in json.load(open(ROOT+'/sources/finds/secrets.json'))['entries']: G.append({k:e[k] for k in 'twhrponkced' if k in e})
json.dump(m,open(S+'meta.json','w'),ensure_ascii=False,separators=(',',':'))
open(S+'places.json','w').write('[\n'+',\n'.join(json.dumps(q,ensure_ascii=False,separators=(',',':')) for q in P)+'\n]')
open(S+'guide.json','w').write('[\n'+',\n'.join(json.dumps(q,ensure_ascii=False) for q in G)+'\n]')
print(len(P),len(G),[len(e['p']) for e in G])
