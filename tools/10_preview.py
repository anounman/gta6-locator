"""Makes site/og.jpg (the picture Twitter, WhatsApp and others show for a link) and the home screen icons.
Run: python3 tools/10_preview.py   (needs playwright and Pillow)"""
import functools, http.server, io, json, os, threading
from PIL import Image
from playwright.sync_api import sync_playwright
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=SITE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
N = sum(not v[0].endswith(' Rentals') for v in json.load(open(f'{SITE}/vehicle-models.json')))      # as real() in index.html counts
PIN = 'M5 2.5H16L19 5.5V13L12 21.5L5 13ZM9 10H15M12 7V13'
FONT = "@font-face{font-family:BS;src:url(fonts/bs.woff2);font-weight:100 900}*{box-sizing:border-box;margin:0}"
tiles = ''.join(f'<img src="n/3_{x}_{y}.webp" style="left:{(x - 1) * 620}px;top:{y * 620}px">' for x in (1, 2, 3) for y in range(5) if os.path.exists(f'{SITE}/n/3_{x}_{y}.webp'))
CARD = f"""<base href="/"><style>{FONT}body{{width:1200px;height:630px;overflow:hidden;background:#080b18;color:#fff;font-family:BS;text-transform:uppercase;position:relative}}
.sky{{position:absolute;inset:0;background:linear-gradient(#141a52 0,#5a2470 26%,#c2325f 50%,#ff8a4a 74%,#a8465a 90%)}}
.map{{position:absolute;left:-560px;top:-1440px;width:1860px;height:3100px}}.map img{{position:absolute;width:620px;height:620px}}
.low{{position:absolute;inset:0;background:linear-gradient(90deg,#080b18f2 0,#080b18c0 36%,#080b1800 66%),linear-gradient(#080b1800 55%,#080b18e6)}}
.car{{position:absolute;right:14px;bottom:26px;width:690px;filter:drop-shadow(0 26px 22px #000c)}}
h1{{position:absolute;left:56px;top:98px;font:900 146px/.84 BS;letter-spacing:-.01em}}h1 i{{font-style:normal;color:#ffd23f}}
.tag{{position:absolute;left:0;top:34px;background:#d4124f;padding:9px 34px 10px 56px;font:800 34px/1 BS;clip-path:polygon(0 0,100% 0,calc(100% - 16px) 100%,0 100%)}}
.f{{position:absolute;left:56px;bottom:36px;display:flex;gap:12px}}.f b{{background:#12162eee;border-top:6px solid #ffd23f;padding:10px 18px 12px;font:900 46px/.9 BS}}.f small{{display:block;font:700 22px/1 BS;color:#c9cde4;margin-top:6px}}</style>
<div class="sky"></div><div class="map">{tiles}</div><div class="low"></div><img class="car" src="car/mojito-tempesta.webp"><div class="tag">ViceFinder, unofficial fan map</div>
<h1>Find<br><i>anything</i><br>in GTA 6</h1><div class="f"><b>{N}<small>cars &amp; more</small></b><b>480<small>cards</small></b><b>Cash<small>&amp; secrets</small></b></div>"""
ICON = f"""<style>*{{margin:0}}body{{width:512px;height:512px;background:#d4124f;display:grid;place-items:center}}</style><svg width="300" height="300" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="square" stroke-miterlimit="8"><path d="{PIN}"/></svg>"""
with sync_playwright() as p:
    b = p.chromium.launch(); q = b.new_page(viewport={'width': 1200, 'height': 630}); q.goto(f'http://127.0.0.1:{srv.server_port}/style.css')

    def shot(html, w, h):
        q.set_viewport_size({'width': w, 'height': h}); q.set_content(html, wait_until='networkidle'); q.evaluate('document.fonts.ready'); q.wait_for_timeout(300)
        return Image.open(io.BytesIO(q.screenshot())).convert('RGB')
    shot(CARD, 1200, 630).save(f'{SITE}/og.jpg', quality=86, optimize=True, progressive=True)
    i = shot(ICON, 512, 512); i.save(f'{SITE}/icon-512.png', optimize=True); i.resize((180, 180), Image.LANCZOS).save(f'{SITE}/icon-180.png', optimize=True); b.close()
print('og.jpg', os.path.getsize(f'{SITE}/og.jpg') // 1024, 'KB')
