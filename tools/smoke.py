"""Quick check of the main flows on a phone-size screen. Start with: python3 tools/smoke.py"""
import asyncio, base64, functools, html, http.server, json, os, re, threading, traceback, unicodedata
from playwright.async_api import async_playwright
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
LOC = os.path.join(SITE, '..', 'locator')
assert base64.b64decode(json.load(open(os.path.join(SITE, 'ref.json')))['base64']) == open(os.path.join(LOC, 'ref.bin'), 'rb').read(), 'site/ref.json differs from locator/ref.bin: see CLAUDE.md'
for f in ('locate-worker.js', 'loc.wasm'):
    assert open(os.path.join(SITE, f), 'rb').read() == open(os.path.join(SITE, '..', 'locator', f), 'rb').read(), f'site/{f} differs from locator/{f}: copy it over'
# every picture and tile the page can ask for is there
MONEY = json.load(open(os.path.join(SITE, 'money.json'))); PH = json.load(open(os.path.join(SITE, 'photos.json'))); have = set(os.listdir(os.path.join(SITE, 'p')))
want = {v[0] for k in ('pins', 'models', 'spots') for v in PH[k].values() if v[0]} | {m[3] for m in PH['marks']} | {q[9] for q in MONEY['more'] if q[9]}; assert want == have, (len(want - have), len(have - want))
page = open(os.path.join(SITE, 'index.html')).read(); css = open(os.path.join(SITE, 'style.css')).read()
GUIDE = json.load(open(os.path.join(SITE, 'guide.json'))); EXTRA = json.load(open(os.path.join(SITE, 'extra.json')))
# square-cut everywhere: no circles, no pills
assert not re.search(r'border-radius:(?!0)', css + page) and '.arc(' not in page and '<circle' not in page
cuts = json.load(open(os.path.join(SITE, 'cuts.json'))); assert {c[0] + '.webp' for c in cuts['cuts'].values()} == set(os.listdir(os.path.join(SITE, 'car'))); assert set(cuts['marks']) <= {m[3] for m in PH['marks']} and set(cuts['marks']) <= set(os.listdir(os.path.join(SITE, 'th')))
for d in 'tgn': assert set(re.search(d.replace('n', 'g') + r":new Set\('([^']+)'", page)[1].split()) == {f[:-5] for f in os.listdir(os.path.join(SITE, d))} - {'1_0_0'}, d
def written():
    """The pages from tools/11_pages.py: every link and picture leads somewhere, and each page says once and clearly what it is about."""
    WEB = 'https://www.vicefinder.site'; note = json.load(open(os.path.join(SITE, '..', 'tools', 'pages.json'))); at = lambda u: os.path.join(SITE, u.strip('/'), 'index.html') if u.endswith('/') else os.path.join(SITE, u.strip('/'))
    gone = [f for f in note['files'] if not os.path.isfile(os.path.join(SITE, f))]; assert not gone, ('run tools/11_pages.py', gone[:5])
    assert sorted(re.findall('<loc>(.*?)</loc>', open(os.path.join(SITE, 'sitemap.xml')).read())) == sorted(WEB + u for u in note['pages'])
    folders = {'/' + os.path.relpath(d, SITE) + '/' for d, _, f in os.walk(SITE) if 'index.html' in f and d != SITE}; assert folders == set(note['pages']) - {'/'}, folders ^ (set(note['pages']) - {'/'})
    assert WEB + '/sitemap.xml' in open(os.path.join(SITE, 'robots.txt')).read(); sheet = open(os.path.join(SITE, 'page.css')).read(); assert not re.search(r'border-radius:(?!0)', sheet) and 'light-dark(' not in sheet
    head = re.search(r'<script>\n?(/\* The site moved.*?)</script>', page, re.S)[1].strip(); assert head in open(os.path.join(SITE, 'move.js')).read(), 'site/move.js is out of date: run tools/11_pages.py'
    # codes from the tips, and the missions that open a robbery: never outside something closed. The door codes page is about codes, and 7304 is the name of a secret
    tips, money = (json.load(open(os.path.join(SITE, f))) for f in ('tips.json', 'money.json')); said = json.dumps([[g['h'] for g in GUIDE], tips['names'], [v[2] for v in money['secrets'].values()], [q[1:5] for q in money['more']]])
    secret = set(re.findall(r'(?:code|password)s?\D{0,14}?\b(\d{4,9}|[A-Z]{6,})\b', said)) - {'7304'} | {'Credit Check', 'Coffee Break', "Where the Money Is", "Clonin' Keys", 'Twist Wrist'}; assert {'0212', '0072', '8554013', 'CLEAVES'} <= secret, secret
    titles, texts, linked, cats = {}, {}, set(), json.load(open(os.path.join(SITE, 'meta.json')))['cats']
    ids = {u: set(re.findall(r'\sid="([^"]+)"', open(at(u)).read())) for u in note['pages']}; cars = {re.sub('.*/cars/', '', u).strip('/') for u in folders if u.startswith('/cars/') and u != '/cars/'}; groups = {c[0] for c in cats} | {c[2] for c in cats} | {'stash'}
    for u in [*note['pages'], '/404.html']:
        t = open(at(u)).read(); one = lambda r: (re.findall(r, t, re.S) + [''])[0]
        for l in set(re.findall(r'\s(?:href|src)="([^"]+)"', t)) | set(re.findall(r'url\(\'?(/[^)\']+)', t)):
            l = html.unescape(l)
            if u == '/' and not l.startswith('/'): continue
            if l.startswith(('data:', 'http')) and not l.startswith(WEB): continue
            path, _, h = l.replace(WEB, '').partition('#'); path = path or u; assert path.startswith('/') and os.path.isfile(at(path)), (u, l)
            if path != u: linked.add(path)
            if not h: continue
            if path != '/': assert h in ids[path], (u, l); continue
            k, _, v = h.partition('/'); assert k in ('play', 'cash', 'secrets', 'cars', 'car', 'secret', 'need', 'pin', 'set'), (u, l)
            if k == 'set': assert set(v.split(',')) <= groups, (u, l)
            if k in ('secret', 'need'): assert int(v) < len(GUIDE), (u, l)
            if k == 'cars': assert not v or v in ('all', *'NSAVM') or int(v) < 10, (u, l)
        if u == '/404.html': assert 'noindex' in t; continue
        n, d = html.unescape(one('<title>(.*?)</title>')), html.unescape(one('<meta name="description" content="(.*?)"')); assert 20 <= len(n) <= 65 and 70 <= len(d) <= 160, (u, len(n), n, len(d), d)
        assert n not in titles and d not in texts, (u, n, titles.get(n), texts.get(d)); titles[n] = texts[d] = u
        assert f'<link rel="canonical" href="{WEB}{u}">' in t and f'<meta property="og:url" content="{WEB}{u}">' in t and 'noindex' not in t, u
        for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S): json.loads(j)
        if u == '/': continue
        assert len(re.findall('<h1[ >]', t)) == 1 and 'nofficial' in t and not re.search(r'>\s*(nan|null|undefined)\s*<', t) and 'border-radius' not in t, u
        out = html.unescape(re.sub('<details.*?</details>', '', t, flags=re.S)); told = [w for w in secret if re.search(r'\b' + w + r'\b', out)]; assert u == '/door-codes/' or not told, (u, told); assert '…' not in out and '100% of the' not in out, u
        for i in re.findall('<img [^>]*>', t): assert all(f' {a}=' in i for a in ('alt', 'width', 'height')), (u, i)
        b = open(os.path.join(SITE, re.search('og:image" content="' + WEB + '/([^"]+)', t)[1]), 'rb').read(); assert b[:2] == b'\xff\xd8' and len(b) < 100000, (u, len(b))
    assert folders <= linked, folders - linked
    return cars
CARPAGES = written(); V = json.load(open(os.path.join(SITE, 'vehicle-models.json'))); slug = lambda s: re.sub('[^a-z0-9]+', '-', re.sub("['’.]", '', re.sub('[\u0300-\u036f]', '', unicodedata.normalize('NFD', s)).lower())).strip('-')
HERE = os.path.dirname(os.path.abspath(__file__)); URL = f'http://127.0.0.1:{srv.server_port}/index.html'; errors = []
class Phone:
    """One phone-size page with the steps the checks share."""
    def __init__(s, pg): s.pg = pg
    async def fresh(s): await s.pg.goto('about:blank'); await s.pg.goto(URL, wait_until='domcontentloaded'); await s.pg.wait_for_selector('.vt.lead')
    async def title(s): return await s.pg.text_content('#ttl')
    async def text(s): return (await s.pg.text_content('#body'))
    async def close(s): await s.pg.click('#ax' if await s.pg.is_visible('#ax') else '#cls')
    async def home(s):
        for _ in range(6):
            if await s.pg.get_attribute('#sheet', 'data-mode') in ('home', 'res'): return
            if await s.pg.is_visible('#act'): await s.close()
            else: await s.pg.click('#tm')
        raise AssertionError('cannot get back to the map from ' + str(await s.title()))
    async def find(s, q, enter=True):
        await s.home(); await s.pg.fill('#q', q)
        if enter: await s.pg.press('#q', 'Enter')
        else: await s.pg.wait_for_function("document.getElementById('sheet').dataset.mode === 'res'")
    async def full(s):
        if 'full' not in (await s.pg.get_attribute('#sheet', 'class') or ''): await s.pg.click('#grab')
        await s.pg.wait_for_timeout(450)
async def search(s):
    pg = s.pg; await s.fresh()
    for q, want in {'capri construction site': 'Construction site', 'watsen bay': 'Watson Bay', 'dominic brizolato': 'Dominic Brizzolato', 'pegassi vitello': 'Pegassi Vitello', 'skunk ape': 'Skunk Ape'}.items():
        await s.find(q, False); await pg.wait_for_timeout(350); assert want in await s.text(), (q, (await s.text())[:200])
    await pg.click('#clr'); await pg.keyboard.press('Escape'); await pg.click('#bv'); await pg.click('[data-pre="3"]'); n = sum(v[6] == 'A' for v in V); assert f'{n} models' in await pg.text_content('#sub')
    # a filter that leaves fewer cars than are already on the page once froze it
    await pg.click('[data-pre="0"]'); await pg.click('#vf'); await pg.click('[data-f="ty"][data-v="Vans"]'); await pg.wait_for_timeout(200); assert 'models' in await pg.text_content('#sub'); await pg.click('[data-pre="3"]')
    await pg.click('#vg .vt >> nth=0'); await s.close(); assert await s.title() == 'Cars'
    await pg.click('#vmap'); assert await pg.is_visible('#bx'); await pg.click('#bx'); assert not await pg.is_visible('#bx')
    await pg.click('#bg'); await pg.click('[data-gi="0"]'); assert 'Portal' in await s.title(); await s.full(); assert await pg.locator('.steps .seal.on').count() == 0; await pg.click('#all'); assert await pg.locator('.steps .seal:not(.on)').count() == 0; await s.close(); assert await s.title() == 'Secrets'
    await s.find('gouwan'); await pg.click('#fnd'); await s.fresh(); await pg.click('#bp'); assert '1 of 480 cards' in await s.text()
    # the sheet: down, half, full; the map button always leads home; a link opens the same page again
    await s.find('mojito tempesta'); await pg.wait_for_timeout(700); y = (await pg.locator('#in').bounding_box())['y']; assert 250 < y < 480, y; await s.full(); assert (await pg.locator('#in').bounding_box())['y'] < 40
    link = await pg.evaluate('location.href'); assert '#car/' in link or '#pin/' in link, link; await pg.goto('about:blank'); await pg.goto(link); await pg.wait_for_selector('#body .st'); assert await s.title() == 'Mojito Tempesta'
    # the game and the share picture open, from a button and from a link
    await pg.click('#shr'); await pg.wait_for_selector('#ov-share canvas'); await pg.go_back(); await pg.wait_for_selector('#ov-share', state='detached'); assert await s.title() == 'Mojito Tempesta' and '#' in await pg.evaluate('location.href'); await pg.goto('about:blank'); await pg.goto(URL + '#play'); await pg.wait_for_selector('#ov-play'); await pg.go_back(); await pg.wait_for_selector('#ov-play', state='detached'); assert await pg.get_attribute('#sheet', 'data-mode') == 'home'; await pg.goto('about:blank'); await pg.goto(URL + '#film'); await pg.wait_for_selector('#ov-share canvas'); await pg.goto('about:blank'); await pg.goto(link); await pg.wait_for_selector('#body .st')
    # a second link while a page is open, then the phone's back button
    await pg.evaluate("location.hash = 'car/calder-cb69'"); await pg.wait_for_function("document.getElementById('ttl').textContent === 'Calder CB69'")
    await pg.go_back(); await pg.wait_for_function("document.getElementById('ttl').textContent === 'Mojito Tempesta'"); await pg.go_back(); await pg.wait_for_function("document.getElementById('sheet').dataset.mode === 'home'")
async def photo(s):
    # Where am I: a simulated photo with a known point, then a mirrored one that looks like the map but must be refused
    pg = s.pg; await s.fresh(); await pg.click('#bw'); assert await s.title() == 'Where am I?'
    async with pg.expect_file_chooser() as fc: await pg.click('#pk')
    await (await fc.value).set_files(os.path.join(HERE, 'photo-map.jpg')); await pg.wait_for_selector('#sh', timeout=60000); assert await s.title() == 'Found the area'; await s.full()
    q = await pg.locator('#sh canvas').bounding_box(); fx, fy = q['x'] + 569.6 / 1280 * q['width'], q['y'] + 496.2 / 960 * q['height']
    # the magnifier stands right above the finger
    await pg.mouse.move(fx, fy); await pg.mouse.down(); l = await pg.locator('.loupe').bounding_box(); await pg.mouse.up(); assert l['y'] + l['height'] < fy < l['y'] + 200 and l['x'] < fx < l['x'] + l['width'] and not await pg.query_selector('.loupe'), (l, fx, fy)
    await pg.mouse.click(q['x'] + 569.6 / 1280 * q['width'], q['y'] + 496.2 / 960 * q['height'])
    assert await s.title() == 'You are here'; x, y = map(int, (await pg.get_attribute('#sh', 'data-at')).split(',')); assert abs(x + 5088) < 60 and abs(y - 7136) < 60, (x, y)
    await pg.click('#ml .row >> nth=0'); await s.close(); assert await s.title() == 'You are here'
    await pg.set_input_files('#ph', os.path.join(HERE, 'photo-not-map.jpg')); await pg.wait_for_selector('#pk', timeout=60000); assert 'could not find' in await s.title()
    await pg.set_input_files('#ph', __file__); await pg.wait_for_function("document.getElementById('ttl').textContent === 'That file did not open'")
async def pages(s):
    # Photos, hidden tips and hints on a card
    pg = s.pg; await s.fresh(); shut = lambda: pg.get_attribute('.tip', 'aria-expanded')
    await s.find('ratface'); await pg.wait_for_selector('#body .hero img'); await s.full(); assert await shut() == 'false'; await pg.click('.tip'); assert await shut() == 'true'
    await pg.wait_for_function("document.querySelectorAll('#hl li').length > 1"); await pg.evaluate("document.getElementById('body').scrollTop = 0"); await pg.click('#body .hero'); assert await pg.is_visible('#big img'); await pg.click('#big')
    # What a robbery pays, and a place that only money.json has
    await pg.goto('about:blank'); await pg.goto(URL + '#pin/banks:-6934:272'); await pg.wait_for_selector('.f3.pay'); assert '$10k–30k' in await pg.text_content('.f3.pay') and await s.title() == 'Gibson Brothers Bank'; await s.close()
    # A card never claims its set's top price as its own
    await pg.goto('about:blank'); await pg.goto(URL + '#pin/cards-clubfutbol:150:3564'); await pg.wait_for_selector('.f3.pay'); assert 'Cards in this set' in await pg.text_content('.f3.pay'); await s.close()
    # What a car sells for, and what pays best
    await pg.goto('about:blank'); await pg.goto(URL + '#car/royal-ruby-emerus'); await pg.wait_for_selector('.f3.f4'); assert '$30,000' in await pg.text_content('.f3.f4')
    await pg.goto('about:blank'); await pg.goto(URL + '#cash'); await pg.wait_for_selector('.jb'); assert '$250,000' in await pg.text_content('.jb') and await pg.locator('.row .pr').count() > 10
    await pg.click('#mr'); await pg.wait_for_function("document.getElementById('sheet').dataset.mode === 'home'"); assert await pg.is_visible('#bx')
    # Things to find before a car opens: nothing until the player asks, then ticks count up and Close goes back to the car
    await pg.goto('about:blank'); await pg.goto(URL + '#car/andrew-nodes-thrax'); await pg.wait_for_selector('[data-need]'); await pg.wait_for_timeout(700); await pg.click('[data-need]'); await pg.wait_for_selector('[data-tick]'); await pg.wait_for_timeout(700)
    assert await pg.locator('[data-tick]').count() == 15 and '0 of 10' in await pg.text_content('.f3.pay'); await pg.click('#grab'); await pg.wait_for_timeout(700)
    for i in range(10): await pg.locator('[data-tick]').nth(i).click()
    assert '10 of 10' in await pg.text_content('.f3.pay') and await pg.is_visible('#nc')
    for i in range(10): await pg.locator('[data-tick]').nth(i).click()
    await pg.click('#cls'); assert await s.title() == "Andrew Node's Thrax"; await s.close()
    # The other things to find: small lists, long ones, cheats without a place, and a gift that is not a car
    ids = [str(i) for i, g in enumerate(GUIDE) if g.get('n')] + [q['id'] for q in EXTRA['needs']]
    for i in ids:
        await pg.goto('about:blank'); await pg.goto(URL + '#need/' + i); await pg.wait_for_selector('[data-tick]'); t = await s.text(); assert 'undefined' not in t and 'null' not in t and ' of ' in await pg.text_content('.f3.pay'), i
    for car, first in (('cheetah-1010', 'Murals'), ('ahol-blista', 'Ahol street art')):
        await pg.goto('about:blank'); await pg.goto(URL + '#car/' + car); await pg.wait_for_selector('[data-need]'); await pg.wait_for_timeout(700); await pg.click('[data-need]'); await pg.wait_for_selector('[data-tick]'); assert await s.title() == first; await pg.click('#cls'); await pg.wait_for_selector('#body .st')
    # One-offs: the set is said at once, how to get it only when asked. One without a place still opens
    await pg.goto('about:blank'); await pg.goto(URL + '#car/vanessas-growler'); await pg.wait_for_selector('.one'); assert 'Girlypop' in await pg.text_content('.one') and await shut() == 'false' and '92665' in await pg.text_content('.tip')
    await pg.goto('about:blank'); await pg.goto(URL + '#car/yagos-elegy'); await pg.wait_for_selector('.one'); await pg.wait_for_timeout(700); assert 'How to get it' in await pg.text_content('#rte'); await pg.click('#rte')
    # Kits: from the list of cars, from a link and from one car. The speed of the car itself does not change
    await pg.goto('about:blank'); await pg.goto(URL + '#cars/0'); await pg.wait_for_selector('[data-kit]'); first = await pg.text_content('#vg .vt >> nth=0'); assert '9.2' in first, first; await pg.click('.tag[data-kit]'); await pg.wait_for_function("document.getElementById('ttl').textContent === 'Fastest with a kit'"); t = await s.text(); assert 'Stockyard Speedshop' in t and 'Handling gets worse' in t and t.count('9.9') >= 4 and pg.url.endswith('#cars/kit'); await pg.click('#cls'); assert await s.title() == 'Cars'
    await pg.goto('about:blank'); await pg.goto(URL + '#cars/kit'); await pg.wait_for_function("document.getElementById('ttl').textContent === 'Fastest with a kit'"); await pg.goto('about:blank'); await pg.goto(URL + '#car/fathom-fr36'); await pg.wait_for_selector('[data-kit]'); assert '5.3, up to 9.9 with a kit' in await s.text()
    # Break-in tips: closed at first, on vehicles and robbery targets
    for q, word in (("andrew node's thrax", '8554013'), ('kowalski', 'Snap Gun')):
        await s.find(q); await s.full(); assert await shut() == 'false', q; assert await pg.get_attribute('.tip .tx span', 'aria-hidden') == 'true'; await pg.click('.tip'); assert word in await pg.text_content('.tip'), q
    # Every kind of car pin shows its ratings, also when tapped on the map
    await s.find('pegassi tempesta', False); await pg.click('.row[data-i^=m] >> nth=0'); await s.full(); assert await pg.is_visible('#body .st'); await pg.click('#body .row[data-i^=v] >> nth=0'); await pg.wait_for_selector('#hl'); b = await s.text(); assert 'Speed' in b and 'Tracker' in b
    await s.find('randy vehicle pegassi tempesta'); await pg.wait_for_selector('#hl'); assert (await s.title()).startswith('Randy Vehicle') and 'Speed' in await s.text(), await s.title()
async def route(s):
    # Route on the player's own photo, then on the big map
    pg = s.pg; await s.fresh(); await s.find('mojito tempesta'); await pg.click('#rte'); await pg.set_input_files('#ph', os.path.join(HERE, 'photo-map.jpg')); await pg.wait_for_selector('#rv', timeout=60000)
    await pg.mouse.click(195, 420); await pg.wait_for_selector('#s1'); assert 'by road' in await pg.text_content('#rb'); await pg.click('#s1'); assert '1 of' in await pg.text_content('#rb')
    await pg.click('#vo'); assert await s.title() == 'To Mojito Tempesta'; await pg.click('#tp'); assert await pg.is_visible('#rv'); await pg.click('#rx'); assert await s.title() == 'Mojito Tempesta'
    # No photo: tap the start on the map
    await s.fresh(); await s.find('ratface'); await pg.click('#rte'); await pg.click('#np'); await pg.wait_for_timeout(1300); await pg.mouse.click(200, 300); await pg.wait_for_selector('#s1'); await s.close()
async def back(s):
    # The phone's back button goes one page back, never out of the site, and a list is where it was left
    pg = s.pg; ttl = lambda t: pg.wait_for_function("t=>document.getElementById('ttl').textContent===t", arg=t); top = lambda: pg.evaluate("document.getElementById('body').scrollTop")
    home = lambda: pg.wait_for_function("document.getElementById('sheet').dataset.mode==='home'")
    await s.fresh(); await pg.click('#bv'); await ttl('Cars'); await pg.evaluate("document.getElementById('body').scrollTop=900"); await pg.locator('#vg .vt >> nth=8').click(); await pg.wait_for_selector('#body .st'); await pg.go_back(); await ttl('Cars'); assert abs(await top() - 900) < 500, await top()
    await pg.go_back(); await home(); assert '#' not in pg.url
    # kits: the shop, one car, and back again
    await pg.click('#bv'); await pg.click('.tag[data-kit]'); await ttl('Fastest with a kit'); await pg.locator('#body .row[data-i^=m] >> nth=0').click(); await pg.wait_for_selector('#body .st'); await s.close(); await ttl('Fastest with a kit'); await pg.go_back(); await ttl('Cars'); await pg.go_back(); await home()
    # a list to tick off: nothing moves, one of its places and the way there lead back to it
    await pg.goto('about:blank'); await pg.goto(URL + '#need/cheat-nitrous'); await pg.wait_for_selector('[data-tick]'); keys = "[...document.querySelectorAll('[data-tick]')].map(e=>e.dataset.tick)"; k = await pg.evaluate(keys)
    await pg.locator('[data-tick] >> nth=2').click(); assert (await pg.evaluate(keys))[:len(k)] == k and '1 of 50' in await pg.text_content('.f3.pay')
    await pg.locator('.nd .row >> nth=4').click(); await ttl('Stunt jump'); await pg.go_back(); await ttl('Stunt jumps')
    await pg.click('#nx'); await pg.click('#np'); await pg.wait_for_timeout(1300); await pg.mouse.click(200, 300); await pg.wait_for_selector('#tx', timeout=20000); await pg.click('#tx'); await pg.wait_for_function("JSON.parse(localStorage.getItem('lf-found')).length===2"); await pg.wait_for_selector('#tx', timeout=20000); await pg.click('#cls'); await ttl('Stunt jumps'); assert '2 of 50' in await pg.text_content('.f3.pay')
    # what people type that is not a place
    for q, want in (('vanessas laptop', "Vanessa's laptop and the pink Growler"), ('fastest car', 'Fastest cars'), ('9.2', "Andrew Node's Thrax"), ('how to make money', 'What pays best')):
        await s.fresh(); await s.find(q, False); assert want in await pg.evaluate("[...document.querySelectorAll('#body .row b')].slice(0,5).map(e=>e.textContent)"), q
    await s.find('fastest car'); await ttl('Cars'); await pg.go_back(); await pg.wait_for_function("document.getElementById('sheet').dataset.mode==='res'"); assert await pg.input_value('#q') == 'fastest car'
async def moved(s):
    # The old addresses hand their ticks to the new one, and links to a page still open it
    pg = s.pg; old, mid, new = 'gta6-locator.vercel.app', 'gta6guru.vercel.app', 'www.vicefinder.site'; site = os.path.join(os.path.dirname(HERE), 'site')
    async def serve(r):
        f = os.path.join(site, r.request.url.split('/', 3)[3].split('?')[0].split('#')[0]); f = os.path.join(f, 'index.html') if os.path.isdir(f) else f
        await (r.fulfill(path=f) if os.path.isfile(f) else r.fulfill(status=404))
    async def seed(host, data):
        await pg.goto(f'https://{host}/tips.json'); await pg.evaluate('d=>{for(const k in d)localStorage.setItem(k,JSON.stringify(d[k]))}', data)
    for h in (old, mid, new): await pg.route(f'https://{h}/**', serve)
    k = [p['k'] for p in await pins(3)]
    await seed(old, {'lf-found': [k[0]], 'lf-streak': {'n': 4, 'd': 40}, 'lf-name': 'Zoë'}); await seed(mid, {'lf-found': [k[1]]}); await seed(new, {'lf-found': [k[2]]})
    await pg.goto(f'https://{old}/#car/mojito-tempesta'); await pg.wait_for_url(f'https://{new}/**'); await pg.wait_for_function("document.getElementById('ttl').textContent === 'Mojito Tempesta'")
    assert pg.url.startswith(f'https://{new}/') and 'move' not in pg.url, pg.url; t = await pg.text_content('#toast'); assert t.startswith('2 finds'), t
    g = await pg.evaluate("['found','streak','name'].map(k=>JSON.parse(localStorage.getItem('lf-'+k)))"); assert set(g[0]) == set(k) and g[1] == {'n': 4, 'd': 40} and g[2] == 'Zoë', g
    # a made-up link brings nothing in but plain ticks
    bad = base64.urlsafe_b64encode(json.dumps({'found': ['<img src=x>:1:2', 5, 'safes:1:2'], 'name': '<b>x', 'streak': {'n': 'a'}, 'veh': 1}).encode()).decode().rstrip('=')
    await pg.goto('about:blank'); await pg.goto(f'https://{new}/#move/{bad}~'); await pg.wait_for_selector('.vt.lead'); g = await pg.evaluate("[localStorage.getItem('lf-found'),localStorage.getItem('lf-name'),localStorage.getItem('lf-veh'),location.hash]")
    assert set(json.loads(g[0])) == {*k, 'safes:1:2'} and '<' not in g[1] and g[2] is None and not g[3], g
    # a page of its own on an old address: the same page on the new one, and the ticks come along
    await seed(old, {'lf-found': ['safes:7:7']}); await pg.goto(f'https://{old}/cars/purple-drank-emerus/'); await pg.wait_for_url(f'https://{new}/**'); await pg.wait_for_function("!location.hash&&localStorage.getItem('lf-found').includes('safes:7:7')")
    assert pg.url == f'https://{new}/cars/purple-drank-emerus/' and await pg.text_content('h1') == 'Purple Drank Emerus', pg.url
async def written_pages(s):
    # From a page to the same thing on the live map, and back
    pg = s.pg; root = URL.replace('index.html', ''); shown = "document.getElementById('ttl')?.textContent === "
    for path, title in (('cars/purple-drank-emerus/', 'Purple Drank Emerus'), ('secrets/skunk-ape/', 'Skunk Ape'), ('secrets/', 'Secrets'), ('one-off-cars/', 'Cars')):
        await pg.goto(root + path); assert await pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), path; await pg.click('.bar .btn'); await pg.wait_for_function(shown + json.dumps(title)); await pg.go_back(); await pg.wait_for_url(root + path)
    # steps are closed until asked for
    await pg.goto(root + 'secrets/giant-crab/'); assert not await pg.is_visible('text=CLEAVES'); await pg.click('details.tip summary'); assert await pg.is_visible('text=CLEAVES')
    # a set opens as pins on the map
    await pg.goto(root + 'cards/vice-city-narcos/'); await pg.click('.bar .btn'); await pg.wait_for_selector('#bx', state='visible')
    # the address keeps the set, so a reload or a copied link shows it again; one tap ends it; Back still leads to the page
    assert pg.url.endswith('#set/cards-narcos'), pg.url; await pg.reload(); await pg.wait_for_selector('#bx', state='visible'); assert pg.url.endswith('#set/cards-narcos'), pg.url
    await pg.click('#bx'); assert '#' not in pg.url; await pg.go_back(); await pg.wait_for_url(root + 'cards/vice-city-narcos/')
    # a list opens as the page promised it: best price first, and as many without a tracker as the page counts
    await pg.goto(root + 'best-cars-to-sell/'); await pg.click('.bar .btn'); await pg.wait_for_selector('#vg .vt'); top = max(c[1] for c in MONEY['cars'].values()); name = await pg.text_content('#vg .vt >> nth=0'); assert f'{top:,}' in name or f'{top // 1000}k' in name, (name, top)
    await pg.click('#vg .vt >> nth=0'); await pg.wait_for_selector('#body .st'); await pg.go_back(); await pg.wait_for_function("document.getElementById('ttl').textContent === 'Cars'"); assert pg.url.endswith('#cars/7'), pg.url; await pg.go_back(); await pg.wait_for_url(root + 'best-cars-to-sell/')
    await pg.goto(root + 'cars-without-tracker/'); n = re.match(r'(\d+) vehicles', await pg.text_content('.lead'))[1]; await pg.click('.bar .btn'); await pg.wait_for_function(shown + '"Cars"'); assert (await pg.text_content('#sub')).startswith(n + ' models'), (n, await pg.text_content('#sub'))
    # the app knows which vehicles have a page: the same ones as the folders. Lists are a quiet link in the map's own panels
    await pg.goto('about:blank'); await pg.goto(URL); await pg.wait_for_selector('.vt.lead'); rule = re.search(r'paged=(m=>.*?>1);', page)[1]
    assert set(await pg.evaluate('''async rule=>{const j=f=>fetch(f).then(r=>r.json()),[V,CUT,PH,N]=await Promise.all(['vehicle-models.json','cuts.json','photos.json','money.json'].map(j)),X=await j('vehicles.json'),on=new Set(X.pts.map(p=>p[0])),paged=new Function('CUT','PH','return '+rule)(CUT,PH);
      return V.filter((v,i)=>paged({n:v[0],pts:on.has(i)?[1]:[],spd:v[2],tr:v[6],sell:N.cars[v[0]]||null})).map(v=>v[0])}''', rule)) == {n for n, *_ in V if slug(n) in CARPAGES}
    for u in await pg.eval_on_selector_all('.reads a', 'l=>l.map(a=>a.getAttribute("href"))'): assert os.path.isfile(os.path.join(SITE, u.replace(root, '').strip('/'), 'index.html')), u
    # without JavaScript the start page still says what this is
    c = await pg.context.browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 800}); q = await c.new_page(); await q.goto(URL); assert await q.is_visible('#body a[href="/cars/"]') and await q.is_visible('#body a[href="/about/"]'); await c.close()
async def pins(n):
    m, l = (json.load(open(os.path.join(os.path.dirname(HERE), 'site', f))) for f in ('meta.json', 'places.json')); return [{'k': r[6] if len(r) > 6 and r[6] else f'{m["cats"][r[1]][0]}:{r[2]}:{r[3]}'} for r in l[:n]]
async def broken(s):
    # A file that fails is tried again; if it keeps failing, the page says so and offers a button
    pg = s.pg; n = {'x': 0}
    async def flaky(r):
        n['x'] += 1; await (r.fulfill(status=403) if n['x'] < 3 else r.continue_())
    await pg.route('**/places.json', flaky); await pg.goto(URL); await pg.wait_for_selector('#chips .chip', timeout=15000)
    await pg.unroute('**/places.json'); await pg.route('**/meta.json', lambda r: r.fulfill(status=403)); await pg.reload(); await pg.wait_for_selector('#body button:has-text("Try again")', timeout=15000)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); lane = asyncio.Semaphore(3)
        async def run(f):
            async with lane:
                c = await b.new_context(viewport={'width': 390, 'height': 800}, has_touch=True); pg = await c.new_page(); pg.set_default_timeout(12000); pg.on('pageerror', lambda e: errors.append(f'{f.__name__}: {e}'))
                try: await f(Phone(pg)); print('ok', f.__name__)
                finally: await c.close()
        res = await asyncio.gather(*(run(f) for f in (photo, search, back, pages, route, moved, broken, written_pages)), return_exceptions=True); await b.close()
    bad = [r for r in res if isinstance(r, BaseException)]
    for r in bad: traceback.print_exception(r)
    assert not errors, errors; assert not bad; print('All good')
asyncio.run(main())
