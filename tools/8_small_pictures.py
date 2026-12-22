"""Small versions (336 px wide) of the landmark photos that stand on the map, from site/p/ into site/th/.
The list is `marks` in site/cuts.json. Run it after tools/4_photos.py."""
import json, os
from PIL import Image
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/site/'; marks = json.load(open(SITE + 'cuts.json'))['marks']; os.makedirs(SITE + 'th', exist_ok=True)
for f in marks:
    im = Image.open(SITE + 'p/' + f).convert('RGB'); im.resize((336, round(336 * im.height / im.width)), Image.LANCZOS).save(SITE + 'th/' + f, quality=78, method=5)
for f in set(os.listdir(SITE + 'th')) - set(marks): os.remove(SITE + 'th/' + f)
print(len(marks), 'pictures')
