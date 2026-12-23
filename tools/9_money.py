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
FIND = load('sources/finds/pins.json')['pins']; later = {(q[1], q[2], q[3]) for q in FIND}
for p in P:
    if (p[0], p[2], p[3]) not in later: by[CATS[p[1]]].append(p)      # places from sources/finds/ take no amounts, so the keys below stay the same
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
more += [[t, n, x, y, d, None, None, '', '', picture(shot)] for t, n, x, y, d, shot in FIND if t == 'stash']      # nobody wrote down an amount
res = {'pins': out, 'more': more}
# sources/money/: amounts from guides, each checked against a second one (`sure`). The page gets the short form:
# cars name -> [least, most, sure, who buys (index into buyers), cost to register if vehicle-models.json has none]; `typical` = first sale, clean car, Chapter 3 or later
C, J, B = (load(f'sources/money/{f}.json') for f in ('cars', 'jobs', 'robberies'))
who = sorted({c['buyer'] for c in C['cars'].values()}); reg = {m[0]: m[7] for m in load('site/vehicle-models.json')}
res['buyers'] = who; res['nobody'] = C['noBuyer']; res['cars'] = {}
for n, c in C['cars'].items():
    a, b = (c['typical'],) * 2 if c.get('typical') and c['sure'] else (c['min'], c['max'])
    r = [a, b, int(c['sure']), who.index(c['buyer'])]; s = c.get('registerSeen')
    if not reg.get(n) and isinstance(s, int) and c['sure']: r.append(s)
    res['cars'][n] = r
# prices of cars the guides had none for: one car database saw them, so they stay marked as not sure
V = {m[0]: m for m in load('site/vehicle-models.json')}; TOY = ('Boats', 'Planes', 'Helicopters'); seen = {n: q['sell'] for n, q in load('sources/finds/ratings.json')['cars'].items() if q.get('sell')} | {q['name']: q['sell'] for q in load('sources/finds/standouts.json')['cars'] if q.get('sell')}
res['nobody'] = sorted({*res['nobody'], *(q['name'] for q in load('sources/finds/standouts.json')['cars'] if V[q['name']][1] in TOY)})
for n, a in seen.items():
    if n not in res['cars'] and n not in res['nobody'] and V[n][1] not in TOY: res['cars'][n] = [a, a, 0, 0]
# who buys follows from the tracker wherever we know it: all prices checked twice agree with this
for n, r in res['cars'].items():
    if r[3] == 0 and n in V: r[3] = {'N': 1, 'S': 2, 'A': 4}.get(V[n][6], 0)
SELL = 'cards doubloons kenton-treasures meteorites cocaine-flamingos rare-animals'.split(); res['types'] = {}
for k, t in [*J['types'].items(), *B['types'].items(), ('vault', B['other']['bank-vaults'])]:
    if not t['max'] or k in ('pool', 'contact-cars'): continue
    label = 'Whole set sells for' if t.get('per') == 'set' else 'Sells for' if k in SELL or k.startswith('cards-') else 'First place pays' if k in ('races', 'drone-races') else 'Usually pays'
    res['types'][k] = {'min': t['min'], 'max': t['max'], 'l': label, **{a: t[a] for a in ('note', 'from', 'needs', 'again', 'marked') if t.get(a)}, **({} if t['sure'] else {'un': 1})}
short = lambda L: [[h['name'], h.get('chapter') or 0, h['min'], h['max'], h['note'], h.get('best', ''), int(h['sure'])] for h in L if h['min'] or h['max']]
res['heists'] = short(J['heists']); res['work'] = [h for h in short(J['work']) if (h[3] or 0) >= 1000 and h[2] is None or (h[2] or 0) >= 0]
res['secrets'] = {k: [s['min'], s['max'], s['note']] for k, s in J['secrets'].items() if s['max']}
res['fences'] = [[f['name'], f['where'], f['takes'], f.get('from') or '', f.get('note') or ''] for f in B['fences']]
if __name__ == '__main__':
    json.dump(res, open(ROOT + 'site/money.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'places', collections.Counter(k.split(':')[0] + ' ' + v[2] for k, v in out.items())); print(len(more), 'new'); print('not placed:', *lost, sep='\n  ')
