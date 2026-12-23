"""Give pins and vehicles a photo and a finder's note. Run after 3_vehicles.py. Writes site/photos.json and site/p/.
python3 tools/4_photos.py <Leonida-Map>/public/screenshots <gtadb.org>/map/photos/6 <sharpened photos from tools/sharpen.py>        Needs: pip install pillow
Pictures that are there already stay as they are; add --all to draw every one again.
sources/photo-review.json: what people saw when they looked at every picture: star, weak, drop, wrong (not that vehicle), game, adult. drop, wrong and adult are never used.
Notes and which photo belongs where: Open GTA 6 Map (CC BY 4.0) and GTADB (CC BY 4.0). The pictures show game footage of Rockstar Games.
photos.json: pins {key: [file, note, near?]}, models {name: [file, kind, other?]}, spots {vehicle key: [file, note]}, marks [[x, y, name, file]]
near: the photo shows this building next to the pin. kind: 0 the vehicle, 1 its regular version (other: no, a one-off with this name), 2 a customised one."""
import collections, json, math, os, re, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageStat
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHOTS, BUILD, SHARP = [a for a in sys.argv[1:] if a != '--all'][:3]; OUT = ROOT + '/site/p/'
load = lambda f: json.load(open(ROOT + '/' + f))
def norm(s):
    s = unicodedata.normalize('NFD', s.replace('Ü', 'U')).encode('ascii', 'ignore').decode().lower().replace("'", '').replace('.', '')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
C = [dict(id=i, type=t, name=n, x=x * 32 - 16384, y=16384 - y * 32, note=d, shot=s) for i, t, n, x, y, d, s in load('sources/openmap/locations.json')]
P, META, V, VP = load('site/places.json'), load('site/meta.json'), load('site/vehicle-models.json'), load('site/vehicles.json')
# later finds (sources/finds/) name their own photo
FOUND = {f'{t}:{x}:{y}': f for t, _, x, y, _, f in load('sources/finds/pins.json')['pins']}; NEWC = load('sources/finds/standouts.json')['cars']; ONES = {q['name']: q.get('photo') for q in NEWC}; BASE = {q['name']: q['base'] for q in NEWC}
CARD = {'jack-of-hearts': 'Jack Of Hearts', 'nine1nine': 'Nine1nine', 'delights': 'Delights', 'hooker': 'Americas Next Top Hooker', 'ratface': 'Legends Of Ratface', 'eduni': 'Ed Comics', 'amhero': 'Right Wing', 'bywrestling': 'Backyard Wrestling', 'clubfutbol': 'Vice City Club De Futbol', 'flamingos': 'Vice City Flamingos', 'manatees': 'Vice City Manatees', 'narcos': 'Vice City Narcos', 'penetrators': 'Liberty City Penetrators', 'swingers': 'Liberty City Swingers', 'wrath': 'Liberty City Wrath', 'corkers': 'Los Santos Corkers', 'panic': 'Los Santos Panic', 'pounders': 'Los Santos Pounders'}
CLOTHES, VEH = ['Clothes shop', 'Clothing Pickups'], {'Standout vehicle', 'Vehicle request', 'Vehicle spawn', 'Wyman Car'}
TYPES = {'cards-' + k: [v + ' card', 'Collectible card'] for k, v in CARD.items()} | {
    'loot-boxes': ['Yellow Loot Box'], 'random-events': ['Random event'], 'bus-stops': ['Bus stop'], 'safes': ['Safe'], 'meteorites': ['Meteorite'], 'scoop-containers': ['Scoop Container'], 'atms': ['ATM'], 'under-the-bridge': ['Under the bridge'],
    'bars-clubs': ['Bar', 'Nightclub'], 'unique-weapons': ['Unique Weapon', 'Weapon pickup'], 'stunt-jumps': ['Stunt jump'], 'towable-atms': ['Towable ATM'], 'ev-chargers': ['EV charger'], 'cocaine-flamingos': ['Cocaine Flamingo'], 'street-food': ['Street food'], 'ahol-street-art': ['Ahol Street Art'],
    'waink-scans': ['WAiNK curiosity', 'WAiNK landmark', 'WAiNK sculpture', 'Waink Noflusher'], 'cafes': ['Café and takeout', 'Food and drink'], 'basketball': ['Basketball hoop'], 'doubloons': ['Doubloon', 'Treasure'], 'reading': ['Magazine'], 'convenience-stores': ['Convenience store'], 'standout-vehicles': sorted(VEH), 'gas-stations': ['Gas station'],
    'drone-races': ['Drone race'], 'knife-flights': ['Knife flight'], 'easter-eggs': ['Vice City Portal', 'Easter Egg'], 'pool': ['Pool'], 'fishing': ['Fishing spot'], 'underwater': ['Underwater discovery', 'Treasure', 'Shipwreck'], 'races': ['Race'], 'arcade': ['Arcade'], 'style-magazines': ["Jason's Magazine Style", "Lucia's Magazine Style"],
    'illegal-operations': ['Gang operation'], 'criminal-compounds': ['Gang operation'], 'base-jumps': ['BASE jump', 'Parachuting'], 'gun-stores': ['Ammu-Nation'], 'train-stations': ['Station'], 'fast-food': ['Food and drink'], 'banks': ['Bank'], 'pawn-shops': ["Smash 'n' Grab"], 'jewelry-stores': ["Smash 'n' Grab"], 'garages': ['Garage'], 'pay-n-spray': ["Pay 'n' Spray"],
    'electronics': ['Electronics'], 'barbers': ['Hair salon'], 'footwear': ['Shoe shop'], 'tattoo-magazines': ['Magazine Tattoo'], 'contact-cars': ['Vehicle request', 'Wyman Car', 'Standout vehicle'], 'wyman': ['Wyman Car'], 'shooting-ranges': ['Shooting range'], 'liquor-stores': ['Liquor store'], 'mod-shops': ['Mod shop'], 'race-challenges': ['Race'], 'luxury-watches': ['Luxury Watch'],
    'meditations': ['Meditation spot'], 'tattoos': ['Tattoo parlour'], 'airports': ['Airport', 'Helipad'], 'gyms': ['Gym'], 'contacts': ['Fence'], 'marinas': ['Marina'], 'public-services': ['Police station', 'Hospital', 'Fire station'], 'book-swaps': ['Book swap'], 'playlists': ['Unique playlist'], 'kenton-treasures': ['Treasure'], 'payday-loans': ['Payday loan'], 'car-washes': ['Car wash'],
    'bottles': ['Message in a bottle'], 'murals': ['1010 mural'], 'safehouses': ['Safehouse'], 'mini-golf': ['Mini golf'], 'ferry-terminals': ['Ferry'], 'sights': ['Landmark', 'WAiNK landmark'], 'casual-street': CLOTHES, 'sportswear': CLOTHES, 'formal': CLOTHES, 'souvenir-swimwear': CLOTHES, 'thrift': CLOTHES, 'golf': ['Golf course', 'Golf'], 'keypads': ['Easter Egg', 'Yellow Loot Box']}
WIDE = {'airports': 300, 'marinas': 150, 'golf': 300, 'base-jumps': 60, 'criminal-compounds': 90, 'illegal-operations': 90, 'casual-street': 90, 'sportswear': 90, 'formal': 90, 'souvenir-swimwear': 90, 'thrift': 90, 'footwear': 90, 'train-stations': 80, 'drone-races': 60, 'race-challenges': 60, 'races': 80, 'fishing': 60, 'unique-weapons': 60, 'underwater': 60}
grid = collections.defaultdict(list)
for c in C: grid[int(c['x'] // 100), int(c['y'] // 100)].append(c)
def around(x, y, r):
    k = int(r // 100) + 1; out = []
    for a in range(-k, k + 1):
        for b in range(-k, k + 1):
            for c in grid[int(x // 100) + a, int(y // 100) + b]:
                d = math.hypot(c['x'] - x, c['y'] - y)
                if d <= r: out.append((d, c))
    return sorted(out, key=lambda q: q[0])
GENERIC = re.compile(r'^(located here (is|are)|at this location|here you|you can find|this is|a? ?(bus stop|convenience store|gas station)|found in |set: )', re.I)
def note(c, title=''):
    t = re.sub(r'\s+', ' ', c['note']).strip(' .;') .strip()
    t = re.sub(r'^Set: [^;]+; ?', '', t); t = re.sub(r'\bA member\b', 'Someone', t); t = re.sub(r'\.\s*;', '.', re.sub(r'^[^\w"]+', '', t))
    if len(t) < 14 or norm(t) in (norm(c['name']), norm(title)): return ''
    if len(t) > 260: t = t[:260].rsplit(' ', 1)[0] + '…'
    return t if t[-1] in '.!?…' else t + '.'
os.makedirs(OUT, exist_ok=True); used = {}; stat = {}
REV = load('sources/photo-review.json') if os.path.exists(ROOT + '/sources/photo-review.json') else {}; STAR = set(REV.get('star', [])); WEAK = set(REV.get('weak', [])); NO = set(REV.get('drop', []) + REV.get('adult', [])); WRONG = set(REV.get('wrong', []))
out_name = lambda s: s.rsplit('.', 1)[0].replace('gta6-', 'g-') + '.webp'
usable = lambda c: bool(c['shot']) and out_name(c['shot']) not in NO
def keep(src, name, side): used[name] = (src, side); return name       # written at the end, on all processors
def write(job):
    name, (src, side) = job; big = f'{SHARP}/{name}'; im = Image.open(big if os.path.exists(big) else src).convert('RGB')
    box = im.convert('L').point(lambda v: 255 if v > 14 else 0).getbbox()          # cut off black borders
    if box and (box[2] - box[0]) * (box[3] - box[1]) > im.width * im.height * .4: im = im.crop(box)
    im.thumbnail((side, side), Image.LANCZOS); m = ImageStat.Stat(im.convert('L')).mean[0]
    if m < 74: g = max(.62, math.log(.29) / math.log(max(m, 8) / 255) ); im = im.point([round(255 * (i / 255) ** g) for i in range(256)] * 3)   # lift dark ones a little
    im.save(OUT + name, quality=64, method=6)
def shot(c, side=960): return keep(f"{SHOTS}/{c['shot']}", out_name(c['shot']), side)
def clear(name):   # how clear a picture is: studio shots first, dark ones last
    im = Image.open(f"{SHOTS}/{name}"); tall = im.height > im.width; im = im.convert('RGB').resize((64, 36)); m = ImageStat.Stat(im); s = m.mean; e = [im.getpixel(p) for p in ((1, 1), (62, 1), (1, 34), (62, 34))]
    studio = all(min(p) > 120 and max(p) - min(p) < 50 for p in e) and max(map(sum, e)) - min(map(sum, e)) < 160
    b = sum(s) / 3; return 100 if studio else min(b, 110) / 2 + min(m.stddev[0], 60) / 4 - (30 if b < 45 else 0) - (15 if tall else 0) + (22 if out_name(name) in STAR else -18 if out_name(name) in WEAK else 0)
def look(c): return stat[c['shot']]
# ---- buildings with an in-game photo
B = []
for k, v in load('sources/openmap/gtadb-landmarks.json').items():
    f = f'{BUILD}/{k},ig.jpg'
    if v[1] and os.path.exists(f):
        # Only full-size pictures made after the game came out (19 November 2026). GTADB also holds pictures from trailers and
        # from leaked development footage (tags l1 to l8). NEVER use those.
        if v[8][1] >= 1795046400 and len(v[2]) == 2 and v[2][0] >= 1900 and v[2][1] >= 1000 and f'b-{k}.webp' not in NO | WRONG: B.append((v[1][0], v[1][1], v[0].split(',')[0].strip(' "').replace('?', ''), k, f, v[6]))
bgrid = collections.defaultdict(list)
for b in B: bgrid[int(b[0] // 200), int(b[1] // 200)].append(b)
def building(x, y, r):
    q = [(math.hypot(b[0] - x, b[1] - y), b) for a in (-1, 0, 1) for c in (-1, 0, 1) for b in bgrid[int(x // 200) + a, int(y // 200) + c]]
    q = [z for z in q if z[0] <= r]; return min(q, key=lambda z: z[0]) if q else None
# ---- pins
CLOSE = {'gta6-card-americas-next-top-hooker-029.webp'}
def place_shot(c, cat):   # dancer cards: only pictures of the place, not close-ups of the card
    if cat not in ('cards-jack-of-hearts', 'cards-nine1nine', 'cards-delights', 'cards-hooker'): return True
    w, h = Image.open(f"{SHOTS}/{c['shot']}").size
    return w / h > 1.5 and c['shot'] not in CLOSE
# looked at by hand: the row of the open map that belongs to this pin, and what to say
HAND = {'unique-weapons:-2610:1391': ('gta6-weapon-spawn-050.webp', 'In the safe. The door and the safe both need a code: 789987 for the door, 031462 for the safe. Both come from an open player map, we could not check them.'),
        'unique-weapons:-2623:1371': ('gta6-weapon-spawn-020.webp', 'In the cage inside the warehouse. A stack of boxes blocks it: move them with the forklift.'),
        'easter-eggs:-2550:-2335': (None, 'Climb the mast to the top platform and throw an egg from the nest. A short scene follows.')}
pins = {}; own = collections.Counter(); tot = collections.Counter()
for p in P:
    cat = META['cats'][p[1]][0]; key = p[6] if len(p) > 6 and p[6] else f'{cat}:{p[2]}:{p[3]}'; tot[cat] += 1; f = n = ''; near = 0
    if cat == 'landmark' or META['cats'][p[1]][2] == 'build':
        b = building(p[2], p[3], 12)
        if b: f = keep(b[1][4], 'b-' + b[1][3] + '.webp', 1280)
    if not f and key in FOUND:
        if FOUND[key] and out_name(FOUND[key]) not in NO | WRONG: f = keep(f"{SHOTS}/{FOUND[key]}", out_name(FOUND[key]), 960)
    elif not f and cat in TYPES:
        q = [c for d, c in around(p[2], p[3], WIDE.get(cat, 40)) if c['type'] in TYPES[cat]]
        if cat.startswith('cards-'): who = set(norm(p[0]).split()); q.sort(key=lambda c: -len(who & set(norm(c['name']).split())))
        if q:
            n = next((t for t in (note(c, p[0]) for c in q[:1]) if t), ''); s = next((c for c in q[:3] if usable(c) and out_name(c['shot']) not in WRONG and place_shot(c, cat)), None)
            if s: f = shot(s)
    if key in HAND: h, n = HAND[key]; f = keep(f'{SHOTS}/{h}', out_name(h), 960) if h else f
    if f: own[cat] += 1
    else:
        b = building(p[2], p[3], 70)
        if b and b[1][2] and 'nnamed' not in b[1][2]: f = keep(b[1][4], 'b-' + b[1][3] + '.webp', 1280); near = b[1][2]
    if f or n: pins[key] = [f, n] + ([near] if near else [])
print('pins', len(P), 'own photo', sum(own.values()), 'photo of the building next to it', sum(len(v) > 2 for v in pins.values()), 'notes', sum(bool(v[1]) for v in pins.values()))
print('few photos:', {k: f'{own[k]}/{v}' for k, v in tot.items() if own[k] < v * .5})
# ---- vehicles
cars = [c for c in C if c['type'] in VEH and usable(c)]
for c in cars: c['w'] = set(norm(re.sub(r'\bS(c?)hyster', 'Schyster', c['name'])).split())
pool = ProcessPoolExecutor(); names = sorted({c['shot'] for c in cars}); stat.update(zip(names, pool.map(clear, names, chunksize=20)))
BAD = {("'74 Declasse Vamos", 'gta6-vehicle-request-001.webp'), ('Del Perro Scorcher', 'gta6-vehicle-spawn-489.webp')}   # looked at: the vehicle is not in the picture
YEAR = re.compile(r'^\d\d$'); models = {}; MAKES = {norm(v[0]).split()[1 if YEAR.match(norm(v[0]).split()[0]) else 0] for v in V if len(norm(v[0]).split()) > 1}
SKIP = {'the', 'of', 'a', 'and', 'in', 'on', 'custom', 'moses', 'randy', 'request', 'car', 'van', 'truck', 'motorcycle', 'bike', 'boat'}
at = collections.defaultdict(list)
for q in VP['pts']: at[q[0]].append(q)
regular = {norm(v[0]): v[0] for v in V if not v[8]}
for i, v in enumerate(V):
    if v[0] in ONES:                     # looked at one by one: its own photo or none
        if ONES[v[0]] and out_name(ONES[v[0]]) not in NO | WRONG: models[v[0]] = [keep(f"{SHOTS}/{ONES[v[0]]}", out_name(ONES[v[0]]), 1280), 0]
        continue
    w = set(norm(v[0]).split()); yr = {t for t in w if YEAR.match(t)}; core = w - yr; best = None
    for c in cars:
        if (v[0], c['shot']) in BAD or out_name(c['shot']) in WRONG: continue
        if not core <= c['w']: continue
        extra = c['w'] - w - SKIP; cy = {t for t in c['w'] if YEAR.match(t)}
        if yr and cy and yr != cy: continue
        s = -len(extra) * 34 - (12 if yr and not cy else 0) - (20 if not yr and cy else 0) + look(c)
        if best is None or s > best[0]: best = (s, c, 2 if extra - {'red', 'blue', 'black', 'white', 'green', 'purple', 'orange', 'yellow', 'pink', 'gold', 'silver'} and not v[8] else 0)
    if v[8] and best is None:            # a one-off: what the community saw parked at its spot
        for q in at[i]:
            for d, c in around(q[1], q[2], 45):
                if c in cars and (c['w'] & core) - MAKES: best = (0, c, 0); break
    if best: models[v[0]] = [shot(best[1], 1280), best[2]]
SPECIAL = {models[v[0]][0]: v[0] for v in V if v[8] and v[0] in models}      # pictures of a one-off, never to be called the regular version
for v in V:                              # still nothing: the regular version of a one-off, or its closest relative
    if v[0] in models: continue
    w = [t for t in norm(v[0]).split() if not YEAR.match(t)]; tail = w[-1]; make = w[0]; cand = []; two = set(w[-2:]) if tail.isdigit() else {tail}
    for o in V:
        if o[0] == v[0] or o[0] not in models or models[o[0]][1] == 1: continue
        ow = [t for t in norm(o[0]).split() if not YEAR.match(t)]
        if o[1] == v[1] and len(tail) > 3 and two <= set(ow) and (make == ow[0] or v[8]) or o[0] == BASE.get(v[0]): cand.append((models[o[0]][0] in SPECIAL, o[0] != BASE.get(v[0]), models[o[0]][1], len(ow), o[0]))
    if cand: f = models[min(cand)[-1]][0]; models[v[0]] = [f, 1] + ([SPECIAL[f]] if f in SPECIAL else [])
print('vehicles', len(V), 'with photo', len(models), 'by kind', collections.Counter(m[1] for m in models.values())); print('none:', [v[0] for v in V if v[0] not in models])
spots = {}
for q in VP['pts']:
    v = V[q[0]]; core = {t for t in norm(v[0]).split() if not YEAR.match(t)} - MAKES
    for d, c in around(q[1], q[2], 40):
        if c in cars and c['w'] & core and out_name(c['shot']) not in WRONG:
            spots[f"veh:{norm(v[0]).replace(' ', '-')}:{q[5] if len(q) > 5 else f'{q[1]}:{q[2]}'}"] = [shot(c), note(c, v[0])]; break
# ---- buildings to steer by: named, with a photo, thinned to one per 220 m
marks = []; BIG = {'stadium', 'airport', 'bridge', 'hotel', 'casino', 'tower', 'church', 'lighthouse', 'mall', 'museum', 'theater', 'monument', 'hospital', 'prison', 'marina', 'park', 'attraction', 'landmark', 'gas', 'restaurant', 'motel'}
for b in sorted(B, key=lambda b: -len(BIG & set(b[5]))):
    if not b[2] or 'nnamed' in b[2] or b[2].lower().startswith('unknown') or any(math.hypot(b[0] - m[0], b[1] - m[1]) < 220 for m in marks): continue
    marks.append([round(b[0]), round(b[1]), b[2], keep(b[4], 'b-' + b[3] + '.webp', 1280)])
json.dump(dict(pins=pins, models=models, spots=spots, marks=marks), open(ROOT + '/site/photos.json', 'w'), ensure_ascii=False, separators=(',', ':'))
list(pool.map(write, [j for j in used.items() if '--all' in sys.argv or not os.path.exists(OUT + j[0])], chunksize=40))
money = {q[9] for q in load('site/money.json')['more']} if os.path.exists(ROOT + '/site/money.json') else set()       # pictures of 9_money.py
for f in os.listdir(OUT):
    if f not in used and f not in money: os.remove(OUT + f)
print('spots', len(spots), 'marks', len(marks), 'files', len(used), sum(os.path.getsize(OUT + f) for f in used) // 1048576, 'MB, photos.json', os.path.getsize(ROOT + '/site/photos.json') // 1024, 'KB')
