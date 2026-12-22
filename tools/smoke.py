"""Quick check of the main flows on a phone-size screen. Start with: python3 tools/smoke.py"""
import asyncio, base64, functools, http.server, json, os, threading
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
async def main():
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 390, 'height': 800}, has_touch=True)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html', wait_until='domcontentloaded')
        await pg.wait_for_selector('#chips .chip'); title = lambda: pg.inner_text('#ttl')
        for q, want in {'capri construction site': 'Construction site', 'watsen bay': 'Watson Bay', 'dominic brizolato': 'Dominic Brizzolato', 'pegassi vitello': 'Pegassi Vitello', 'skunk ape': 'Skunk Ape'}.items():
            await pg.fill('#q', q); await pg.wait_for_timeout(400); body = await pg.inner_text('#body'); assert want in body, (q, body[:200])
        await pg.click('#clr'); await pg.keyboard.press('Escape'); await pg.click('#bv'); await pg.click('[data-pre="3"]'); assert '35 models' in await pg.inner_text('#sub')
        await pg.click('#body .row >> nth=0'); await pg.click('#cls'); assert await title() == 'Find a vehicle'; await pg.click('#cls')
        await pg.click('#bg'); await pg.click('[data-gi="0"]'); assert 'Portal' in await title(); await pg.click('#cls')
        await pg.fill('#q', 'gouwan'); await pg.press('#q', 'Enter'); await pg.click('#fnd'); await pg.reload(); await pg.wait_for_selector('#chips .chip'); await pg.click('#bp'); assert '1 of 480 cards' in await pg.inner_text('#body')
        # Where am I: a simulated photo with a known point, then a mirrored one that looks like the map but must be refused
        here = os.path.dirname(os.path.abspath(__file__)); await pg.click('#cls'); await pg.click('#bw'); assert await title() == 'Where am I?'
        async with pg.expect_file_chooser() as fc: await pg.click('#pk')
        await (await fc.value).set_files(os.path.join(here, 'photo-map.jpg')); await pg.wait_for_selector('#sh', timeout=60000); assert await title() == 'Found the area'
        q = await pg.locator('#sh canvas').bounding_box(); await pg.mouse.click(q['x'] + 569.6 / 1280 * q['width'], q['y'] + 496.2 / 960 * q['height'])
        assert await title() == 'You are here'; x, y = map(int, (await pg.get_attribute('#sh', 'data-at')).split(',')); assert abs(x + 5088) < 60 and abs(y - 7136) < 60, (x, y)
        await pg.click('#ml .row >> nth=0'); await pg.click('#cls'); assert await title() == 'You are here'
        await pg.set_input_files('#ph', os.path.join(here, 'photo-not-map.jpg')); await pg.wait_for_selector('#pk', timeout=60000); assert 'could not find' in await title()
        await pg.set_input_files('#ph', __file__); await pg.wait_for_function("document.getElementById('ttl').textContent === 'That file did not open'")
        await b.close()
    assert not errors, errors; print('All good')
asyncio.run(main())
