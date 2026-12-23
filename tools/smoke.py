"""Quick check of the main flows on a phone-size screen. Start with: python3 tools/smoke.py"""
import asyncio, base64, functools, http.server, json, os, re, threading, traceback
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
# square-cut everywhere: no circles, no pills
assert not re.search(r'border-radius:(?!0)', css + page) and '.arc(' not in page and '<circle' not in page
cuts = json.load(open(os.path.join(SITE, 'cuts.json'))); assert {c[0] + '.webp' for c in cuts['cuts'].values()} == set(os.listdir(os.path.join(SITE, 'car'))); assert set(cuts['marks']) <= {m[3] for m in PH['marks']} and set(cuts['marks']) <= set(os.listdir(os.path.join(SITE, 'th')))
for d in 'tgn': assert set(re.search(d.replace('n', 'g') + r":new Set\('([^']+)'", page)[1].split()) == {f[:-5] for f in os.listdir(os.path.join(SITE, d))} - {'1_0_0'}, d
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
    await pg.click('#clr'); await pg.keyboard.press('Escape'); await pg.click('#bv'); await pg.click('[data-pre="3"]'); assert '35 models' in await pg.text_content('#sub')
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
    await s.fresh(); await s.find('skunk ape'); await pg.click('#rte'); await pg.click('#np'); await pg.wait_for_timeout(1300); await pg.mouse.click(200, 300); await pg.wait_for_selector('#s1'); await s.close()
async def moved(s):
    # The old addresses hand their ticks to the new one, and links to a page still open it
    pg = s.pg; old, mid, new = 'gta6-locator.vercel.app', 'gta6guru.vercel.app', 'www.vicefinder.site'; site = os.path.join(os.path.dirname(HERE), 'site')
    async def serve(r):
        f = os.path.join(site, r.request.url.split('/', 3)[3].split('?')[0].split('#')[0] or 'index.html')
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
        res = await asyncio.gather(*(run(f) for f in (photo, search, pages, route, moved, broken)), return_exceptions=True); await b.close()
    bad = [r for r in res if isinstance(r, BaseException)]
    for r in bad: traceback.print_exception(r)
    assert not errors, errors; assert not bad; print('All good')
asyncio.run(main())
