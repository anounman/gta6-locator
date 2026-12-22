"""What things pay: writes site/money.json. Run after 4_photos.py: python3 tools/9_money.py <Leonida-Map>/public/screenshots <sharpened photos>
Without the folders the photos of the new places stay as they are.
pins   {pin key: [least, most, how, security]}  how: t robbery take, v bank vault, k bank teller, s one player saw this amount, c costs this much
       from the texts of Open GTA 6 Map (sources/openmap/locations.json, CC BY 4.0)
more   [type id, name, x, y, note, least, most, how, security, photo in site/p/]: places with money that have no pin yet. Type `stash` is hidden cash, drugs or jewelry
the rest from sources/money/*.json: facts gathered from guides, each with its sources and `sure`"""
import collections, json, math, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; load = lambda f: json.load(open(ROOT + f))
P, CATS = load('site/places.json'), [c[0] for c in load('site/meta.json')['cats']]
SHOP = ['convenience-stores', 'liquor-stores', 'fast-food', 'cafes', 'gas-stations', 'electronics', 'gun-stores', 'bars-clubs']
WHERE = {'Bank': (['banks'], 60), "Smash 'n' Grab": (['jewelry-stores', 'pawn-shops'], 60), 'Payday loan': (['payday-loans'], 60), 'Liquor store': (['liquor-stores', 'convenience-stores'], 60), 'Food and drink': (SHOP, 50),
         'Gang operation': (['illegal-operations', 'criminal-compounds'], 120), 'Safe': (['safes', 'loot-boxes'], 25), 'Hidden package': (['loot-boxes'], 12), 'Yellow Loot Box': (['loot-boxes'], 15), 'Scoop Container': (['scoop-containers'], 30),
         'Cocaine Flamingo': (['cocaine-flamingos'], 15), 'Garage': (['garages'], 40), 'Luxury Watch': (['luxury-watches'], 60)}
picture_name = lambda shot: shot.rsplit('.', 1)[0].replace('gta6-', 'g-') + '.webp'
num = lambda s: int(s.replace(',', '').rstrip('.')); by = collections.defaultdict(list); out = {}; lost = []; more = []; NEW = {'Hidden package': 'stash', 'Bank': 'banks', "Smash 'n' Grab": 'jewelry-stores', 'Safe': 'safes'}
for p in P: by[CATS[p[1]]].append(p)
def picture(shot):
    out = shot.rsplit('.', 1)[0].replace('gta6-', 'g-') + '.webp'
    if not shot: return ''
    if len(sys.argv) > 2:
        from PIL import Image
        big = f'{sys.argv[2]}/{out}'; im = Image.open(big if os.path.exists(big) else f'{sys.argv[1]}/{shot}').convert('RGB'); im.thumbnail((960, 960), Image.LANCZOS); im.save(f'{ROOT}site/p/{out}', quality=66, method=6)
    return out if os.path.exists(f'{ROOT}site/p/{out}') else ''
BAD = set(sum((load('sources/photo-review.json').get(k, []) for k in ('drop', 'wrong', 'adult')), []))
for i, t, n, x, y, d, shot in load('sources/openmap/locations.json'):
    if t not in WHERE: continue
    x, y = x * 32 - 16384, 16384 - y * 32; sec = re.search(r'Security: (\w+)', d); m = re.search(r'Take value: \$([\d,]+) - \$([\d,]+)', d)
    if m: v = [num(m[1]), num(m[2]), 'v' if re.search('Robbery: V|vault', d) else 'k' if re.search('Robbery: T|Teller', d) else 't', sec[1] if sec else '']
    elif t == 'Garage' and (m := re.search(r'Price: \$([\d,]+)', d)): v = [num(m[1]), num(m[1]), 'c', '']
    elif t in ('Safe', 'Yellow Loot Box', 'Scoop Container', 'Cocaine Flamingo', 'Hidden package') and len(a := re.findall(r'\$\s?([\d,]+)(?!\d|\.\d|[kK])', n + ' ' + d)) and len(set(a)) == 1: v = [num(a[0]), num(a[0]), 's', '']
    else: continue
    types, r = WHERE[t]; c = sorted((math.hypot(p[2] - x, p[3] - y), p) for q in types for p in by[q]); c = [p for q, p in c if q <= r]
    if t in NEW and not (c and t != 'Hidden package') and not (c and v[1] < 1000):
        n = re.sub(r"[\s(]*\$[\d,]+\+?,?\s*(cash in|\))?\s*", lambda m: ' (' if '(' in m[0] and ')' not in m[0] else ' ', n).strip(' -') if '(' in n or '$' in n else n
        n = n[0].upper() + n[1:]; more.append([NEW[t], n, round(x), round(y), re.sub(r'\s+', ' ', re.sub(r'\bA member\b', 'Someone', re.sub(r'; (Robbery|Security): .*', '', d))).strip(), *v, '' if picture_name(shot) in BAD else picture(shot)]); continue
    if not c: lost.append((t, n, v)); continue
    k = f'{CATS[c[0][1]]}:{c[0][2]}:{c[0][3]}'
    if k in out and out[k][2] in 'kt' and v[2] == 'v': pass            # the vault says more than the teller
    elif k in out: lost.append(('twice', n, v, out[k])); continue
    out[k] = v
res = {'pins': out, 'more': more}
for f in ('cars', 'robberies', 'jobs'):
    if os.path.exists(ROOT + f'sources/money/{f}.json'): res[f] = load(f'sources/money/{f}.json')
if __name__ == '__main__':
    json.dump(res, open(ROOT + 'site/money.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'places', collections.Counter(k.split(':')[0] + ' ' + v[2] for k, v in out.items())); print(len(more), 'new'); print('not placed:', *lost, sep='\n  ')
