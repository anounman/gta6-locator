"""Cut the in-game map look into site/g/, laid out like site/t/. Prints the tile list for GT in site/app.js.
Needs sources/gtadb with maps/tiles/6/day/5 checked out (see CLAUDE.md), or pass that folder: python3 tools/6_game_tiles.py <folder>"""
import os, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else ROOT + '/sources/gtadb/maps/tiles/6/day/5'
Image.MAX_IMAGE_PIXELS = None; COLS, ROWS = 64, 84           # 256 m each, from x -12288, y 12288
sea = Image.open(f'{SRC}/5,17,17.jpg').convert('RGB').getpixel((5, 5)); im = Image.new('RGB', (COLS * 256, ROWS * 256), sea)
for r in range(ROWS):
    for c in range(COLS):
        p = f'{SRC}/5,{r + 16},{c + 16}.jpg'
        if os.path.exists(p):
            t = Image.open(p).convert('RGB'); im.paste(t, (c * 256, r * 256))
print('sea', '#%02x%02x%02x' % sea); os.makedirs(ROOT + '/site/g', exist_ok=True); idx = []; size = 0
for z in (4, 3, 2, 1):
    n = 1 if z == 1 else 0
    if z == 1: im.save(ROOT + '/site/g/1_0_0.webp', quality=74)
    else:
        for y in range((im.height + 2047) // 2048):
            for x in range((im.width + 2047) // 2048):
                t = Image.new('RGB', (2048, 2048), sea); t.paste(im.crop((x * 2048, y * 2048, min(im.width, x * 2048 + 2048), min(im.height, y * 2048 + 2048))))
                # open sea: skip it. The page paints the sea itself
                g = t.resize((64, 64), Image.BOX).convert('HSV').split()[0].getextrema()
                if g[1] - g[0] < 14: continue
                f = f'{ROOT}/site/g/{z}_{x}_{y}.webp'; t.save(f, quality=62, method=4); size += os.path.getsize(f); idx.append(f'{z}_{x}_{y}')
    if z > 1: im = im.resize((im.width // 2, im.height // 2), Image.BOX)
print(len(idx), 'tiles', size // 1024, 'KB'); print(' '.join(idx))
