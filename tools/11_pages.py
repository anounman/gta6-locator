"""Writes the pages that can be read without the app: cars, card sets, secrets, money and lists, plus sitemap.xml, robots.txt, 404.html and the
links inside site/index.html. Everything comes from the JSON files in site/, so run it last, after the other tools:
    python3 tools/11_pages.py            pages, map pictures, then the preview pictures that changed (needs Pillow and playwright)
    python3 tools/11_pages.py --text     pages and map pictures only, a few seconds
    python3 tools/11_pages.py 50         stop drawing preview pictures after 50 seconds; run it again to go on
tools/pages.json remembers what this script made: only those files are ever removed, and a date changes only when the page did."""
import collections, datetime, functools, hashlib, html, io, json, math, os, re, sys, time, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = ROOT + '/site'; WEB = 'https://www.vicefinder.site'; NOTES = ROOT + '/tools/pages.json'
load = lambda f: json.load(open(f'{SITE}/{f}.json')); esc = lambda s: html.escape(str(s), quote=True)
OLD = json.load(open(NOTES)) if os.path.exists(NOTES) else {'pages': {}, 'files': {}}; NEW = {'pages': {}, 'files': {}}
TODAY = datetime.date.today().isoformat(); nice = lambda d: f'{int(d[8:])} {"January February March April May June July August September October November December".split()[int(d[5:7]) - 1]} {d[:4]}'
usd = lambda n: f'${n:,}'; plural = lambda n, w: f'{n:,} {w}' + ('' if n == 1 else 's'); an = lambda w: ('an ' if w[0].lower() in 'aeiou' or w == 'SUV' else 'a ') + w
the = lambda n, t='The ': n if re.match(r"\S+( \S+)?'s ", n) else t + n  # The Pegassi Vitello, but Dante's Vitello
def whole_tip(t):
    """Some finder's notes were cut short in the source. Keep only what is complete."""
    if not t.rstrip().endswith('…'): return t
    t = t.rstrip()[:-1].rstrip()
    if t.count('(') > t.count(')'): return t[:t.rindex('(')].rstrip(' ,;') + '.'
    if t[-1] in ',;)': return t.rstrip(',;') + '.'
    return re.split(r'[.;,] (?=[^.;,]*$)', t)[0].rstrip('.') + '.'
span = lambda a, b: f'up to {usd(b)}' if a is None else usd(a) if a == b or b is None else f'{usd(a)} to {usd(b)}'; up = lambda s: s[:1].upper() + s[1:]
def norm(s): return re.sub(r'[^a-z0-9]+', ' ', re.sub(r"['’.]", '', re.sub('[\u0300-\u036f]', '', unicodedata.normalize('NFD', s)).lower())).strip()
slug = lambda s: norm(s).replace(' ', '-'); word = lambda n: 'zero one two three four five six seven eight nine ten eleven twelve'.split()[n] if n < 13 else str(n)
def names_of(l): l = [x if len(l) == 1 else re.sub(r'^([^,(]+), ([^,]+)$', r'\1 (\2)', x) for x in dict.fromkeys(l)]; return l[0] if len(l) == 1 else ', '.join(l[:-1]) + ' and ' + l[-1]
AT = lambda a: '' if a.startswith('Off ') else 'on ' if re.search(r'(Islands?|Keys?)$', a.split(',')[0]) else 'in '  # on Starfish Island, in Capri
AREA = lambda a: re.sub('Off the coast( / remote)?, nearest: ', 'Off the coast near ', a).rstrip('?').replace('Stafish', 'Starfish').replace('CIty', 'City').replace('Vice Veach', 'Vice Beach').replace('Hapiness', 'Happiness')

# ---------- data, read the way site/index.html reads it ----------
META, PLACES, GUIDE, MODELS, VEH, MON, PH, CUT, TIPS, EXTRA = map(load, ('meta', 'places', 'guide', 'vehicle-models', 'vehicles', 'money', 'photos', 'cuts', 'tips', 'extra'))
class O:
    def __init__(self, /, **k): self.__dict__.update(k)
CATS = [c[:] for c in META['cats']] + [['stash', 'Hidden cash and loot', 'loot']]; CI = {c[0]: i for i, c in enumerate(CATS)}
P = []
for r in PLACES:
    c = CATS[r[1]]; k = r[6] if len(r) > 6 and r[6] else f'{c[0]}:{r[2]}:{r[3]}'; f = PH['pins'].get(k) or ['', '']
    P.append(O(n=r[0], c=c[0], cn=c[1], g=c[2], x=r[2], y=r[3], a=AREA(META['areas'][r[4]]) if r[4] >= 0 else '', note=r[5], k=k, tip=whole_tip(f[1]), ph=f[0], by=f[2] if len(f) > 2 else '', pay=MON['pins'].get(k)))
BARE = lambda n: re.sub(r',? (code \d+|after [A-Z][^)]*)', '', n)  # codes and missions are spoilers, a name is not the place for them
for q in MON['more']: P.append(O(n=BARE(q[1]), c=q[0], cn=CATS[CI[q[0]]][1], g='loot', x=q[2], y=q[3], a='', note='', k=f'{q[0]}:{q[2]}:{q[3]}', tip=q[4], ph=q[9], by='', pay=q[5:9] if q[6] is not None else None))
BY = {p.k: p for p in P}; OF = collections.defaultdict(list)
for p in P: OF[p.c].append(p)
CARS = ['Supercars', 'Sports cars', 'Muscle cars', 'Sedans', 'Coupes & compacts', 'SUVs', 'Pickups', 'Off-road', 'Luxury', 'Electric', 'Classics', 'Vans']; KINDS = CARS + ['Motorbikes', 'Quad bikes', 'Bicycles & scooters', 'Boats', 'Planes', 'Helicopters', 'Trucks & buses', 'Police & military', 'Work vehicles']
ONE = dict(zip(KINDS, ['supercar', 'sports car', 'muscle car', 'sedan', 'compact or coupe', 'SUV', 'pickup', 'off-road car', 'luxury car', 'electric car', 'classic car', 'van', 'motorbike', 'quad bike', 'bicycle or scooter', 'boat', 'plane', 'helicopter', 'truck or bus', 'police or military vehicle', 'work vehicle']))
M = []
for r in MODELS:
    c = MON['cars'].get(r[0]); f = PH['models'].get(r[0])
    M.append(O(n=r[0], cn=r[1], spd=r[2], acc=r[3], han=r[4], off=r[5], tr=r[6], one=EXTRA['ones'].get(r[0], {}), reg=r[7] if r[7] is not None else (c[4] if c and len(c) > 4 else None), sell=c, st=bool(r[8]), est=bool(r[9]), ph=f, cut=CUT['cuts'].get(r[0]), pts=[], s=slug(r[0])))
for v in VEH['pts']: m = M[v[0]]; p = O(x=v[1], y=v[2], a=AREA(VEH['areas'][v[3]]), f=v[4] if len(v) > 4 else 0, m=m); q = PH['spots'].get(f'veh:{m.s}:' + (v[5] if len(v) > 5 else f'{v[1]}:{v[2]}')) or ['', '']; p.ph, p.tip = q[0], whole_tip(q[1]); m.pts.append(p)
M = [m for m in M if not m.n.endswith(' Rentals')]  # two places that rent out vehicles, not vehicles. The same rule is in vmatch() in site/index.html
RATED = [m.spd for m in M if m.spd is not None]; beats = lambda m: round(sum(s < m.spd for s in RATED) / len(RATED) * 100)
# a page of its own: a picture and at least two of rating, tracker and price. The same rule is paged() in site/index.html
for m in M: m.page = bool(m.pts and (m.cut or m.ph)) and (m.spd is not None) + (m.tr != '?') + bool(m.sell) > 1
TOWNS = [t for t in META['towns'] if 'County' not in t[0]]; BYN = {m.n: m for m in M}
WAY = ['east', 'north-east', 'north', 'north-west', 'west', 'south-west', 'south', 'south-east']; way = lambda dx, dy: WAY[round(math.atan2(dy, dx) / (math.pi / 4)) % 8]; dist = lambda d: f'{max(1, round(d / 10)) * 10} m' if d < 950 else f'{d / 1000:.1f} km'
def spot(p, sep=', '): w = where(p); return p.a if w == f'in the middle of {p.a}' else p.a + sep + w
def where(p): d, t = min((math.hypot(t[1] - p.x, t[2] - p.y), t) for t in TOWNS); return f'in the middle of {t[0]}' if d < 120 else f'{dist(d)} {way(p.x - t[1], p.y - t[2])} of central {t[0]}'
def landmark(p, own=''):
    l = sorted((math.hypot(k[0] - p.x, k[1] - p.y), k[2]) for k in PH['marks'] if k[2] != own and k[2][0] != '_'); l = [q for q in l if 25 < q[0] < 700]
    if not l: return ''
    k = next(k for k in PH['marks'] if k[2] == l[0][1]); return f'{dist(l[0][0])} {way(p.x - k[0], p.y - k[1])} of {k[2]}'
TR = {'N': ('No tracker', '#1f9d57', 'None'), 'S': ('Standard tracker', '#c98200', 'Standard'), 'A': ('Advanced tracker', '#e0243c', 'Advanced'), 'V': ('Tracker varies', '#8460e6', 'Varies'), 'M': ('Military tracker', '#4d5a78', 'Military'), '?': ('Tracker not known', '#7d879c', 'Not known')}
TRX = {'N': 'It has no tracker, so the police cannot follow it. Moses registers it from Chapter 2.', 'S': "It has a standard tracker. Any Pay 'n' Spray registers it from early Chapter 3.", 'A': 'It has an advanced tracker. It tells the police where you are when you slow down, and you can only register the car in Chapter 4.', 'V': 'Guides disagree about its tracker, or it changes from car to car. Scan it with the WAiNK app before you take it.', 'M': 'It has a military tracker and cannot be registered.', '?': 'We do not know its tracker yet. Scan it with the WAiNK app first.'}
BUYER = ['Depends on its tracker', "Moses or Pay 'n' Spray", "Pay 'n' Spray", "Randy while it is on his list, or Pay 'n' Spray", "Randy, or Pay 'n' Spray later in the story"]; assert len(BUYER) == len(MON['buyers']) and MON['buyers'][1:3] == BUYER[1:3]
who = lambda m: BUYER[0 if m.tr in '?V' else m.sell[3]]  # with an unknown tracker nobody can say who takes it

# ---------- pieces of a page ----------
ICON = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 2.5H16L19 5.5V13L12 21.5L5 13ZM9 10H15M12 7V13"/></svg>'
INDEX = open(f'{SITE}/index.html').read(); SVG = dict(re.findall(r"(\w+):'(M[^']+)'", re.search(r'const I=\{.*?\};', INDEX, re.S)[0])); LOOK = {k: (c, i) for k, c, i in re.findall(r"(\w+):\['(#?\w*)','(\w+)'\]", re.search('const LOOK=.*', INDEX)[0])}
MOVE = re.search(r'<script>\n(/\* The site moved\..*?)</script>', INDEX, re.S)[1]
CREDIT = re.search(r"show\('src','About this map','([^']+)',`(.*?)`\)\};", INDEX, re.S); assert CREDIT
HEAD = """<script>{const r=document.documentElement,q=matchMedia('(prefers-color-scheme:dark)'),h=location.hostname;let t='';try{t=JSON.parse(localStorage.getItem('lf-theme')||'""')}catch{}r.toggleAttribute('data-dark',t?t==='dark':q.matches);
const add=u=>{const s=document.createElement('script');s.src=u;s.defer=true;document.head.append(s)};if(/\\.vercel\\.app$/.test(h)||/^#move/.test(location.hash))add('/move.js');
if(/(^|\\.)vicefinder\\.site$/.test(h)){window.va=function(){(window.vaq=window.vaq||[]).push(arguments)};va('beforeSend',e=>({...e,url:e.url.split('#')[0]}));add('/_vercel/insights/script.js')}}</script>"""
LISTS = [('cars', 'Cars'), ('fastest-cars', 'Fastest cars'), ('cars-without-tracker', 'No tracker'), ('best-cars-to-sell', 'Best to sell'), ('one-off-cars', 'One-off cars'), ('motorcycles', 'Motorbikes'), ('helicopters-and-planes', 'Helicopters and planes'), ('cards', 'Collectible cards'), ('secrets', 'Secrets'), ('banks', 'Banks'), ('heists-and-robberies', 'What pays best'), ('hidden-cash', 'Safes and hidden cash'),
         ('door-codes', 'Door codes'), ('unique-weapons', 'Unique weapons'), ('stunt-jumps', 'Stunt jumps'), ('doubloons-and-wrecks', 'Doubloons and wrecks'), ('cocaine-flamingos', 'Cocaine flamingos'), ('pay-n-spray-and-mod-shops', "Pay 'n' Spray, mod shops, guns"), ('about', 'About and sources')]
def links(l): return '<ul class="links">' + ''.join(f'<li><a href="{esc(u)}">{esc(t)}</a></li>' for u, t in l) + '</ul>'
def tip(title, l, spoil=True): l = list(dict.fromkeys(x for x in l if x)); return f'<details class="tip"><summary>{esc(title)}</summary><div{" data-nosnippet" if spoil else ""}>' + (f'<p>{esc(l[0])}</p>' if len(l) == 1 else '<ol>' + ''.join(f'<li>{esc(x)}</li>' for x in l) + '</ol>') + '</div></details>' if l else ''
def facts(l): return f'<div class="f3{" four" if len(l) == 4 else ""}">' + ''.join(f'<div class="{"n" if len(str(b)) < 5 else ""}"{f""" style="--c:{c}" """.rstrip() if c else ""}><span>{esc(a)}</span><b>{esc(b)}</b></div>' for a, b, c in l) + '</div>'
def table(head, rows): return '<div class="tb"><table><thead><tr>' + ''.join(f'<th scope="col">{esc(h)}</th>' for h in head) + '</tr></thead><tbody>' + ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(c if c.startswith('<td') else f'<td>{c}</td>' for c in r[1:]) + '</tr>' for r in rows) + '</tbody></table></div>'
V = lambda x: f'<td class="v">{x}</td>'; PR = lambda x: f'<td class="p">{x}</td>'
@functools.cache
def size(f):
    from PIL import Image
    with Image.open(f'{SITE}/{f}') as i: return i.size
def img(f, alt, lazy=True, cls=''): w, h = size(f); return f'<img src="/{esc(f)}" alt="{esc(alt)}" width="{w}" height="{h}"' + (f' class="{cls}"' if cls else '') + (' loading="lazy" decoding="async"' if lazy else '') + '>'
def row(href, pic, b, small='', right='', big=False): return f'<a class="r{"" if pic else " nl"}" href="{esc(href)}">{pic}<span><b>{esc(b)}</b>{f"<small>{esc(small)}</small>" if small else ""}</span>{f"""<u{" class=big" if big else ""}>{esc(right)}</u>""" if right else ""}</a>'
def thumb(f):
    """A small copy for the lists, where a picture is only about 100 px wide."""
    if size(f)[0] <= 330: return f
    def draw(o):
        from PIL import Image
        i = Image.open(f'{SITE}/{f}'); i = i.convert('RGBA' if f.startswith('car/') else 'RGB'); i.thumbnail((288, 288), Image.LANCZOS); i.save(o, quality=60, method=4, alpha_quality=50)
    t = 'm/r/' + f.replace('/', '-'); cached(t, ['v2', os.path.getsize(f'{SITE}/{f}'), size(f)], draw); return t
def im(f, alt, cut=False, g=''):
    if f: return f'<span class="im{" c" if cut else ""}">{img(thumb(f), alt, cls="c" if cut else "")}</span>'
    c, i = LOOK[g]; return f'<span class="im g" style="--c:{c or LOOK["cars"][0]}"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="{SVG[i]}"/></svg></span>'
rows = lambda l, two=False: f'<ul class="rows{" g2" if two else ""}">' + ''.join(f'<li>{x}</li>' for x in l) + '</ul>'
car_url = lambda m: f'/cars/{m.s}/' if m.page else f'/#car/{m.s}'
def car_pic(m): return im(f'car/{m.cut[0]}.webp', f'{m.n} in GTA 6', True) if m.cut else im('p/' + m.ph[0], f'{m.n} in GTA 6') if m.ph and m.ph[1] != 1 else im('', '', g='cars')
def pin_pic(p): return im('p/' + p.ph, f'{p.n}, {p.a or "Leonida"}: photo of the place' if not p.by else f'{p.by}, next to {p.n}') if p.ph else im('', '', g=p.g)
fig = lambda x: '' if x is None else f'{x:.1f}'; DASH = '<span class="dim">not known</span>'
def sale(m, short=False):
    if m.n in MON['nobody']: return 'No buyer'
    if not m.sell: return '' if short else 'Not known'
    a, b = m.sell[:2]; return span(a, b) if not short or a == b else '$' + '–'.join(f'{x / 1000:.{x < 10000:d}f}k'.replace('.0k', 'k') for x in (a, b))
def cell(m, extra=''): return f'<a href="{car_url(m)}">{esc(m.n)}</a>' + (f'<small>{extra}</small>' if extra else '')
def spots(m):
    c = collections.Counter(p.a for p in m.pts); return next(iter(c)) if len(c) == 1 else f'{len(m.pts)} places' if c else 'no fixed place'
TOOL = re.compile(r'(Cut-Off Tool|Key Cloner|Chapter \d)')  # what a one-off needs and everybody may read, the same rule is in index.html
def how(m):
    """How to get a one-off: always behind a button."""
    q = m.one; return [q['t'], *('First: ' + t + '.' for t in q.get('n', []) if not TOOL.match(t)), *(['Code: ' + q['c'] + '.'] if 'c' in q else [])] if 't' in q else []

# ---------- maps: one picture of the whole state for every page, and close-ups ----------
X0, Y0, WX, WY = -9400, 9500, -12288, 12288
def diamonds(l):
    r = 34 if len(l) < 4 else 25 if len(l) < 41 else 17; return f'<path stroke-width="{12 if len(l) < 41 else 7}" d="' + ''.join(f'M{(p.x - X0) / 10:.0f} {(Y0 - p.y) / 10 - r:.0f}l{r} {r}-{r} {r}-{r}-{r}z' for p in l) + '"/>'
def state(l, label, numbers=False):
    s = diamonds(l) if not numbers else ''.join(f'<path stroke-width="8" d="M{(p.x - X0) / 10 - 27:.0f} {(Y0 - p.y) / 10 - 27:.0f}h54v54h-54z"/><text x="{(p.x - X0) / 10:.0f}" y="{(Y0 - p.y) / 10 + 14:.0f}">{i}</text>' for i, p in list(enumerate(l, 1))[::-1])
    return f'<div class="map" role="img" aria-label="{esc(label)}"><svg viewBox="0 0 1210 1700" aria-hidden="true">{s}</svg></div>'
@functools.cache
def tile(z, x, y):
    from PIL import Image
    f = f'{SITE}/g/{z}_{x}_{y}.webp'; return Image.open(f).convert('RGB') if os.path.exists(f) else None
@functools.cache
def font(n):
    from PIL import ImageFont
    f = ImageFont.truetype(f'{SITE}/fonts/bs.woff2', n); f.set_variation_by_axes([850]); return f
DRAWN = []
def cached(path, key, draw):
    """Draws a picture only when something about it changed."""
    key = hashlib.sha1(json.dumps(key, sort_keys=True, default=str).encode()).hexdigest()[:12]; NEW['files'][path] = key; f = f'{SITE}/{path}'
    if OLD['files'].get(path) != key or not os.path.exists(f): os.makedirs(os.path.dirname(f), exist_ok=True); draw(f); OLD['files'][path] = key; DRAWN.append(f); len(DRAWN) % 20 or json.dump(OLD, open(NOTES, 'w'), indent=0, sort_keys=True)  # a run that is cut short goes on from here
def label(d, xy, t, n, taken, W, H):
    w = d.textlength(t.upper(), font=font(n)); b = (xy[0] - w / 2 - 6, xy[1] - n * .7, xy[0] + w / 2 + 6, xy[1] + n * .7)
    if b[0] < 2 or b[2] > W - 2 or b[1] < 2 or b[3] > H - 2 or any(b[0] < q[2] and b[2] > q[0] and b[1] < q[3] and b[3] > q[1] for q in taken): return
    taken.append(b); d.text(xy, t.upper(), font=font(n), fill='#fff', anchor='mm', stroke_width=max(2, n // 8), stroke_fill='#12303f')
def whole(name, src):
    def draw(f):
        from PIL import Image, ImageDraw
        i = Image.open(f'{SITE}/{src}/1_0_0.webp').convert('RGB'); k = i.width / 16384; i = i.crop([round(v * k) for v in (X0 - WX, WY - Y0, X0 - WX + 12100, WY - Y0 + 17000)]).resize((840, 1180), Image.LANCZOS); d = ImageDraw.Draw(i); q = []
        for t in TOWNS:
            if t[3] > 95 and t[0] != 'Vice Beach': label(d, ((t[1] - X0) / 12100 * 840, (Y0 - t[2]) / 17000 * 1180), t[0], 27 if t[3] > 200 else 22, q, 840, 1180)
        i.save(f, quality=62, method=6)
    cached(f'm/{name}.webp', [src, X0, Y0, os.path.getsize(f'{SITE}/{src}/1_0_0.webp')], draw)
def close(name, l, alt, numbers=False, W=760, H=440):
    """A close-up with the pins drawn in, or nothing when they are too far apart to be useful."""
    a, b, c, d = min(p.x for p in l), max(p.x for p in l), min(p.y for p in l), max(p.y for p in l); w = max(1300, (b - a) * 1.25, (d - c) * 1.3 * W / H)
    if w > 7200: return ''
    if (d - c) * W / H > (b - a) * 1.2 and w > 1300: H = 760; w = max(1300, (b - a) * 1.25, (d - c) * 1.16 * W / H)
    h = w * H / W; x0, y0 = (a + b) / 2 - w / 2, (c + d) / 2 + h / 2
    def draw(f):
        from PIL import Image, ImageDraw
        z = 4 if w < 2600 else 3; m = 2048 * 2 ** (4 - z); k = 2048 / m; big = Image.new('RGB', (round(w * k), round(h * k)), '#2f90b0')
        base = tile(1, 0, 0); big.paste(base.crop([round(v / 8) for v in (x0 - WX, WY - y0, x0 - WX + w, WY - y0 + h)]).resize(big.size, Image.BICUBIC))
        for tx in range(int((x0 - WX) // m), int((x0 + w - WX) // m) + 1):
            for ty in range(int((WY - y0) // m), int((WY - y0 + h) // m) + 1):
                t = tile(z, tx, ty); at = (round((WX + tx * m - x0) * k), round((y0 - WY + ty * m) * k))
                if t: big.paste(t, at)
                elif z == 4 and (u := tile(3, tx // 2, ty // 2)): big.paste(u.crop((tx % 2 * 1024, ty % 2 * 1024, tx % 2 * 1024 + 1024, ty % 2 * 1024 + 1024)).resize((2048, 2048), Image.BICUBIC), at)
        i = big.resize((W * 2, H * 2), Image.LANCZOS); g = ImageDraw.Draw(i); q = []; at = [((p.x - x0) / w * W * 2, (y0 - p.y) / h * H * 2) for p in l]
        for x, y in at: q.append((x - 34, y - 44, x + 34, y + 44))
        for t in TOWNS: label(g, ((t[1] - x0) / w * W * 2, (y0 - t[2]) / h * H * 2), t[0], 50, q, W * 2, H * 2)
        for n, (x, y) in list(enumerate(at, 1))[::-1]:
            if numbers: g.rectangle((x - 33, y - 33, x + 33, y + 33), '#fff'); g.rectangle((x - 27, y - 27, x + 27, y + 27), '#6a3fd6'); g.text((x, y + 2), str(n), font=font(44), fill='#fff', anchor='mm')
            else: r = 40 if len(l) < 6 else 28; g.polygon([(x, y - r - 9), (x + r + 9, y), (x, y + r + 9), (x - r - 9, y)], '#fff'); g.polygon([(x, y - r + 3), (x + r - 3, y), (x, y + r - 3), (x - r + 3, y)], '#d4124f')
        i.resize((W, H), Image.LANCZOS).save(f, quality=60, method=6)
    cached(f'm/{name}.webp', ['v2', W, H, numbers, [(p.x, p.y) for p in l]], draw); return f'<figure class="near">{img(f"m/{name}.webp", alt)}</figure>'

# ---------- writing a page ----------
PAGES = []; ART = {}
def write(path, text):
    f = f'{SITE}/{path}'; text = re.sub(r'\b(Co|Inc|St)\.\.(?=[<\s"])', r'\1.', text); NEW['files'][path] = 'text'; os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f) or open(f).read() != text: open(f, 'w').write(text)
def page(url, title, desc, h1, body, crumbs=(), go=('/', 'Open the live map'), art=None, two=False, small=False):
    """url ends with a slash. art: what the preview picture shows, see preview()."""
    assert len(title) <= 65 and 70 <= len(desc) <= 158, (url, len(title), title, len(desc), desc); full = WEB + url; trail = [('/', 'ViceFinder'), *crumbs, (url, h1)]
    pic = f'og/{url.strip("/").replace("/", "-")}.jpg'; ART[pic] = art or {}
    ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': t, 'item': WEB + u} for i, (u, t) in enumerate(trail, 1)]}
    main = f'<div class="head"><nav class="crumb" aria-label="You are here">{"".join(f"""<a href="{u}"><span>{esc(t)}</span></a>""" for u, t in trail[:-1])}</nav><h1{" class=m" if small or len(h1) > 24 else ""}>{esc(h1)}</h1>{body[0]}</div>' + ''.join(body[1:])
    main = re.sub(r'<div class="pic shot">(?=<img [^>]*width="[1-5]\d\d")', '<div class="pic shot lo">', main)
    old = OLD['pages'].get(url, ['', TODAY]); key = hashlib.sha1((title + desc + main).encode()).hexdigest()[:12]; day = old[1] if old[0] == key else TODAY; NEW['pages'][url] = [key, day]
    write(url.strip('/') + '/index.html', f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{full}"><meta name="robots" content="max-image-preview:large"><meta name="theme-color" content="#080b18">
<meta property="og:type" content="website"><meta property="og:site_name" content="ViceFinder"><meta property="og:url" content="{full}"><meta property="og:title" content="{esc(title.replace(' | ViceFinder', ''))}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{WEB}/{pic}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(h1)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon-180.png"><link rel="apple-touch-icon" href="/icon-180.png"><link rel="preload" href="/fonts/bs.woff2" as="font" type="font/woff2" crossorigin>
{HEAD}
<link rel="stylesheet" href="/page.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':')).replace('<', chr(92) + 'u003c')}</script>
</head>
<body>
<header class="top"><div class="w"><a class="brand" href="/"><span>{ICON}</span><span><b>ViceFinder</b><small>Unofficial GTA 6 map</small></span></a><a class="to" href="/">Open the map</a></div></header>
<main{' class="two"' if two else ''}>
{main}
<div class="bar"><a class="btn" href="{esc(go[0])}">{ICON}{esc(go[1])}</a></div>
</main>
{FOOT.replace('DAY', nice(day))}
</body>
</html>
"""); PAGES.append((url, h1, title))
FOOT = f"""<footer><div class="w"><h2 style="margin-top:0">More lists</h2>{links([('/' + u + '/', t) for u, t in LISTS])}
<p>Something wrong or missing? <a href="https://github.com/anounman/gta6-locator">Tell us on GitHub</a>, new ideas are welcome too. This page last changed on DAY.</p>
<p>ViceFinder is an unofficial fan project for fun. It is not affiliated with or endorsed by Rockstar Games or Take-Two, who own the game and everything in its pictures. Map: <a href="https://map.gtadb.org">GTADB.org</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, re-cut and with our pins. Photos and finder's notes: <a href="https://github.com/M2AF/Leonida-Map">Open GTA 6 Map</a> and GTADB.org. <a href="/about/">All sources</a>.</p></div></footer>"""
def side(*x): return '<div class="side">' + ''.join(x) + '</div>'
def rest(*x): return '<div class="body">' + ''.join(x) + '</div>'
def fit(parts, limit=155):
    """Joins the parts of a description that fit, first ones first."""
    s = parts[0]
    for q in parts[1:]:
        if q and len(s) + 1 + len(q) <= limit: s += ' ' + q
    return s

# ---------- vehicles ----------
CARS_AT = ('/cars/', 'Cars'); whole('map', 'g'); whole('map-n', 'n')
WORDS = {'N': 'no tracker', 'S': 'a standard tracker', 'A': 'an advanced tracker', 'V': 'a tracker that varies', 'M': 'a military tracker'}
OFF = max(m.off for m in M if m.off is not None); REG = 'rating of the regular version'
def vehicle(m):
    n, one = m.n, m.pts[0] if len(m.pts) == 1 else None; areas = collections.Counter(p.a for p in m.pts).most_common(); some = names_of([a for a, _ in areas[:3]])
    reg = f'about {usd(m.reg)} to register' if m.reg else ''; sold = m.sell and (f'sells for {"about " if m.sell[0] == m.sell[1] else ""}{span(*m.sell[:2])}')
    desc = fit([f'Where to find {the(n, "the ")} in GTA 6: {(AT(one.a) + one.a if one else plural(len(m.pts), "place") + " on the map")}.', up(', '.join(x for x in (f'speed {"about " if m.est else ""}{m.spd:.1f} of 10' if m.spd is not None else '', WORDS.get(m.tr, ''), sold) if x)) + '.', up(reg) + '.' if reg else '', 'Free, unofficial fan map.', 'With photo.'])
    title = f'{n} Location in GTA 6 | ViceFinder'; title = title if len(title) <= 60 else f'{n} Location in GTA 6'
    alt = f'{n}, {an(ONE[m.cn])} in GTA 6'; hero = f'<div class="pic stage">{img(f"car/{m.cut[0]}.webp", alt, False)}</div>' if m.cut else f'<div class="pic shot">{img("p/" + m.ph[0], alt, False)}</div>'
    cap = {1: f'The photo shows another version: {m.ph[2]}.' if m.ph and len(m.ph) > 2 else 'The photo shows the regular version.', 2: 'The photo shows this model, customised.'}.get(m.ph[1] if m.ph and not m.cut else 0, '')
    tiles = facts([('Speed', ('about ' if m.est else '') + fig(m.spd) or 'Not rated', ''), ('Tracker', TR[m.tr][2], TR[m.tr][1]), ('Sells for', sale(m, True) or 'Not known', '#ffd23f' if m.sell else ''), ('To register', usd(m.reg) if m.reg else 'Cannot' if m.tr == 'M' or m.reg == 0 else 'Not known', '')])
    lead = f'{the(n)} is {"a one-off " + ONE[m.cn] if m.st else an(ONE[m.cn])} in GTA 6. ' + (f'There is one place for it on our map, {AT(one.a)}{spot(one, ": ")}.' if one else f'It can appear in {len(m.pts)} places on our map, {"most of them" if sum(c for _, c in areas[:3]) * 2 > len(m.pts) else "for example"} in {some}.' if len(areas) > 3 else f'Our map has {len(m.pts)} places for it: {some}.')
    if m.spd is not None: b = min(99, beats(m)); lead += (f' The regular version is rated {m.spd:.1f} out of 10 for speed, ' if m.est else f' Its speed is rated {m.spd:.1f} out of 10, ') + (f'the highest of the {len(RATED)} rated vehicles.' if m.spd == max(RATED) else f'faster than {b}% of the {len(RATED)} rated vehicles.' if b > 4 else f'one of the slowest of the {len(RATED)} rated vehicles.')
    tool = [t for t in m.one.get('n', []) if TOOL.match(t)]
    if m.one: lead += f' It belongs to the set {m.one["s"]}.' + (f' You only get it with the {m.one["ed"]}{" Edition" if m.one["ed"] == "Ultimate" else ""} of the game.' if 'ed' in m.one else '') + (f' You need: {names_of(tool)}.' if tool else '') + (' You can miss it, so get it as early as you can.' if 'x' in m.one else '')
    best = max((q for q in EXTRA['tuned'] if q[0] == n), key=lambda q: q[2], default=None)
    if best: lead += f' With {"a kit" if best[3] == "kit" else "the right parts"} it gets up to {best[2]:.1f}.'
    flag = {1: "Randy asks for this model on his Wish List, and one of the places is his marked one." if len(m.pts) > 1 else "This one is on Randy's Wish List.", 2: 'Moses wants this one.', 3: 'The position is approximate, so look around a little.'}
    more = ''.join(f'<div class="note"><p>{flag[f]}</p></div>' for f in sorted({p.f for p in m.pts} - {0}))
    head = hero + (f'<p class="cap">{cap}</p>' if cap else '') + tiles + f'<p class="lead">{esc(lead)}</p>' + more
    near = close('car-' + m.s, m.pts, f'Map: {n} in {some}'); a40 = areas[:12]
    if one: l = landmark(one); find = f'<p>{esc(up(spot(one)))}.' + (f' It is {esc(l)}.' if l else '') + '</p>'
    else: find = ('' if m.st else '<p>Regular vehicles are not always there. Come back later or try the next place.</p>') + table(['Area', 'Places'], [[esc(a), str(c)] for a, c in a40]) + (f'<p class="dim">And {len(areas) - 12} more areas on the live map.</p>' if len(areas) > 12 else '')
    said = [(f'{p.a}: ' if not one else '') + p.tip for p in m.pts if p.tip]; find += tip('Where exactly?', [up(s.strip()) for s in said[:6]]) + tip('How to get it', how(m)); hint = TIPS['names'].get(n)
    if hint: find += tip('How to take it', hint)
    g = next((g for g in GUIDE if any(norm(re.sub(r' - \d+/\d+$', '', BY[k].n)) == norm(n) for k in g['p'])), None) or next((g for g in GUIDE if norm(g['t']) == norm('Free ' + n) or g.get('c') == n or g['t'] == m.one.get('g')), None)
    if g: find += links([(f'/secrets/{slug(g["t"])}/', 'Secret: ' + g['t'])])
    s = m.sell; sell = f'<h2>Tracker and price</h2><p>{esc(TRX[m.tr].replace('Moses registers it from Chapter 2.', 'It cannot be registered.') if m.reg == 0 else TRX[m.tr])}{f" Registering costs about {usd(m.reg)}." if m.reg else ""}</p>' + ('<p>Nobody in the game buys boats or aircraft.</p>' if n in MON['nobody'] else f'<p>{"It sells for about" if s[2] else "One source says it sells for" if s[0] == s[1] else "Guides disagree on the price:"} <b>{span(*s[:2])}</b>. {"Who buys it depends on its tracker" if who(m) == BUYER[0] else "Buyer: " + esc(who(m))}. Damage lowers the price, a repair brings it back.</p>' if s else '<p>We do not know yet what it sells for.</p>') + ('<p>It is a one-off, and guides disagree on whether it comes back after you sell it. Keep it if you like it.</p>' if m.st and s else '')
    bar = lambda t, v, x: f'<div class="st"><span>{t}</span><i style="--f:{min(100, v / x * 100):.0f}%"></i><b>{v:.1f}</b></div>' if x == 10 and v is not None else f'<div class="st"><span>{t}</span><i style="--f:{min(100, v / x * 100):.0f}%"></i><b>{v:.0f}</b></div>' if v is not None else ''
    kit = [q for q in EXTRA['tuned'] if q[0] == n]; sell = (f'<h2>Faster with parts</h2>' + tuned(kit) + '<p>Where to get them: <a href="/fastest-cars/#kit">fastest with a kit</a>.</p>' if kit else '') + sell
    rate = f'<h2>Ratings</h2>{bar("Speed", m.spd, 10)}{bar("Acceleration", m.acc, 10)}{bar("Handling", m.han, 10)}{bar("Off-road", m.off, OFF)}' + (f'<p class="dim">Off-road has its own scale. The highest on our map is {OFF:.0f}.</p>' if m.off is not None else '') + ('<p class="dim">These ratings are for the regular version. This one is usually a little faster.</p>' if m.est else '') if m.spd is not None else ''
    mates = sorted((q for q in M if q.cn == m.cn and q.spd is not None), key=lambda q: -q.spd); kin = ''
    if m.spd is not None and len(mates) > 3:
        i = mates.index(m); at = max(0, min(i - 3, len(mates) - 7)); kin = f'<h2>Next to other {esc(m.cn.lower() if m.cn != "SUVs" else "SUVs")}</h2><p>Number {i + 1} of {len(mates)} by speed rating.</p>' + table(['Name', 'Speed', 'Tracker', 'Sells for'], [[f'<b>{esc(q.n)}</b>' + (f'<small>{REG}</small>' if q.est else '') if q is m else cell(q, REG if q.est else ''), V(fig(q.spd)), TR[q.tr][2], PR(sale(q, True) or DASH)] for q in mates[at:at + 7]])
    fam = [q for q in M if q is not m and q.n.split()[-1] == n.split()[-1] and q.page and not n.split()[-1].isdigit()][:8]
    if fam: kin += f'<h2>Other versions</h2>' + rows([row(car_url(q), car_pic(q), q.n, f'{TR[q.tr][0]}, {spots(q)}', fig(q.spd), True) for q in fam])
    page(f'/cars/{m.s}/', title, desc, n, [head, side(f'<h2>Where it {"is" if one else "can be"}</h2>', near, state(m.pts, f'Map of Leonida, {plural(len(m.pts), "place")} marked: {some}')), rest(f'<h2>How to find it</h2>', find, sell, rate, kin)], [CARS_AT], (f'/#car/{m.s}', 'Show it on the live map'), dict(car=m.cut, ph=m.ph and m.ph[1] != 1 and m.ph[0], fly=m.cn in ('Planes', 'Helicopters'), at=(m.pts[0].x, m.pts[0].y), kick=('One-off ' if m.st else '') + ONE[m.cn] + ' in GTA 6', f=[(m.spd is not None and ('about ' if m.est else '') + fig(m.spd), 'speed'), ({'N': 'None', '?': None}.get(m.tr, TR[m.tr][2]), 'tracker'), (sale(m, True) if s else None, 'sells for')]), True)
def tuned(l): return table(['Name', 'Without', 'With', 'Price'], [[cell(BYN[q[0]], esc('. '.join(x for x in ('The kit' if q[3] == 'kit' else q[7] or 'Best road parts', f'Handling {q[5][0]:.1f} to {q[5][1]:.1f}' if q[5][1] is not None else '', 'Only one source' if q[6] == 1 else '') if x))), V(f'{q[1]:.1f}'), V(f'{q[2]:.1f}'), PR(span(*q[4]) if q[4] else DASH)] for q in sorted(l, key=lambda q: -q[2])])
def kits():
    k = EXTRA['kit']; h = next(q for q in EXTRA['tuned'] if q[3] == 'kit' and q[5][1] is not None); return f'<h2 id="kit">Fastest with a kit</h2><p>The kit <b>{esc(k["name"])}</b> from {esc(k["shop"])} turns some ordinary cars into the fastest in the game. In the shop menu: {esc(k["menu"])}. {esc(k["fits"])} {esc(k["register"])}</p><div class="note"><p>Handling gets worse. On the {esc(h[0])} it falls from {h[5][0]:.1f} to {h[5][1]:.1f}.</p></div>' + tuned(EXTRA['tuned'])
def ranked(l, kind=True): return table(['Name', 'Speed', 'Tracker', 'Sells for'], [[cell(m, esc((m.cn + ', ' if kind else '') + spots(m) + (', ' + REG if m.est else ''))), V(fig(m.spd) or '–'), TR[m.tr][2], PR(sale(m, True) or DASH)] for m in l])
def pictures(l): return rows([row(car_url(m), car_pic(m), m.n, f'{spots(m)}. {TR[m.tr][0]}' + ('. ' + up(REG) if m.est else ''), fig(m.spd), True) for m in l], True)
speed = lambda l: sorted(l, key=lambda m: (-(m.spd if m.spd is not None else -1), m.n)); fast = speed(m for m in M if m.cn in CARS and m.spd is not None); regular = [m for m in fast if not m.st]
hero_art = lambda n, kick, f, t=None: dict(car=BYN[n].cut, ph=BYN[n].ph and BYN[n].ph[0], at=(BYN[n].pts[0].x, BYN[n].pts[0].y), kick=kick, f=f, t=t); shown = lambda n: (f'<div class="pic stage">{img(f"car/{BYN[n].cut[0]}.webp", n + " in GTA 6", False)}</div>' if BYN[n].cut else f'<div class="pic shot">{img("p/" + BYN[n].ph[0], n + " in GTA 6", False)}</div>') + f'<p class="cap">{esc(n)}</p>'
LOCKED = tip('How to get into a locked car', [TIPS['vehicle']]); KEY = '<h2>What the trackers mean</h2>' + ''.join(f'<p><b>{TR[k][0]}.</b> {esc(re.sub("^It has [^.,]*tracker[.,] ?(so |It |and )?", "", TRX[k])[:1].upper() + re.sub("^It has [^.,]*tracker[.,] ?(so |It |and )?", "", TRX[k])[1:])}</p>' for k in 'NSAVM')
MOVES = '<p class="dim">Speed is the 0 to 10 rating that guides use, not miles per hour. Guides differ a little.</p>'
def vehicles():
    for m in M:
        if m.page: vehicle(m)
    tot = sum(len(m.pts) for m in M); page('/cars/', 'GTA 6 Cars: Speed, Tracker, Price and Location | ViceFinder', f'{len(M)} GTA 6 vehicles on one map: speed rating, tracker and sale price where we know them, and where each one can be found. Free and unofficial.', 'GTA 6 cars', [shown('Mojito Tempesta') + f'<p class="lead">{len(M)} vehicles at {tot:,} places: cars, bikes, boats and aircraft. For each one you see its speed rating, its tracker, what it sells for, and where it stands. If we do not know something, it says so.</p>' + links([('/' + u + '/', t) for u, t in LISTS[1:7]]) + MOVES + LOCKED + KEY,
        '<h2>Jump to a type</h2>' + links([('#' + slug(k), k) for k in KINDS]) + ''.join(f'<h2 id="{slug(k)}">{esc(k)}</h2>' + ranked(speed(m for m in M if m.cn == k), False) for k in KINDS)], go=('/#cars/all', 'Search and filter in the app'), art=hero_art('Mojito Tempesta', 'Speed, tracker, price, location', [(str(len(M)), 'vehicles'), (f'{tot:,}', 'places')], 'GTA 6 cars'))
    a, b, c = regular[:3]; page('/fastest-cars/', 'Fastest Cars in GTA 6 and Where to Find Them | ViceFinder', 'GTA 6 cars ranked by speed rating, with tracker, price and map spots, and the cars that reach 9.9 with a kit. One-offs included. Unofficial fan map.', 'Fastest cars in GTA 6', [shown("Truffade Thrax") + f'<p class="lead">The fastest car is <a href="{car_url(fast[0])}">{esc(fast[0].n)}</a>, rated {fast[0].spd:.1f} out of 10. It is a one-off. Among the regular models {esc(the(a.n, "the "))} leads with {a.spd:.1f}, before the {esc(b.n)} ({b.spd:.1f}) and the {esc(c.n)} ({c.spd:.1f}).</p>' + MOVES,
        '<h2>Regular models</h2><p>These numbers are for cars as you find them. <a href="#kit">With a kit</a> some reach 9.9.</p><p>These can appear in several places. If one is not there, come back later.</p>' + ranked(regular[:15]) + kits() + '<h2>With one-offs</h2><p>One-offs are special cars, and nearly all of them stand in one place only.</p>' + ranked(fast[:60]) + f'<p>{len(fast)} cars have a rating so far. The rest of them are in the <a href="/cars/">big list of cars</a>. Bikes have <a href="/motorcycles/">their own ranking</a>.</p>'], [CARS_AT], ('/#cars/0', 'Filter this list in the app'), hero_art("Truffade Thrax", 'With tracker, price and map', [(fig(fast[0].spd), 'fastest one-off'), (fig(a.spd), 'fastest regular')], 'Fastest cars in GTA 6'))
    free = speed(m for m in M if m.tr == 'N'); unk = sum(m.tr == '?' for m in M); ro = BYN['Royal Ruby Emerus']
    page('/cars-without-tracker/', 'GTA 6 Cars With No Tracker: Speed, Price and Locations', f'{len(free)} GTA 6 vehicles with no tracker, sorted by speed, with sale price and spots on the map. Moses only buys cars without a tracker.', 'Cars with no tracker', [shown('Purple Drank Emerus') + f'<p class="lead">{len(free)} vehicles on our map have no tracker, so the police cannot follow them. Moses buys only such cars, and registers them from Chapter 2.</p><p>The fastest are {names_of([m.n for m in free[:3]])}. For {unk} vehicles we do not know the tracker yet, so this list can still grow.</p>', '<h2>Fastest first</h2>' + table(['Name', 'Speed', 'To register', 'Sells for'], [[cell(m, esc(m.cn + ', ' + spots(m) + (', ' + REG if m.est else ''))), V(fig(m.spd) or '–'), usd(m.reg) if m.reg else DASH, PR(sale(m, True) or DASH)] for m in free]) + KEY], [CARS_AT], ('/#cars/N', 'Filter this list in the app'), hero_art('Purple Drank Emerus', 'Fast, and the police cannot follow', [(str(len(free)), 'vehicles'), (fig(free[0].spd), 'top speed rating')], 'Cars with no tracker in GTA 6'))
    sold = sorted((m for m in M if m.sell), key=lambda m: (-m.sell[1], m.n)); un = sum(not m.sell[2] for m in sold); randy = [m for m in M if any(p.f == 1 for p in m.pts)]; moses = [m for m in M if any(p.f == 2 for p in m.pts)]
    page('/best-cars-to-sell/', 'GTA 6 Best Cars to Sell: Prices and Where to Find Them', f'What {len(sold)} GTA 6 vehicles sell for, who buys them, their tracker and where to find them. The best ones bring about $30,000. Unofficial fan map.', 'Best cars to sell', [shown('Royal Ruby Emerus') + f'<p class="lead">Prices for {len(sold)} vehicles, highest first. They come from guides and players, compared on 22 December 2026. For {un} of them the guides disagree; those are marked.</p>' + '<h2>Where to sell</h2><p><b>Moses</b>, Watkins Auto Parts in Port Gellhorn, from Chapter 2: only cars with no tracker.</p><p><b>Pay \'n\' Spray</b>, from Chapter 3: no tracker or a standard one, up to three a day in the game.</p><p><b>Randy</b>, Leonida Auto World in Balsero, from Chapter 3: the cars on his Wish List.</p><div class="note"><p>Damage lowers the price, and a repair brings it back. In Chapter 2 cars bring only about three fifths. After you sell one, the next of the same model brings about half.</p></div>',
        '<h2>Prices</h2>' + table(['Name', 'Sells for', 'Buyer'], [[cell(m, TR[m.tr][0] + ', ' + esc(spots(m)) + ('' if m.sell[2] else ', guides disagree')), PR(sale(m, True)), esc(who(m))] for m in sold]) + f'<h2>Wish List cars we know</h2><p>We have {len(randy)} cars that Randy asks for and {len(moses)} that Moses asks for. Both lists are not complete yet.</p>' + rows([row(car_url(m), car_pic(m), m.n, ('Randy' if m in randy else 'Moses') + '. ' + TR[m.tr][0], sale(m, True)) for m in randy + moses], True) + '<p><a href="/heists-and-robberies/">What everything else pays</a></p>'], [CARS_AT], ('/#cars/7', 'Filter this list in the app'), hero_art('Royal Ruby Emerus', 'Prices, buyers and where they are', [('$30k', 'top price'), (str(len(sold)), 'prices')], 'Best cars to sell in GTA 6'))
    ones = [m for m in M if m.st]; kn = sum(m.tr != '?' for m in ones); page('/one-off-cars/', f'GTA 6 One-Off Cars: {len(ones)} Special Vehicle Locations', f'Where {len(ones)} one-off GTA 6 cars, bikes, boats and planes are, from the Purple Drank Emerus to the Burnished Alvino. With photos and a map.', 'One-off cars', [shown('Gold Rush Tempesta') + f'<p class="lead">One-offs, which the game calls standout vehicles, have their own paint or parts, and nearly all of them stand in one place only. We know {len(ones)} of them. There are probably more.</p><p>The tracker is known for {kn} of them so far. The number on the right is the speed rating.</p>', *(f'<h2>{esc(k)}</h2>' + pictures(speed(m for m in ones if m.cn == k)) for k in KINDS if any(m.cn == k for m in ones))], [CARS_AT], ('/#cars/5', 'Filter this list in the app'), hero_art('Gold Rush Tempesta', 'Standout vehicles and where they stand', [(str(len(ones)), 'one-offs'), (str(len({m.cn for m in ones})), 'types')], 'One-off cars in GTA 6'))
    bikes = speed(m for m in M if m.cn == 'Motorbikes'); nr = sum(m.spd is not None for m in bikes); page('/motorcycles/', 'GTA 6 Motorcycle Locations and the Fastest Bikes', f'Where to find {len(bikes)} GTA 6 motorbikes, ranked by speed rating. The {bikes[0].n} leads with {bikes[0].spd:.1f}. Map spots, trackers and prices where known.', 'Motorbikes', [shown('Burnished Alvino') + f'<p class="lead">The fastest motorbike is {esc(the(bikes[0].n, "the "))}, rated {bikes[0].spd:.1f}, before {esc(bikes[1].n)} ({bikes[1].spd:.1f}) and {esc(bikes[2].n)} ({bikes[2].spd:.1f}). {nr} of {len(bikes)} bikes have a rating.</p>' + MOVES, '<h2>Fastest first</h2>' + ranked(bikes, False) + '<h2>With pictures</h2>' + pictures([m for m in bikes if m.cut or m.ph])], [CARS_AT], ('/#cars/2', 'Filter this list in the app'), hero_art('Burnished Alvino', 'Ranked, with map spots', [(str(len(bikes)), 'bikes'), (fig(bikes[0].spd), 'top speed rating')], 'Motorbikes in GTA 6'))
    hel, pla = ([m for m in M if m.cn == k] for k in ('Helicopters', 'Planes')); air = hel + pla; l = lambda q: rows([row(car_url(m), car_pic(m), m.n, up(names_of([a for a, _ in collections.Counter(p.a for p in m.pts).most_common(3)])) + ('' if len({p.a for p in m.pts}) < 4 else ' and more'), plural(len(m.pts), 'spot')) for m in q], True)
    page('/helicopters-and-planes/', 'GTA 6 Helicopter and Plane Locations on a Map', f'Where to find helicopters and planes in GTA 6: {len(air)} models on the map, from the Buckingham Maverick to the P-996 LAZER fighter jet.', 'Helicopters and planes', [shown('Black Dragon Maverick') + f'<p class="lead">{len(hel)} helicopters and {len(pla)} planes are on our map. Nobody in the game buys aircraft, so take them to fly. Ratings and trackers are mostly not known.</p>', side('<h2>All spots</h2>', state([p for m in air for p in m.pts], 'Map of Leonida with every helicopter and plane marked')), rest('<h2>Helicopters</h2>', l(hel), '<h2>Planes</h2>', l(pla))], [CARS_AT], ('/#cars/9', 'Filter this list in the app'), dict(hero_art('Black Dragon Maverick', 'Where they stand', [(str(len(hel)), 'helicopters'), (str(len(pla)), 'planes')], 'Helicopters and planes in GTA 6'), fly=1), True, True)

# ---------- cards ----------
SETS = [c for c in META['cats'] if c[2] == 'cards']; cover = lambda c: CUT['sets'].get(c) or next(p.ph for p in OF[c] if p.ph and not p.by)
def place_row(p, name=None, small='', right='', pic=True, link='Show on the live map', extra=''):
    """A place in a list: photo, name, area, and behind a button how to find it."""
    a = p.a or up(where(p)); t = [up(p.tip)] if p.tip else []; l = landmark(p) if not p.by else f'next to {p.by}'
    return f'<div class="r{"" if pic else " nl"}">{pin_pic(p) if pic else ""}<span><b>{esc(name or p.n)}</b><small>{esc(small + a)}</small></span>{f"<u>{esc(right)}</u>" if right else ""}</div>{extra}<details><summary>Where exactly?</summary><div data-nosnippet>{"".join(f"<p>{esc(x)}</p>" for x in t)}<p>{esc(up(where(p)))}{", " + esc(l) if l else ""}.</p></div><p><a class="go1" href="/#pin/{esc(p.k)}">{link}</a></p></details>'
def cards():
    tot = sum(len({p.n for p in OF[c[0]]}) for c in SETS); photo = sum(bool(p.ph and not p.by) for c in SETS for p in OF[c[0]]); base = MON['types']['cards']; crumb = [('/cards/', 'Cards')]
    for i, (c, name, _) in enumerate(SETS):
        l = OF[c]; n = len({p.n for p in l}); t = MON['types'].get(c); areas = collections.Counter(p.a for p in l).most_common(4); title = next(x for x in (f'{name}: All {n} Card Locations in GTA 6', f'{name}: All {n} GTA 6 Card Locations', f'{name}: All {n} Card Locations') if len(x) <= 62)
        price = f'{t["l"]} {span(t["min"], t["max"])}. {t["note"]}' if t else 'We have no price for this set yet. ' + base['note']; colours = [k for k, _ in collections.Counter(p.n.split(' - ')[-1] for p in l).most_common()]; people = len({p.n.rsplit(' - ', 1)[0] for p in l}); two = len(l) - n
        desc = fit([f'Where to find all {n} {re.sub("^The ", "", name)} cards in GTA 6: the area of each on a map, with photos and hints for most.', 'With what they sell for.' if t else '', 'Free, unofficial fan map.'])
        lead = f'The {re.sub("^The ", "", name)} set has {n} cards' + (f': {people} names in {len(colours)} versions' if len(colours) > 1 else '') + f'. {"Most are" if sum(c for _, c in areas[:3]) * 2 > len(l) else "Look for example"} in {names_of([a for a, _ in areas[:3]])}.' + (f' {word(two).capitalize()} card has two places, so the map shows {len(l)}.' if two else '')
        prev, nxt = SETS[i - 1], SETS[(i + 1) % len(SETS)]
        page(f'/cards/{slug(name)}/', title, desc, name, [f'<div class="pic shot">{img("p/" + cover(c), "A card or place from the set " + name, False)}</div>' + facts([('Cards', n, ''), *([('Versions', len(colours), '')] if len(colours) > 1 else []), (t['l'] if t else 'Sells for', (f'${t["max"]:,}' if t['min'] is None or t['min'] == t['max'] else f'${t["min"]:,}–{t["max"]:,}') if t else 'Not known', '#ffd23f' if t else '')]) + f'<p class="lead">{esc(lead)}</p><p>{esc(price)}</p>',
            side('<h2>All on one map</h2>', state(l, f'Map of Leonida with the {len(l)} places of the set {name}')), rest(f'<h2>All {n} cards</h2><p class="dim">The hints stay closed until you open them.</p>', rows([place_row(p, p.n.rsplit(' - ', 1)[0], p.n.rsplit(' - ', 1)[1] + '. ' if len(colours) > 1 else '') for p in sorted(l, key=lambda p: norm(p.n))]), '<h2>Other sets</h2>', links([(f'/cards/{slug(q[1])}/', q[1]) for q in (prev, nxt)] + [('/cards/', 'All 18 sets')]))], crumb, (f'/#set/{c}', 'Show this set on the map'), dict(ph=cover(c), at=(l[0].x, l[0].y), kick='GTA 6 collectible cards', f=[(str(n), 'cards'), (len(colours) > 1 and str(len(colours)), 'versions')]), True)
    page('/cards/', f'GTA 6 Collectible Cards: All {tot} Locations on a Map', f'All {tot} GTA 6 collectible cards in {len(SETS)} sets on a map, with the area, a photo or hint for most, and what they sell for. Tick them off as you go.', 'Collectible cards', [f'<div class="pic shot">{img("p/" + cover("cards-narcos"), "Vice City Narcos card in GTA 6", False)}</div>' + facts([('Cards', tot, ''), ('Sets', len(SETS), ''), ('Best card', '$8,500', '#ffd23f')]) + f'<p class="lead">GTA 6 has {tot} collectible cards in {len(SETS)} sets. Every one is on our map, {photo} places with a photo. You need 15 complete sets for 100%, and 3 for the trophy.</p><p>{esc(base["note"])}</p>',
        side('<h2>All on one map</h2>', state([p for c in SETS for p in OF[c[0]]], f'Map of Leonida with all {tot} collectible cards')), rest('<h2>The 18 sets</h2>', rows([row(f'/cards/{slug(c[1])}/', im('p/' + cover(c[0]), c[1]), c[1], 'For example in ' + names_of([a for a, _ in collections.Counter(p.a for p in OF[c[0]]).most_common(2)]), str(len({p.n for p in OF[c[0]]})), True) for c in SETS]), '<p>No exact hint for a card? They are often on tables, counters, shelves and corkboards indoors, or on phone boxes and toolboxes outside.</p>')], go=('/#set/cards', 'Show cards on the map'), art=dict(ph=cover('cards-narcos'), at=(-900, 900), kick='Every location on one map', f=[(str(tot), 'cards'), (str(len(SETS)), 'sets'), ('$8.5k', 'best card')], t='GTA 6 collectible cards'), two=True)

# ---------- secrets. The intro may say what and where, never how ----------
SECRET = {
 'Portal to 2002 Vice City': ('GTA 6 Portal to 2002 Vice City: Location and Steps', 'Where the portal to 2002 Vice City is in GTA 6: the start, all 12 substations in order and the last stop on one map. Steps stay hidden until you tap.', 'A hidden way back to the Vice City of 2002. It starts at a radio tower in Key Lento, goes to 12 power substations in a fixed order and ends at a power station east of Hamlet: 14 stops across the state.'),
 'UFO abduction': ('GTA 6 UFO Location: How to Get Abducted', 'Where to see the UFO in GTA 6: two spots on the map, the right time of night and what you get. The steps stay hidden until you tap.', 'Some nights an empty car with flashing lights stands by the road, and something waits in the woods. Two places are on our map. It does not happen every night.'),
 'Skunk Ape': ('GTA 6 Skunk Ape Location: Where the Hunt Starts', 'Where the Skunk Ape hunt starts in GTA 6, where to search the swamp, and what the jobs pay. With a map, steps hidden until you tap.', 'The Skunk Ape is the Bigfoot of Leonida. The hunt starts at a bar in Hamlet and leads into the swamp around Cottonmouth Lake.'),
 'Giant crab': ('GTA 6 Giant Crab Location and Safe Codes', 'Where the giant crab is in GTA 6: the research station and the boathouse on the map, what you get, and the safe codes hidden until you tap.', 'A research station in the swamp of Mariana County has bred something far too big. The lab and its boathouse stand close together, each with a safe.'),
 'Ghost ship and the Cursed Knife': ('GTA 6 Ghost Ship and Cursed Knife Location', 'Where to find the ghost ship and the Cursed Knife in GTA 6: lighthouse, island and wreck on the map, the time of night and what to bring.', 'After dark a ghost ship can be found off Little Hardin Island. Three places belong to it: a lighthouse, a ruin on a small island and a wreck with the Cursed Knife.'),
 'President Russo conspiracy': ('GTA 6 Presidential Bunkers: President Russo Conspiracy', 'Where the President Russo conspiracy starts in GTA 6, both presidential bunkers on the map and what you get. Steps hidden until you tap.', 'A man at a memorial in Downtown Vice City believes in a conspiracy. His trail leads to two old presidential bunkers, one on an island in the north and one near Big Pine.'),
 'Code 7304 and the cabin': ('GTA 6 Code 7304: All Four Digits and the Cabin', 'Where the four digits of code 7304 are hidden in GTA 6, on one map, and what waits in the cabin at Lake Tallaloko. Steps hidden until you tap.', 'Four landmarks each hide one digit of a code. The code opens a cabin at Lake Tallaloko, and what is inside is worth more than most robberies.'),
 'The literal Easter egg': ('GTA 6 Literal Easter Egg Location: the Radio Mast', 'Where the literal Easter egg is in GTA 6: on top of a radio mast near Bluegrass. With map, photo and tips hidden until you tap.', 'Somebody hid a real egg for people who look for Easter eggs. It lies in a nest on top of the tall radio mast at Bluegrass.'),
 'Marbelle Hotel': ('GTA 6 Marbelle Hotel: the Haunted Hotel in Crosstown', 'Where the haunted Marbelle Hotel is in GTA 6 and what can be found inside. With map and photo, details hidden until you tap.', 'An abandoned hotel in the south of Crosstown, best visited at night. Expect mannequins, whispers and doors that open by themselves.'),
 'Mario and Luigi caps': ('GTA 6 Mario and Luigi Caps: Where to Find Them', 'Where to find the Mario and Luigi caps in GTA 6: the paper mill ruins on the map. How it works stays hidden until you tap.', 'Two caps marked J and L, a nod to two famous plumbers. They are at the paper mill ruins in Lummox County.'),
 'Hyde Island manhunt': ('GTA 6 Hyde Island: the Manhunt and What You Get', 'Where Hyde Island is in GTA 6, what happens there and what the manhunt pays. With a map, steps hidden until you tap.', 'A small island at the top of the map where somebody hunts people. You need a boat to get there.'),
 'Capri pentagram': ('GTA 6 Pentagram Location in Capri', 'Where the pentagram is in GTA 6: an abandoned warehouse near Tortoise Lake in Capri. With a map, steps hidden until you tap.', 'An abandoned warehouse near Tortoise Lake in Capri has a pentagram on its floor. Our position is approximate.'),
 'Killer Karen': ('GTA 6 Killer Karen Location: Lake Bonner', 'Where the Killer Karen mystery is in GTA 6: around Lake Bonner in Waning Sands. With a map, the steps stay hidden until you tap.', 'A dark mystery around Lake Bonner in Waning Sands. Come after midnight. Our position is approximate.'),
 'Free Truffade Thrax': ('Free Thrax in GTA 6: All 15 No Flusher Tag Locations', "Scan 10 of the 15 No Flusher tags in Vice Beach to get Andrew Node's Thrax in GTA 6. All tags on one map, with the area of each.", "Andrew Node's Thrax is the fastest car we have a rating for, and you can have it for free. First scan any 10 of the 15 No Flusher tags in Vice Beach."),
 'Fast & Furious car': ('GTA 6 Fast and Furious Car: Green Penumbra Location', "Where the green Fast and Furious car is in GTA 6: the '97 Penumbra FF on Vespucci Island. With map and photo, open from the start.", 'A green Penumbra FF, a nod to a certain film about street racers, stands on Vespucci Island. You can go there from the start of the game.'),
 'Free Pixel Elegy in Capri': ('GTA 6 Free Pixel Elegy: Location in Capri', 'Where the free Annis Pixel Elegy is in GTA 6: a construction site by the pier in Capri. With a map, steps hidden until you tap.', 'A construction site by the long pier in Capri hides a whole car: the Annis Pixel Elegy. You need a tool from Chapter 3. Our position is approximate.'),
 'Capital Offense': ('GTA 6 Capital Offense Trophy: Where the Car Is', 'Where to get the hidden Capital Offense trophy in GTA 6: Sunrise Premium Autos on the map. How it works stays hidden until you tap.', 'A hidden trophy that you get at a car dealer in Southside, Vice City. You need the Key Cloner from Chapter 3.'),
 'Vercetti Estate': ("GTA 6 Vercetti Estate: Tommy's Old Mansion", "Where the Vercetti Estate is in GTA 6: the mansion of Tommy Vercetti from the 2002 game, on Starfish Island. With map and photo.", "Tommy Vercetti's mansion from the 2002 game is back. It stands on Starfish Island, between Vice City and Vice Beach."),
 'Circles of Hell': ('GTA 6 Circles of Hell: Where the Hell Van Starts', 'Where Circles of Hell starts in GTA 6: a run-down house in Port Gellhorn, on the map. What you get is listed, the steps stay hidden until you tap.', 'Some strange metal fans in Port Gellhorn know a campsite that is far too hot. It starts at a run-down yellow house, at night and without your partner.'),
 'The Final Flush': ("GTA 6 The Final Flush: the Don't Flush Mystery", "Where The Final Flush leads in GTA 6: the posters, the doctor and the sewage plant on one map. The steps stay hidden until you tap.", "Handwritten posters in public toilets ask you not to flush. Somebody is behind them, and he needs a driver."),
 'The bunker on the Frampton Islands': ('GTA 6 Frampton Islands Bunker: Where the Door Is', 'Where the locked bunker on the Frampton Islands is in GTA 6, with a map. When it opens and what is inside stays hidden until you tap.', 'A locked bunker door on a small island group in the far north. It belongs to the mystery around the toilet posters.'),
 'Mushroom trip': ('GTA 6 Mushroom Trip: Location at Lake Tallaloko', 'Where the mushroom trip starts in GTA 6: a camp at Lake Tallaloko, on the map. You get more stamina for good. Steps hidden until you tap.', 'A camp without a name on the east shore of Lake Tallaloko. What lies in one of its containers takes you far away, and it makes you fitter for good.'),
 'Mutated strawberry': ('GTA 6 Mutated Strawberry: Stamina Boost Location', 'Where to get the mutated strawberry in GTA 6: the job flyer and the farm on the map. A little more stamina for good. Steps hidden until you tap.', 'A crop dusting job in Hamlet goes a little wrong, and something on the farm tastes better than it should.'),
 'Health boost in the radar base': ('GTA 6 Health Boost: Mill Station Radar Base', 'Where a lasting health boost lies in GTA 6: the Mill Station Radar Base in Grassrivers, on the map. The exact spot stays hidden until you tap.', 'Someone left an experiment in the Mill Station Radar Base in Grassrivers. It gives one of your two characters more health for good.'),
 'Iguana shooting bet': ('GTA 6 Iguana Shooting Bet: Three Locations', 'Where three men bet on shooting iguanas in GTA 6: the places where players met them, on one map. How it goes stays hidden until you tap.', 'Three men who call themselves ecologists shoot iguanas in the wild and take bets. They are not always there. Players met them in three places.'),
 "Vanessa's laptop and the pink Growler": ("GTA 6 Vanessa's Laptop: the Free Pink Growler", "Where Vanessa's laptop and the pink Pfister Growler are in GTA 6, on the map. A free car and a free garage. Steps hidden until you tap.", "Vanessa's laptop in the Vice City apartment has a password. Behind it waits a free pink sports car, together with its garage."),
 '1010 murals and the Cheetah': ('GTA 6 1010 Murals: All 5 Locations and the Cheetah', 'All five 1010 murals in GTA 6 on one map, and the garage with the Cheetah 1010. Tick them off as you go. The steps stay hidden until you tap.', 'Five huge murals in Vice City are signed 1010. Find them all and an artist gives you his own Cheetah, from Chapter 3 on.'),
 'Peewees billboards': ('GTA 6 Peewees Billboards: All 4 and the Prize', 'All four Peewees billboards in GTA 6 on one map, and what you win: a shirt and a cap for both characters. The answer stays hidden until you tap.', 'Peewees hides a riddle on four billboards across the state. The prize is a shirt and a cap, and free food when you wear both.'),
 'Missing tourists': ('GTA 6 Missing Tourists: All Clues in Port Gellhorn', 'All places of the missing tourists case in GTA 6, on one map of Port Gellhorn. What you find there stays hidden until you tap.', 'Tourists have gone missing around the Starlet Motel in Port Gellhorn. The police do not seem to care, so Jason can look for them.'),
 'Pet cemetery and the black cat': ('GTA 6 Pet Cemetery and Black Cat: Grayson', 'Where the black cat and the pet cemetery are in GTA 6: Grayson and the woods south of it, on the map. Steps hidden until you tap.', 'In the evening a black cat walks through Grayson, and it wants to show you something in the woods south of town.'),
 'The voice on the cell tower': ('GTA 6 Cell Tower on Manifest Mountain: the Voice', 'Where the talking cell tower is in GTA 6, above Manifest Canyon, and the garage it leads to, both on the map. Steps hidden until you tap.', 'A loudspeaker on the cell tower above Manifest Canyon wants you to leave. Come back later and it leads to an off-road truck.'),
 'Cool Dog on a jet ski': ('GTA 6 Cool Dog: the Dog on a Jet Ski', 'Where players met Cool Dog, the dog on a jet ski, in GTA 6: the eight beaches he takes you to, on one map. How to make him come stays hidden until you tap.', 'Far out at sea, swimmers in trouble are sometimes rescued by a dog on a jet ski. He takes them to one of eight beaches.'),
 'Scarface at the Sunlite Motel': ('GTA 6 Scarface Easter Egg: the Sunlite Motel', 'Where the Scarface scene is in GTA 6: the Sunlite Motel in Ocean Beach, on the map, with the right time of day. Steps hidden until you tap.', 'Around noon something bad happens in a room of the Sunlite Motel on Shore Drive, just as in a famous film. A special gun is left behind.'),
 "Dexter's kill room": ("GTA 6 Dexter Easter Egg: the Kill Room in Key Lento", "Where the kill room from a famous TV series is in GTA 6: a beach house in Key Lento, on the map. How to get in stays hidden until you tap.", "A beach house in Key Lento has a room wrapped in plastic. Fans of a certain TV series from Miami will know why."),
 'Baby turtles in the drain': ('GTA 6 Ninja Turtles Easter Egg: the Storm Drain', 'Where the four small turtles are in GTA 6: a storm drain north of Millport, on the map. What to do there stays hidden until you tap.', 'After dark, four small turtles, green slime and pizza boxes can be found in a storm drain north of Millport.'),
 'Haymarket elevator': ('GTA 6 Haymarket Elevator: a Scare in Ocean Beach', 'Where the haunted elevator is in GTA 6: the Haymarket building in Ocean Beach, on the map. What to do stays hidden until you tap.', 'One of the two elevators in the Haymarket building in Ocean Beach is taped off. The other one works, and at night that may be worse.'),
 'Domestobot': ('GTA 6 Domestobot: Robot Location in Balsero', 'Where the Domestobot is in GTA 6: a workshop under the highway in Balsero, on the map. How to get what it guards stays hidden until you tap.', 'A robot in a workshop under the highway in Balsero, close to Salton, has kept something safe for years. It is easily offended.'),
 'Hunt the giant crab': ('GTA 6 Karkinos: Where to Hunt the Giant Crab', 'Where the giant crab lives in GTA 6 after the lab, on the map, and what Bret pays for it. How to do it stays hidden until you tap.', 'After the crab lab, the giant crab lives on. Bret pays more than $20,000 for it if you bring it in good condition.'),
 'Kitty Litter labs': ('GTA 6 Kitty Litter Labs: 20 Locations on a Map', 'Hidden drug labs in GTA 6 on one map, each with a hint, and what they pay. From Chapter 3. The steps stay hidden until you tap.', 'Hidden drug labs, most of them in and around Vice City. Each one you wreck pays $2,000 to $3,000, and there is a last job when enough are gone.'),
 "Moses' seven cars": ("GTA 6 Moses' Seven Cars: Locations and Reward", "Where the seven cars for Moses are in GTA 6, on one map with a tick list, and the free Sultan you get for them. Steps hidden until you tap.", "Moses at Watkins Auto Parts in Port Gellhorn wants seven certain cars in Chapter 2. When he has them all, he has something for you."),
 'Ocean View Hotel': ('GTA 6 Ocean View Hotel: In The Beginning Trophy', 'Where the Ocean View Hotel from Vice City is in GTA 6, and what you can get on its rooftop. With a map, details hidden until you tap.', 'The hotel where the 2002 game began is back in Ocean Beach. Its rooftop bar holds a small surprise, reported from Chapter 4.')}
ICONIC = {'Portal to 2002 Vice City': 'Pelican Valley Observation Tower', 'Vercetti Estate': 'Vercetti Estate', 'Code 7304 and the cabin': 'The Monument of Leonidan Supremacy', 'Ghost ship and the Cursed Knife': 'St. Lucia Lighthouse', 'UFO abduction': 'Hoffman Observatory', 'Skunk Ape': "Swampy Sal's Sign"}; assert all(f"'{k}'" in INDEX or f'"{k}"' in INDEX for k in ICONIC)
def face(g):
    """The photo for this secret, what is on it, and whether it is the place itself. Without a fitting photo: nothing, the map is used."""
    k = next((k for k in PH['marks'] if k[2] == ICONIC.get(g['t'])), None); pins = [BY[k] for k in g['p']]
    if k: d = min(math.hypot(k[0] - p.x, k[1] - p.y) for p in pins); return k[3], k[2] + ('' if d < 50 else f', {dist(d)} from {"the place" if len(pins) == 1 else "the nearest place"}'), d < 50
    p = next((p for p in pins if p.ph), None)
    return (p.ph, p.by + ', next to the place' if p.by else PLAIN(SHORT(p.n)), not p.by) if p else (None, '', False)
SHORT = lambda n: re.sub(r'^(Vice City Portal|UFO Abduction|Skunk Ape|Giant Crab|Presidential Bunkers|Haunted Marbelle Hotel|Ghost Ship|Curiosities|Landmarks|No Flusher Tags?)[: ]+', '', re.sub(r': \d\d\. ', ': ', n)); PLAIN = lambda n: n[1:-1] if n.startswith('(') and n.endswith(')') else n
def secrets():
    assert {g['t'] for g in GUIDE} == set(SECRET); crumb = [('/secrets/', 'Secrets')]
    for i, g in enumerate(GUIDE):
        t = g['t']; title, desc, intro = SECRET[t]; pins = [BY[k] for k in g['p']]; f, what, real = face(g); m = MON['secrets'].get(t); num = bool(g['o'] or g.get('n')); tags = pins[:-1] if g.get('n') else pins; area = names_of(list(dict.fromkeys(p.a for p in pins))[:3])
        near = close('secret-' + slug(t), tags, f'Map: {t} in {area}', num); assert f or near, t
        head = (f'<div class="pic shot">{img("p/" + f, what.split(",")[0] + " in GTA 6", False)}</div><p class="cap">{esc(what)}</p>' if f else f'<div class="pic shot">{img(f"m/secret-{slug(t)}.webp", f"Map: {t} in {area}", False)}</div>') + facts([('When', g['w'], '#6a3fd6'), ('You get', g['r'], '#ffd23f')]) + f'<p class="lead">{esc(intro)}</p>'
        steps = tip(f'Show {"the step" if len(g["h"]) == 1 else "all " + str(len(g["h"])) + " steps"}', g['h']) + (tip('What it is worth', [f'{up(span(*m[:2]))}. {m[2]}']) if m else '')
        car = BYN.get(g.get('c')) or next((q for p in pins for q in M if p.c == 'standout-vehicles' and q.s == slug(p.n)), None) or next((q for q in M if q.one.get('g') == t), None)
        if car: worth = sale(car, True) or (m and span(*m[:2])); steps += (tip('How to take the car', TIPS['names'].get(car.n)) if car.n in TIPS['names'] else '') + '<h2>The car</h2>' + rows([row(car_url(car), car_pic(car), car.n, TR[car.tr][0] + (f'. Sells for {worth}' if worth else '') + ('. ' + up(REG) if car.est else ''), fig(car.spd), True)])
        def stop(j, p): l = next((k for k in (landmark(p),) if k), ''); return f'<div class="r nl"><span><b>{f"{j}. " if num else ""}{esc(PLAIN(SHORT(p.n)))}</b><small>{esc(spot(p, ": "))}{", " + esc(l) if l else ""}</small></span><a class="go1" href="/#pin/{esc(p.k)}">Map</a></div>' + (f'<details><summary>A closer hint</summary><div data-nosnippet><p>{esc(up(p.tip))}</p></div></details>' if p.tip and p.g != 'build' else '')
        lst = f'<h2>{"The stops, in order" if g["o"] else g["k"] if g.get("n") else "The place" if len(pins) == 1 else "The places"}</h2>' + ((f'<p>You need {g["n"]} of these {len(tags)}. Any will do.</p>' if g['n'] < len(tags) else f'<p>You need all {len(tags)}, in any order.</p>') if g.get('n') else '') + rows([stop(j, p) for j, p in enumerate(tags, 1)])
        seen = {f}; more = [p for p in pins if p.ph and not p.by and not (p.ph in seen or seen.add(p.ph))][:6]; pics = '<h2>What to look for</h2>' + ''.join(f'<figure>{img("p/" + p.ph, PLAIN(SHORT(p.n)) + " in GTA 6")}<figcaption class="cap">{esc(PLAIN(SHORT(p.n)))}</figcaption></figure>' for p in more) if more else ''
        nxt = [GUIDE[(i + d) % len(GUIDE)] for d in (1, 2, 3)]
        page(f'/secrets/{slug(t)}/', title, desc, t, [head, side('<h2>Where it is</h2>', near if f else '', state(tags, f'Map of Leonida: {t}, {area}', bool(g['o']))), rest('<h2>How it works</h2>', '<p class="dim">Spoilers. Nothing is shown until you open it.</p>', steps, lst, pics, '<h2>More secrets</h2>', links([(f'/secrets/{slug(q["t"])}/', q['t']) for q in nxt] + [('/secrets/', f'All {len(GUIDE)}')]))], crumb, (f'/#need/{i}' if g.get('n') else f'/#secret/{i}', 'Tick them off on the map' if g.get('n') else 'Show it on the live map'), dict(ph=f if real else None, at=(pins[0].x, pins[0].y), kick='A GTA 6 secret', f=[(plural(len(tags), 'place'), 'on the map'), (plural(len(g['h']), 'step'), 'hidden until you ask')]), True)
    eggs = [p for p in OF['easter-eggs'] if not any(p.k in g['p'] for g in GUIDE)]; f = face(next(g for g in GUIDE if g['t'] == 'Vercetti Estate'))
    page('/secrets/', f'GTA 6 Easter Eggs and Secrets: {len(GUIDE)} Step-by-Step Guides', f'{len(GUIDE)} GTA 6 secrets on the map: UFO, Skunk Ape, ghost ship, the portal to 2002 and more. The steps stay hidden until you ask for them.', 'GTA 6 secrets', [f'<div class="pic shot">{img("p/" + f[0], f[1] + " in GTA 6", False)}</div><p class="cap">{esc(f[1])}</p><p class="lead">{len(GUIDE)} secrets and Easter eggs, each with a map, the right time and what you get. The steps are spoilers, so they stay closed until you open them.</p>',
        rows([row(f'/secrets/{slug(g["t"])}/', im('p/' + face(g)[0], face(g)[1] + ' in GTA 6') if face(g)[0] else im(f'm/secret-{slug(g["t"])}.webp', 'Map of the place'), g['t'], f'{g["w"]}. {names_of(list(dict.fromkeys(BY[k].a for k in g["p"]))[:2])}') for g in GUIDE], True) + '<h2>Other odd places</h2><p>No full guide for these yet, only the spot.</p>' + rows([place_row(p, PLAIN(SHORT(p.n)), pic=False) for p in eggs], True) + links([('/door-codes/', 'Door codes'), ('/unique-weapons/', 'Unique weapons'), ('/hidden-cash/', 'Safes and hidden cash')])], go=('/#secrets', 'Open in the live map'), art=dict(ph=f[0], at=(-1500, -3500), kick='Easter eggs, step by step', f=[(str(len(GUIDE)), 'secrets'), ('Steps', 'hidden until you ask')], t='GTA 6 secrets'))

# ---------- money ----------
PIN = lambda p: f'<a href="/#pin/{esc(p.k)}">{esc(p.n)}</a>'; SEC = lambda p: esc(p.pay[3]) or DASH
def takes(l): return table(['Place', 'You get', 'Security'], [[PIN(p) + f'<small>{esc(p.a or where(p))}</small>', PR(span(*p.pay[:2])), SEC(p)] for p in sorted((p for p in l if p.pay and p.pay[2] in 'tkv'), key=lambda p: (-p.pay[1], p.n))])
BEFORE = lambda s: re.sub(', (after|with) .*', '', s)  # the chapter without the name of the mission
def rules(t): return (f'<p><b>From when?</b> {esc(up(BEFORE(t["from"])))}.</p>' + (tip('Which mission opens it', [up(t['from']) + '.']) if BEFORE(t['from']) != t['from'] else '') if t.get('from') else '') + ''.join(f'<p><b>{a}</b> {esc(up(t[k]))}.</p>' for a, k in ( ('What do I need?', 'needs'), ('Again?', 'again')) if t.get(k)) + ('<p>The bills are marked. Sell them to a fence, for less than the full sum.</p>' if t.get('marked') else '')
def jobs(l): return table(['Job', 'Pays'], [[f'{esc(h[0])}<small>{f"Chapter {h[1]}. " if h[1] else ""}{esc(h[4])} {esc(h[5])}{"" if h[6] else " Guides disagree."}</small>', PR(span(h[2], h[3]) + ('+' if h[3] is None else ''))] for h in sorted(l, key=lambda h: -(h[3] or h[2] or 0))])
PART = {'stash:-1872:7022': 'Code 7304 and the cabin', 'stash:-4000:-4130': 'Giant crab'}  # a stash behind the door of a secret
def money():
    assert set(PART) <= set(BY) and set(PART.values()) <= set(SECRET)
    T = MON['types']; pay = [('/heists-and-robberies/', 'What pays best')]; banks = [p for p in OF['banks'] if p.pay]; vault, small = [[p for p in banks if (p.pay[2] == 'v') == v] for v in (True, False)]; no = [p for p in OF['banks'] if not p.pay]; assert len(banks) == 22 and len(vault) == 8
    lo, hi = min(p.pay[0] for p in small), max(p.pay[1] for p in small); best = max(vault, key=lambda p: p.pay[1])
    page('/banks/', f'GTA 6 Bank Locations: {len(banks)} Robberies, {len(vault)} Vaults, Payouts', f'The {len(banks)} GTA 6 banks we know you can rob, on one map: {len(vault)} big vaults and {len(small)} small banks, with payout, security level and what you need.', 'Banks to rob', [f'<div class="pic shot">{img("p/" + best.ph, best.n + ", a bank in GTA 6", False)}</div>' + facts([('Banks', len(banks), ''), ('Vaults', len(vault), ''), ('Most money', usd(best.pay[1]), '#ffd23f')]) + f'<p class="lead">We know {len(banks)} banks that you can rob. {len(vault)} have a big vault that holds {usd(min(p.pay[0] for p in vault))} to {usd(best.pay[1])}. The other {len(small)} bring {usd(lo)} to {usd(hi)} from the tellers and the office safe.</p>',
        side('<h2>All on one map</h2>', state(banks, f'Map of Leonida with {len(banks)} banks')), rest('<h2>Vaults</h2>', takes(vault), rules(T['vault']), f'<p>{esc(T["vault"]["note"])}</p>', '<h2>Small banks</h2>', takes(small), rules(T['banks']), tip('How to do it', TIPS['types']['banks']), f'<p>{names_of([p.n for p in no])} in {names_of([p.a for p in no])} is on the map too, but we do not know if it can be robbed.</p>' if no else '', '<h2>With pictures</h2>', rows([row('/#pin/' + p.k, pin_pic(p), p.n, p.a or up(where(p)), f'{usd(p.pay[1])}') for p in sorted(banks, key=lambda p: -p.pay[1]) if p.ph]))], pay, ('/#set/banks', 'Show banks on the map'), dict(ph=best.ph, at=(best.x, best.y), kick='Where they are and what they pay', f=[(str(len(banks)), 'banks'), (str(len(vault)), 'vaults'), ('$205k', 'most money')], t='GTA 6 banks to rob'), True)
    jew, loan, pawn, ill, comp = (OF[c] for c in ('jewelry-stores', 'payday-loans', 'pawn-shops', 'illegal-operations', 'criminal-compounds')); kinds = [('Bank vaults', 'vault', '/banks/', len(vault)), ('Small banks', 'banks', '/banks/', len(small))] + [(n, k, '#' + k, sum(bool(p.pay) for p in OF[k])) for n, k in (('Illegal operations', 'illegal-operations'), ('Criminal compounds', 'criminal-compounds'), ('Jewelry stores', 'jewelry-stores'), ('Payday loans', 'payday-loans'), ('Pawn shops', 'pawn-shops'))] + [('Towable ATMs', 'towable-atms', '#towable-atms', len(OF['towable-atms']))]
    chap = lambda s: (next(iter(re.findall(r'Chapter \d', s or '')), None) or ('Not known' if not s else 'From the start' if 'From the start' in s else 'With the story')).replace(' ', '\u00a0'); buy = [f for f in MON['fences'] if 'cars' not in f[2]]
    sec = lambda k, name, l: f'<h2 id="{k}">{name}</h2><p>{esc(T[k]["note"])}</p>' + (takes(l) if l else '') + rules(T[k]) + tip('How to do it', TIPS['types'].get(k, []))
    page('/heists-and-robberies/', 'GTA 6 Best Ways to Make Money: What Everything Pays', 'What GTA 6 robberies, heists, cars and side jobs pay, in tables you can check: the range, what you need first and where each place is on the map.', 'What pays best', [f'<div class="pic shot">{img("p/" + jew[0].ph, jew[0].n + ", a jewelry store in GTA 6", False)}</div><p class="lead" style="margin-top:16px">What you can earn in GTA 6, and where. The amounts come from guides, players and open map data, compared on 22 December 2026. Your game can differ, and where guides disagree we say so.</p><h2>Robberies at a glance</h2>' + table(['Target', 'Usually pays', 'Opens'], [[f'<a href="{u}">{n}</a><small>{c} on the map with a payout</small>' if k != 'towable-atms' else f'<a href="{u}">{n}</a><small>{c} on the map</small>', PR(span(T[k]['min'], T[k]['max'])), chap(T[k].get('from'))] for n, k, u, c in kinds]) + '<p>Cars bring up to about $30,000 each: <a href="/best-cars-to-sell/">best cars to sell</a>. Loose cash lies around too: <a href="/hidden-cash/">safes and hidden cash</a>.</p>',
        f'<h2>Story heists</h2><details class="tip"><summary>Show heists and their pay (story spoilers)</summary><div data-nosnippet>{jobs(MON["heists"])}</div></details>' + sec('jewelry-stores', 'Jewelry stores', jew) + sec('payday-loans', 'Payday loans', loan) + sec('pawn-shops', 'Pawn shops', pawn) + sec('illegal-operations', 'Illegal operations', ill) + sec('criminal-compounds', 'Criminal compounds', comp) + sec('towable-atms', 'Towable ATMs', []) + '<p><a class="go1" href="/#set/towable-atms">Towable ATMs on the live map</a></p>'
        + '<h2>Side jobs and other paid work</h2><details class="box"><summary>Show jobs and their pay (some spoilers)</summary><div data-nosnippet>' + jobs(MON['work']) + '</div></details><h2>Where to sell loot</h2>' + rows([f'<div class="r nl"><span><b>{esc(f[0])}</b><small>{esc(f[1])}. Buys {esc(names_of(f[2]))}</small></span></div><details><summary>When and how good</summary><div data-nosnippet><p>{esc(f[3])}. {esc(f[4])}</p></div></details>' for f in buy], True)], go=('/#cash', 'Open in the live map'), art=dict(ph=jew[0].ph, at=(jew[0].x, jew[0].y), kick='Heists, robberies, jobs, cars', f=[('$205k', 'best vault'), ('$47k', 'best gang raid'), ('$30k', 'best car')], t='What pays best in GTA 6'))
    stash = sorted(OF['stash'], key=lambda p: -(p.pay[1] if p.pay else 0)); safes = OF['safes']; hint = [p for p in safes if p.tip or p.note]; top = BY['safes:-7659:4686']; by = collections.defaultdict(list)
    for p in safes: by[p.a or min(TOWNS, key=lambda t: math.hypot(t[1] - p.x, t[2] - p.y))[0]].append(p)
    def safe(p): x = '. '.join(up(s).rstrip('.') for s in dict.fromkeys((p.note, p.tip)) if s); return f'<div class="r nl"><span><b>{esc(up(where(p)))}</b>{f"<small>{esc(x)}.</small>" if x else ""}</span><a class="go1" href="/#pin/{esc(p.k)}">Map</a></div>'
    page('/hidden-cash/', 'GTA 6 Safe Locations and Hidden Cash on a Map', f'{len(safes)} GTA 6 safes and {len(stash)} hidden stashes on the map, most with a hint. See what is inside where players wrote it down. Free and unofficial.', 'Safes and hidden cash', [f'<div class="pic shot">{img("p/" + top.ph, "An open wall safe in an office in GTA 6", False)}</div>' + facts([('Stashes', len(stash), ''), ('Safes', len(safes), ''), ('Best find', usd(stash[0].pay[1]), '#ffd23f')]) + f'<p class="lead">{len(stash)} stashes of cash, jewelry and drugs that players found, and {len(safes)} safes. The amount is what one player saw. It can be different for you.</p>' + tip('How to open a safe', TIPS['types']['safes'], False),
        side('<h2>Hidden stashes</h2>', state(stash, f'Map of Leonida with {len(stash)} hidden stashes')), rest('<h2>Hidden cash and loot</h2>', rows([place_row(p, p.n, right=usd(p.pay[1]) if p.pay else '', extra=f'<p class="x"><span>Part of a secret, you need a code first.</span><a class="go1" href="/secrets/{slug(PART[p.k])}/">{esc(PART[p.k])}</a></p>' if p.k in PART else '') for p in stash]), f'<h2>Safes by area</h2><p>{len(hint)} of {len(safes)} have a hint. Open an area to see them.</p>', ''.join(f'<details class="box"><summary>{esc(a)}: {plural(len(l), "safe")}</summary><div data-nosnippet>{rows([safe(p) for p in sorted(l, key=lambda p: not (p.tip or p.note))])}</div></details>' for a, l in sorted(by.items(), key=lambda q: (-len(q[1]), q[0]))))], pay, ('/#set/stash,safes', 'Show them all on the map'), dict(ph=top.ph, at=(top.x, top.y), kick='On one map, most with a hint', f=[(str(len(safes)), 'safes'), (str(len(stash)), 'stashes')], t='Safes and hidden cash in GTA 6'), True)

# ---------- other lists ----------
def grouped(l, show):
    by = collections.defaultdict(list)
    for p in l: by[p.a].append(p)
    return ''.join(f'<h3>{esc(a)} ({len(q)})</h3>' + rows([show(p) for p in q], True) for a, q in sorted(by.items(), key=lambda x: (-len(x[1]), x[0])))
def shot(p, what): return f'<div class="pic shot">{img("p/" + p.ph, what, False)}</div>'
def lists():
    l = OF['stunt-jumps']; f = next(p for p in l if p.ph and not p.by and 'Challenge' in p.tip); n = sum('Challenge' in p.tip for p in l); ask = lambda p: re.sub(r'^Challenge: ', '', p.tip)
    page('/stunt-jumps/', f'GTA 6 Stunt Jumps: All {len(l)} Locations on a Map', f'All {len(l)} GTA 6 stunt jumps on one map, with a photo for most and the challenge for {n}. See which are near you and tick them off as you land them.', 'Stunt jumps', [shot(f, 'A stunt jump in ' + f.a + ' in GTA 6') + f'<p class="lead" style="margin-top:16px">There are {len(l)} stunt jumps, and all are on our map. Many have a challenge, such as a backflip or a certain kind of vehicle. We know it for {n} of them.</p>', side('<h2>All on one map</h2>', state(l, f'Map of Leonida with {len(l)} stunt jumps')), rest('<h2>By area</h2>', grouped(l, lambda p: f'<a class="r" href="/#pin/{p.k}">{pin_pic(p)}<span><b>{esc(up(where(p)))}</b><small>{esc(ask(p)) if p.tip else "Challenge not known"}</small></span></a>'))], (), ('/#set/stunt-jumps', 'Show jumps on the map'), dict(ph=f.ph, at=(f.x, f.y), kick='Every one on the map', f=[(str(len(l)), 'jumps'), (str(n), 'challenges')], t='GTA 6 stunt jumps'), True)
    l = sorted(OF['unique-weapons'], key=lambda p: norm(p.n)); f = next(p for p in l if p.n.startswith('Convict')); page('/unique-weapons/', 'GTA 6 Unique Weapon Locations on a Map', f'{len(l)} spots for GTA 6 unique weapons on the map, most with a photo and a hint on how to reach them. Free, unofficial, with a tick list.', 'Unique weapons', [shot(f, f.n + ' in GTA 6') + f'<p class="cap">{esc(f.n)}</p><p class="lead">{len({p.n for p in l})} unique weapons at {len(l)} places on our map. Some lie around, some are sold in one shop only, and a few come from a job. We have no damage numbers, only where they are.</p>', side('<h2>All on one map</h2>', state(l, f'Map of Leonida with {len(l)} places of unique weapons')), rest('<h2>A to Z</h2><p class="dim">The hints stay closed until you open them.</p>', rows([place_row(p) for p in l]))], (), ('/#set/unique-weapons', 'Show weapons on the map'), dict(ph=f.ph, at=(f.x, f.y), kick='Where they are and how to get in', f=[(str(len({p.n for p in l})), 'weapons'), (str(len(l)), 'places')], t='GTA 6 unique weapons'), True)
    d, k, u = OF['doubloons'], OF['kenton-treasures'], OF['underwater']; f = k[0]; T = MON['types']; deep = lambda p: (re.findall(r'about (\d+) m under', p.tip) or [''])[0]
    page('/doubloons-and-wrecks/', f'GTA 6 Doubloons and Shipwrecks: All {len(d)} on the Map', f"All {len(d)} GTA 6 doubloons, {len(k)} of Kenton's wrecks and {len(u)} underwater finds on one map, with the depth for most and who pays best.", 'Doubloons and wrecks', [shot(f, "One of Kenton's treasures in GTA 6") + facts([('Doubloons', len(d), ''), ('Wrecks', len(k), ''), ('Each', '$200–400', '#ffd23f')]) + f'<p class="lead">All {len(d)} doubloons lie on the sea floor. Each brings {esc(T["doubloons"]["note"])}</p>', side('<h2>All doubloons</h2>', state(d, f'Map of Leonida with {len(d)} doubloons')), rest("<h2>Kenton's wrecks</h2>", f'<p>{usd(T["kenton-treasures"]["max"])} {esc(T["kenton-treasures"]["note"].replace("Per named", "per named"))}</p>', rows([place_row(p) for p in k]), '<h2>Doubloons by depth</h2>', grouped(sorted(d, key=lambda p: int(deep(p) or 999)), lambda p: f'<a class="r nl" href="/#pin/{p.k}"><span><b>{esc(up(where(p)))}</b><small>Doubloon on the sea floor</small></span><u>{deep(p) + " m deep" if deep(p) else ""}</u></a>'), '<h2>Other finds under water</h2><p>33 are needed for 100%.</p>', rows([place_row(p) for p in u]))], (), ('/#set/doubloons,kenton-treasures,underwater', 'Show them on the map'), dict(ph=f.ph, at=(f.x, f.y), kick='Treasure under water', f=[(str(len(d)), 'doubloons'), (str(len(k)), 'wrecks')], t='GTA 6 doubloons and wrecks'), True, True)
    l = [p for p in OF['cocaine-flamingos']]; f = next(p for p in l if p.ph == 'g-cocaine-flamingo-007.webp'); page('/cocaine-flamingos/', f'GTA 6 Cocaine Flamingo Locations: {len(l)} on the Map', f'{len(l)} GTA 6 cocaine flamingos on one map, with photos for most and what they sell for. See which are nearby and tick off the ones you broke.', 'Cocaine flamingos', [shot(f, 'A cocaine flamingo on the beach in GTA 6') + facts([('On our map', len(l), ''), ('For 100%', 100, ''), ('Sells for', '$160–3,200', '#ffd23f')]) + f'<p class="lead">Some pink garden flamingos are full of cocaine. Break them to get it. Focus shows which ones are real. We have {len(l)} on the map, and there may be a few more.</p><p>{esc(T["cocaine-flamingos"]["note"])}</p>', side('<h2>All on one map</h2>', state(l, f'Map of Leonida with {len(l)} cocaine flamingos')), rest('<h2>By area</h2>', grouped(l, lambda p: f'<a class="r" href="/#pin/{p.k}">{pin_pic(p)}<span><b>{esc(up(where(p)))}</b>{f"<small>{esc(up(p.tip))}</small>" if p.tip else ""}</span></a>'))], (), ('/#set/cocaine-flamingos', 'Show them on the map'), dict(ph=f.ph, at=(f.x, f.y), kick='What they hold and where they stand', f=[(str(len(l)), 'on the map'), ('100', 'for 100%')], t='GTA 6 cocaine flamingos'), True)
    l = OF['keypads']; doors = collections.defaultdict(list)
    for p in l: doors[p.note.replace('Code ', '')].append(p)
    f = l[0]; page('/door-codes/', 'GTA 6 Door Codes and Keypad Locations | ViceFinder', "GTA 6 keypad codes with the door each one opens, shown on the map. Includes Scrumpy's Orchard Garage, La Vieja Garage and Nancy's Garage.", 'Door codes', [shot(f, f.n + ' in GTA 6') + f'<p class="lead" style="margin-top:16px">{len(doors)} codes for {len(l)} keypad doors on our map. There are more in the game. Know one? <a href="https://github.com/anounman/gta6-locator">Tell us</a>.</p>', side('<h2>All on one map</h2>', state(l, f'Map of Leonida with {len(l)} keypad doors')), rest('<h2>The codes</h2>', table(['Door', 'Code'], [[PIN(q[0]) + f'<small>{esc(spot(q[0], ": "))}{", next to " + esc(q[0].by) if q[0].by else ""}{". Opens two doors" if len(q) > 1 else ""}{". Not confirmed" if c == "789987" else ""}</small>', V(esc(c))] for c, q in doors.items()]), '<h2>Codes that belong to a secret</h2><p>These doors and safes are part of a longer story, so the codes are on the page of the secret.</p>', links([(f'/secrets/{slug(t)}/', t) for t in ('Giant crab', 'Code 7304 and the cabin', 'The bunker on the Frampton Islands', "Vanessa's laptop and the pink Growler", 'Free Truffade Thrax', 'Marbelle Hotel', 'President Russo conspiracy')]), '<h2>Codes for safes</h2><p>In shops the safe code changes with every robbery, so nobody can write it down for you.</p>', links([('/hidden-cash/', 'Safes and hidden cash')]))], (), ('/#set/keypads', 'Show doors on the map'), dict(ph=f.ph, at=(f.x, f.y), kick='Which code opens which door', f=[(str(len(doors)), 'codes'), (str(len(l)), 'doors')], t='GTA 6 door codes'), True)
    s, o, w = OF['pay-n-spray'], OF['mod-shops'], OF['gun-stores']; f = next(p for p in s if p.ph and not p.by); shop = lambda q: rows([f'<a class="r" href="/#pin/{esc(p.k)}">{pin_pic(p)}<span><b>{esc(re.sub("^Pay .n. Spray - ", "", p.n))}</b><small>{esc(up(where(p)))}</small></span></a>' for p in sorted(q, key=lambda p: norm(p.n))], True)
    page('/pay-n-spray-and-mod-shops/', "GTA 6 Pay 'n' Spray, Mod Shop and Gun Store Locations", f"{len(s)} Pay 'n' Sprays, {len(o)} mod shops and {len(w)} gun stores in GTA 6 on one map, each with the closest town. Free and unofficial.", "Pay 'n' Spray, mod shops, guns", [shot(f, f.n + ' in GTA 6') + f"<p class=\"lead\" style=\"margin-top:16px\">{len(s)} Pay 'n' Sprays, {len(o)} mod shops and {len(w)} gun stores. A Pay 'n' Spray also buys and registers cars with a standard tracker, from Chapter 3.</p>" + links([('#pay-n-spray', "Pay 'n' Spray"), ('#mod-shops', 'Mod shops'), ('#gun-stores', 'Gun stores')]), side("<h2>Pay 'n' Sprays</h2>", state(s, f"Map of Leonida with {len(s)} Pay 'n' Sprays")), rest(f'<h2 id="pay-n-spray">Pay \'n\' Spray ({len(s)})</h2>', shop(s), f'<h2 id="mod-shops">Mod shops ({len(o)})</h2>', shop(o), f'<h2 id="gun-stores">Gun stores ({len(w)})</h2>', shop(w), '<p>Some guns are sold in one store only: see <a href="/unique-weapons/">unique weapons</a>.</p>')], (), ('/#set/pay-n-spray,mod-shops,gun-stores', 'Show them on the map'), dict(ph=f.ph, at=(f.x, f.y), kick='Where to find them', f=[(str(len(s)), "Pay 'n' Sprays"), (str(len(o)), 'mod shops'), (str(len(w)), 'gun stores')], t="GTA 6 Pay 'n' Spray and shops"), True, True)
def about():
    src = CREDIT[2].replace('${reads()}', ''); assert '${' not in src
    page('/about/', 'About ViceFinder: the Unofficial GTA 6 Map and Its Sources', 'ViceFinder is a free, unofficial fan map of GTA 6, made for fun. What it can do, where the facts come from, and how you can help make it better.', 'About ViceFinder', [f'<p class="lead">ViceFinder is a free map of GTA 6, made for the phone next to your game. It was built for fun while playing, needs no account and has nothing to sell. It is not made by Rockstar Games and has nothing to do with them.</p>',
        f'<h2>What it does</h2><p>Type any name, even misspelled, and the map flies there: {len(M)} vehicles, all 480 collectible cards, {len(GUIDE)} secrets, banks, safes, shops and more. You can tick off what you find; the ticks stay on your phone.</p><p><b>Routes.</b> It shows the way by road, step by step.</p><p><b>Where am I?</b> Take a photo of the full map in the pause menu and it looks for your position. This happens on your phone, and the photo is never uploaded. It may refuse a photo it is not sure about.</p><p><b>Where in Leonida?</b> A daily game with five photos: guess where they were taken.</p>{links([("/#play", "Play today’s game")])}'
        '<h2>How sure is all this?</h2><p>Positions are the game\'s own. Prices, ratings and trackers come from guides and players. Where two of them disagree we show the range, and where we have no figure we could check we say "not known". Rewards marked as seen by one player can be different for you.</p>'
        f'<h2>Help make it better</h2><p>Found a mistake, or have a new idea? <a href="https://github.com/anounman/gta6-locator">Tell us on GitHub</a>. You do not have to write code: a missing price or a better photo is just as useful.</p><h2>Sources and credits</h2><p>{esc(CREDIT[1])}.</p>{src}'], go=('/', 'Open the live map'), art=dict(car=BYN['Mojito Tempesta'].cut, at=(-900, 900), kick='Free, unofficial, made for fun', f=[(str(len(M)), 'vehicles'), ('480', 'cards'), (str(len(GUIDE)), 'secrets')], t='About ViceFinder'))

vehicles(); cards(); secrets(); money(); lists(); about()

# ---------- everything around them ----------
assert len({t for _, _, t in PAGES}) == len(PAGES), 'two pages share a title'
def nojs():
    """Read by visitors and search engines without JavaScript, inside the empty panel of the app."""
    return f"""<p>ViceFinder is a free, unofficial interactive map of GTA 6, made by fans. Search {len(M)} vehicles, with speed, tracker and price where known, all 480 collectible cards, {len(GUIDE)} secrets, banks, safes and hidden cash, and see where they are.</p><p>The live map needs JavaScript. These lists work without it:</p><ul>{''.join(f'<li><a href="/{u}/">{esc(t)}</a></li>' for u, t in LISTS)}</ul><p>Not affiliated with or endorsed by Rockstar Games or Take-Two. Map: GTADB.org, CC BY 4.0. <a href="/about/">All sources</a>.</p>"""
text = re.sub(r'(<!--pages:start-->).*?(<!--pages:end-->)', lambda m: m[1] + nojs() + m[2], INDEX, flags=re.S)
if text != INDEX: open(f'{SITE}/index.html', 'w').write(text)
write('move.js', '/* Made by tools/11_pages.py from the script at the top of index.html. Change it there. */\n' + MOVE)
write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {WEB}/sitemap.xml\n')
NEW['pages']['/'] = [hashlib.sha1((nojs() + re.search('<title>.*?</title>', INDEX)[0]).encode()).hexdigest()[:12], '']; o = OLD['pages'].get('/', ['', TODAY]); NEW['pages']['/'][1] = o[1] if o[0] == NEW['pages']['/'][0] else TODAY
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{WEB}{u}</loc><lastmod>{NEW["pages"][u][1]}</lastmod></url>\n' for u in ['/', *(u for u, _, _ in PAGES)]) + '</urlset>\n')
write('404.html', f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Not on the map | ViceFinder</title>
<meta name="robots" content="noindex"><meta name="theme-color" content="#080b18"><link rel="icon" href="/icon-180.png">
{HEAD}
<link rel="stylesheet" href="/page.css">
</head>
<body>
<header class="top"><div class="w"><a class="brand" href="/"><span>{ICON}</span><span><b>ViceFinder</b><small>Unofficial GTA 6 map</small></span></a><a class="to" href="/">Open the map</a></div></header>
<main>
<p class="dim" style="margin-top:28px">Error 404</p><h1>Not on the map</h1><p class="lead">There is no page at this address. Maybe it moved, or a letter is missing.</p>
<div class="act" style="max-width:520px"><a class="btn" href="/">{ICON}Search the live map</a></div>
<h2>Or look here</h2>{links([('/' + u + '/', t) for u, t in LISTS])}
</main>
<footer><div class="w"><p>ViceFinder is an unofficial fan project. It is not affiliated with or endorsed by Rockstar Games or Take-Two.</p></div></footer>
</body>
</html>
""")

# ---------- preview pictures, 1200 x 630, in the look of site/og.jpg ----------
FOCUS = {'g-vehicle-spawn-155.webp': '0', 'g-vehicle-spawn-121.webp': '0', 'g-vehicle-spawn-334.webp': '0', 'g-vehicle-spawn-062.webp': '100%'}  # where the vehicle stands in the photo, when it is not the middle
def preview(a, h1):
    t = a.get('t') or h1; words = t.replace('GTA 6', 'GTA\u00a06').split(' '); cut = a.get('car'); last = words.pop() if len(words) > 1 else ''; at = a['at']; k = 620 / 4096; cx, cy = (at[0] - WX) * k, (WY - at[1]) * k; ox, oy = (860, 250) if cut or a.get('ph') else (880, 290)
    tiles = ''.join(f'<img src="n/3_{x}_{y}.webp" style="left:{x * 620 - cx + ox:.0f}px;top:{y * 620 - cy + oy:.0f}px">' for x in range(4) for y in range(6) if -620 < x * 620 - cx + ox < 1200 and -620 < y * 620 - cy + oy < 630 and os.path.exists(f'{SITE}/n/3_{x}_{y}.webp'))
    pic = f'<img class="car{" fly" if a.get("fly") else ""}" src="car/{esc(cut[0])}.webp">' if cut else f'<div class="ph" style="background-image:url(\'p/{esc(a["ph"])}\'){";background-position:" + FOCUS[a["ph"]] + " 50%" if a["ph"] in FOCUS else ""}"></div>' if a.get('ph') else f'<svg style="position:absolute;left:{ox - 70}px;top:{oy - 70}px" width="140" height="140" viewBox="-70 -70 140 140"><path d="M0-58L58 0L0 58L-58 0Z" fill="#d4124f" stroke="#fff" stroke-width="12"/></svg>'
    big = lambda w: f'<i>{esc(w)}</i>' if w else ''; f = ''.join(f'<b>{esc(x)}<small>{esc(y)}</small></b>' for x, y in a['f'] if x)
    return f"""<base href="/"><style>@font-face{{font-family:BS;src:url(fonts/bs.woff2);font-weight:100 900}}*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;overflow:hidden;background:#080b18;color:#fff;font-family:BS;text-transform:uppercase;position:relative}}
.map img{{position:absolute;width:620px;height:620px}}.low{{position:absolute;inset:0;background:linear-gradient(90deg,#080b18f2 0,#080b18c8 40%,#080b1800 72%),linear-gradient(#080b1800 55%,#080b18e6)}}
.car{{position:absolute;right:14px;bottom:26px;width:660px;max-height:440px;object-fit:contain;object-position:100% 100%;filter:drop-shadow(0 26px 22px #000c)}}.fly{{bottom:90px}}
.ph{{position:absolute;right:0;top:0;bottom:0;width:690px;background:center/cover;clip-path:polygon(110px 0,100% 0,100% 100%,0 100%)}}.ph::after{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#080b1899,#080b1800 40%),linear-gradient(#080b1800 60%,#080b18b0)}}
h1{{position:absolute;left:56px;top:112px;width:{600 if cut else 560}px;font:900 150px/.86 BS;letter-spacing:-.01em;filter:drop-shadow(0 2px 14px #080b18)}}h1 i{{font-style:normal;color:#ffd23f}}
.tag{{position:absolute;left:0;top:34px;background:#d4124f;padding:9px 34px 10px 56px;font:800 32px/1 BS;clip-path:polygon(0 0,100% 0,calc(100% - 16px) 100%,0 100%)}}
.f{{position:absolute;left:56px;bottom:36px}}.f p{{font:800 27px/1 BS;margin-bottom:14px;text-shadow:0 1px 8px #080b18}}.f div{{display:flex;gap:12px}}.f b{{background:#12162eee;border-top:6px solid #ffd23f;padding:10px 18px 12px;font:900 44px/.9 BS;white-space:nowrap}}.f small{{display:block;font:700 21px/1 BS;color:#c9cde4;margin-top:6px}}</style>
<div class="map">{tiles}</div>{pic if not cut else ''}<div class="low"></div>{pic if cut else ''}<div class="tag">ViceFinder, unofficial fan map</div><h1>{esc(' '.join(words))} {big(last)}</h1><div class="f"><p>{esc(a['kick'])}</p><div>{f}</div></div>"""
def draw_previews(limit):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    import http.server, threading
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h1 = {f'og/{u.strip("/").replace("/", "-")}.jpg': h for u, h, _ in PAGES}; todo = []
    for f, a in ART.items():
        key = hashlib.sha1(preview(a, h1[f]).encode()).hexdigest()[:12]
        if OLD['files'].get(f) == key and os.path.exists(f'{SITE}/{f}'): NEW['files'][f] = key
        else: todo.append((f, key, a))
    if not todo: return 0
    os.makedirs(SITE + '/og', exist_ok=True); srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=SITE)); threading.Thread(target=srv.serve_forever, daemon=True).start(); t0 = time.time(); n = 0
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': 1200, 'height': 630}); q.goto(f'http://127.0.0.1:{srv.server_port}/page.css')
        for f, key, a in todo:
            if time.time() - t0 > limit: break
            q.set_content(preview(a, h1[f]), wait_until='load'); q.evaluate("""async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));const h=document.querySelector('h1'),f=document.querySelector('.f');for(let s=150;s>40;s-=4){h.style.fontSize=s+'px';if(h.scrollWidth<=h.clientWidth&&h.getBoundingClientRect().bottom<f.getBoundingClientRect().top-18)break}}""")
            i = Image.open(io.BytesIO(q.screenshot())).convert('RGB')
            for z in (82, 74, 66, 58):
                o = io.BytesIO(); i.save(o, 'JPEG', quality=z, optimize=True, progressive=True)
                if o.tell() < 92000: break
            open(f'{SITE}/{f}', 'wb').write(o.getvalue()); NEW['files'][f] = key; n += 1
        b.close()
    srv.shutdown(); print(f'{n} preview pictures drawn' + (f', {len(todo) - n} to go: run it again' if n < len(todo) else '')); return len(todo) - n
if '--text' in sys.argv:
    for f in ART:
        if f in OLD['files'] and os.path.exists(f'{SITE}/{f}'): NEW['files'][f] = OLD['files'][f]
else: draw_previews(next((float(a) for a in sys.argv[1:] if a.isdigit()), 1e9))
# take away what this script made earlier and does not make any more, never anything else
for f in set(OLD['files']) - set(NEW['files']):
    if f in ART: continue
    if os.path.exists(f'{SITE}/{f}'): os.remove(f'{SITE}/{f}'); print('removed', f)
    if '/' in f and os.path.isdir(d := os.path.dirname(f'{SITE}/{f}')) and not os.listdir(d): os.rmdir(d)
json.dump(NEW, open(NOTES, 'w'), indent=0, sort_keys=True); print(len(PAGES), 'pages,', sum(m.page for m in M), 'of them vehicles')
