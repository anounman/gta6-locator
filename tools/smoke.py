"""Quick check of the main flows on a phone-size screen. Start with: python3 tools/smoke.py"""
import asyncio, functools, http.server, os, threading
from playwright.async_api import async_playwright
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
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
        await b.close()
    assert not errors, errors; print('All good')
asyncio.run(main())
