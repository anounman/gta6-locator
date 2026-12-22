"""Join the traced road lines into a network that can be routed on. Writes site/roads.json. Needs: pip install shapely
python3 tools/5_roads.py            python3 tools/5_roads.py --trace  also finds the missing links again (needs sources/day.npy, scipy, scikit-image)
Input: sources/openmap/roads.json (Open GTA 6 Map, CC BY 4.0), loose lines traced from the game's own map tiles.
Output: {"n": [x,y, x,y, ...], "e": [[from, to, kind, dx,dy, dx,dy, ...], ...]} in metres. The shape of a road is stored
as steps from the first node, without its last point. kind: 0 highway, 1 main road, 2 street, 3 track.
Also "c": outlines of the land [x,y, ...] and "s": highway signs [name, x, y]."""
import collections, json, math, os, sys, warnings
warnings.filterwarnings('ignore', category=FutureWarning)
from shapely import STRtree
from shapely.geometry import LineString, Point
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIND = {'highway': 0, 'main': 1, 'street': 2, 'minor': 3}
JOIN = 14   # an end this close to another road joins it, metres
SIMPLE = 2.0                                             # allowed error when thinning the shapes, metres
raw = json.load(open(ROOT + '/sources/openmap/roads.json'))['features']
lines, kinds = [], []
for f in raw:
    c = [(x * 32 - 16384, 16384 - y * 32) for x, y in f['geometry']['coordinates']]
    c = [p for i, p in enumerate(c) if not i or p != c[i - 1]]
    if len(c) > 1: lines.append(LineString(c)); kinds.append(KIND[f['properties']['kind']])
raw_lines = list(lines)
def network(lines, kinds):
    tree = STRtree(lines)
    cuts = collections.defaultdict(list)      # line -> [(distance along it, point id)]
    pts, parent = [], []
    def point(x, y): pts.append((x, y)); parent.append(len(pts) - 1); return len(pts) - 1
    def root(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    ends = []
    for i, l in enumerate(lines):
        a, b = point(*l.coords[0]), point(*l.coords[-1]); cuts[i] += [(0, a), (l.length, b)]; ends += [(i, a, 0), (i, b, l.length)]
    for i, a, at in ends:                      # ends that stop at, or just short of, another road
        p = Point(pts[a])
        for j in tree.query(p.buffer(JOIN)):
            l = lines[j]; d = l.distance(p)
            if d > JOIN: continue
            s = l.project(p)
            if j == i and (abs(s - at) < 3 * JOIN): continue
            if s < 6: k = cuts[j][0][1]
            elif s > l.length - 6: k = cuts[j][1][1]
            else: q = l.interpolate(s); k = point(q.x, q.y); cuts[j].append((s, k))
            parent[root(a)] = root(k)
    for i, l in enumerate(lines):              # crossings. Highways pass over other roads, so they only join at ends
        if kinds[i] == 0: continue
        for j in tree.query(l, predicate='crosses'):
            if j <= i or kinds[j] == 0: continue
            x = l.intersection(lines[j])
            for q in getattr(x, 'geoms', [x]):
                if q.geom_type == 'Point':
                    a, b = point(q.x, q.y), point(q.x, q.y); parent[a] = b; cuts[i].append((l.project(q), a)); cuts[j].append((lines[j].project(q), b))
    group = collections.defaultdict(list)
    for a in range(len(pts)): group[root(a)].append(pts[a])
    pos = {r: (sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)) for r, g in group.items()}
    edges = {}
    for i, l in enumerate(lines):
        c = sorted(cuts[i]); xy = list(l.coords); along = [0]
        for a, b in zip(xy, xy[1:]): along.append(along[-1] + math.dist(a, b))
        for (s, a), (t, b) in zip(c, c[1:]):
            a, b = root(a), root(b); mid = [p for p, d in zip(xy, along) if s < d < t]
            if a == b and t - s < 60: continue
            shape = LineString([pos[a], *mid, pos[b]]).simplify(SIMPLE); key = (min(a, b), max(a, b), round(shape.length / 8))
            if key not in edges or kinds[i] < edges[key][2]: edges[key] = (a, b, kinds[i], list(shape.coords), shape.length)
    return pos, edges
def highways():
    """Stretches of highway that the source leaves out: the middle of the cream-coloured roads, where no source highway runs."""
    import numpy as np
    from scipy import ndimage as nd
    from skimage.morphology import skeletonize
    from PIL import Image, ImageDraw
    im = np.asarray(DAY).astype(np.int16); lo, hi = im.min(2), im.max(2); b, g = im[..., 0], im[..., 1]
    m = (lo > 165) & (hi - lo < 60) & (b + 8 < g); m = nd.binary_closing(m, np.ones((3, 3)), iterations=4); del im, lo, hi, b, g
    lab, n = nd.label(m); size = np.bincount(lab.ravel()); m = (size > 500)[lab] & (lab > 0)
    sk = skeletonize(m); have = Image.new('L', (DAY.shape[1], DAY.shape[0])); d = ImageDraw.Draw(have)
    for l, k in zip(lines, kinds):
        if k == 0: d.line([((x + 12288) / 2, (12288 - y) / 2) for x, y in l.coords], fill=1)
    sk &= nd.distance_transform_edt(np.asarray(have) == 0) > 6
    P = set(zip(*map(lambda a: a.tolist(), np.nonzero(sk)))); near = lambda p: [q for q in ((p[0] + i, p[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j) if q in P]
    nb = {p: near(p) for p in P}; stop = {p for p in P if len(nb[p]) != 2}; out, seen = [], set()
    for p in stop:
        for q in nb[p]:
            if (p, q) in seen: continue
            w = [p, q]
            while w[-1] not in stop:
                nx = [z for z in nb[w[-1]] if z != w[-2]]
                if not nx: break
                w.append(nx[0])
                if len(w) > 9000: break
            seen.add((p, q)); seen.add((w[-1], w[-2])); out.append(w)
    deg = collections.Counter(z for w in out for z in (w[0], w[-1])); keep = []
    for w in out:
        ends = [deg[w[0]] == 1, deg[w[-1]] == 1]
        if len(w) * 2 < 60 and any(ends): continue                    # spurs of the skeleton
        v = np.median([DAY[r, c] for r, c in w[::3]], 0)
        if v.min() < 160: continue                                    # grass between two carriageways
        l = LineString([(c * 2 - 12288, 12288 - r * 2) for r, c in w]).simplify(3); keep.append([3 if v[0] > v[1] + 4 else 0] + [[round(x), round(y)] for x, y in l.coords])
    print('missing highway pieces', len(keep), 'km', round(sum(LineString(k[1:]).length for k in keep) / 1000, 1)); return keep
def trace():
    """The source has gaps where wide highways merge. From each loose end, follow road-coloured pixels of the game map to the next road."""
    import numpy as np
    from concurrent.futures import ProcessPoolExecutor
    from scipy.sparse import coo_matrix
    global DAY, NET, GRAPH, IDS, TREE, EDGE
    DAY = np.load(ROOT + '/sources/day.npy', mmap_mode='r'); extra = highways(); lines.extend(LineString(g[1:]) for g in extra); kinds.extend(g[0] for g in extra); pos, edges = network(lines, kinds); EDGE = list(edges.values()); IDS = {}
    for a, b, *_ in EDGE: IDS.setdefault(a, len(IDS)); IDS.setdefault(b, len(IDS))
    w = [(IDS[a], IDS[b], d) for a, b, k, s, d in EDGE]; GRAPH = coo_matrix(([q[2] for q in w], ([q[0] for q in w], [q[1] for q in w])), shape=(len(IDS),) * 2).tocsr()
    TREE = STRtree([LineString(q[3]) for q in EDGE]); deg = collections.Counter(v for q in EDGE for v in q[:2])
    loose = [(v, pos[v], q[2]) for q in EDGE for v in q[:2] if deg[v] == 1]
    with ProcessPoolExecutor() as pool: got = [g for g in pool.map(follow, loose, chunksize=8) if g]
    for g in got: lines.append(LineString(g[1:])); kinds.append(g[0])
    near = weld(); del lines[len(raw_lines):], kinds[len(raw_lines):]
    json.dump(extra + got + near, open(ROOT + '/sources/openmap/links.json', 'w'), separators=(',', ':')); print('loose ends', len(loose), 'joined', len(got), 'by kind', collections.Counter(g[0] for g in got))
def weld():
    """Junctions that almost touch on the map but are far apart by road: join them."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    pos, edges = network(lines, kinds); E = list(edges.values()); ids = {v: i for i, v in enumerate(dict.fromkeys(v for q in E for v in q[:2]))}; xy = [pos[v] for v in ids]; kind = {}
    for a, b, k, *_ in E:
        for v in (a, b): kind[ids[v]] = min(kind.get(ids[v], 9), k)
    G = coo_matrix(([q[4] for q in E], ([ids[q[0]] for q in E], [ids[q[1]] for q in E])), shape=(len(xy),) * 2).tocsr()
    pairs = sorted((math.dist(xy[a], xy[b]), a, b) for a, b in cKDTree(xy).query_pairs(48)); src = sorted({a for _, a, b in pairs}); at = {a: i for i, a in enumerate(src)}; out, used = [], set()
    far = [(a, b, d) for i in range(0, len(src), 500) for D in [dijkstra(G, directed=False, indices=src[i:i + 500], limit=1200)] for d, a, b in pairs if i <= at[a] < i + 500 and D[at[a] - i][b] > (600 if d < 30 else 1100)]
    for a, b, d in sorted(far, key=lambda q: q[2]):
        if a in used or b in used: continue
        used |= {a, b}; out.append([max(kind[a], kind[b]), [round(v, 1) for v in xy[a]], [round(v, 1) for v in xy[b]]])
    print('almost touching, now joined', len(out)); return out
def follow(job):
    import numpy as np
    from scipy.sparse.csgraph import dijkstra
    from skimage.graph import MCP_Geometric
    v, (x, y), kind = job; R = 520 if kind < 2 else 90; W = R // 2; c0, r0 = int((x + 12288) / 2), int((12288 - y) / 2); H_, W_ = DAY.shape[:2]
    if not (W < r0 < H_ - W and W < c0 < W_ - W): return None
    im = np.array(DAY[r0 - W:r0 + W + 1, c0 - W:c0 + W + 1]).astype(int); lo, hi = im.min(2), im.max(2)
    road = (lo > 176) & (hi - lo < 34); cream = road & (im[..., 0] + 8 < im[..., 1]); cost = np.where(cream, 1.0, np.where(road, 1.6 if kind == 0 else 1.0, 14.0))
    mcp = MCP_Geometric(cost); far, _ = mcp.find_costs([(W, W)], max_cumulative_cost=R * .8)
    gd = dijkstra(GRAPH, directed=False, indices=IDS[v], limit=R * 5); best = None
    for j in TREE.query(Point(x, y).buffer(R)):
        a, b, k, shape, length = EDGE[j]; l = LineString(shape)
        for t in np.arange(0, l.length + 1, 8):
            q = l.interpolate(t); r, c = int((12288 - q.y) / 2) - r0 + W, int((q.x + 12288) / 2) - c0 + W
            if not (0 <= r <= 2 * W and 0 <= c <= 2 * W) or not np.isfinite(far[r, c]) or far[r, c] > R * .8 or v in (a, b): continue
            f = far[r, c]; around = min(gd[IDS[a]] + t, gd[IDS[b]] + l.length - t)
            if (best is None or f < best[0]) and around > 6 * f + 120: best = (f, r, c, q.x, q.y)     # f is in pixels of 2 m
    if not best: return None
    path = mcp.traceback((best[1], best[2])); on = sum(bool(road[p]) for p in path) / len(path)
    if len(path) > 12 and on < .8: return None
    return [kind, [round(x), round(y)]] + [[(c + c0 - W) * 2 - 12288, 12288 - (r + r0 - W) * 2] for r, c in path[4:-2:5]] + [[round(best[3]), round(best[4])]]
if '--trace' in sys.argv: trace()
links = ROOT + '/sources/openmap/links.json'
if os.path.exists(links):
    for g in json.load(open(links)): lines.append(LineString(g[1:])); kinds.append(g[0])
pos, edges = network(lines, kinds)
comp = {}
def croot(a):
    comp.setdefault(a, a)
    while comp[a] != a: comp[a] = comp[comp[a]]; a = comp[a]
    return a
for a, b, *_ in edges.values(): comp[croot(a)] = croot(b)
size = collections.Counter()
for a, b, k, s, d in edges.values(): size[croot(a)] += d
total = sum(size.values()); print('road km', round(total / 1000), 'largest networks', [f'{v / total:.1%}' for _, v in size.most_common(6)], 'networks', len(size))
keep = [e for e in edges.values() if size[croot(e[0])] >= 250]   # specks are tracing noise
ids, n, e = {}, [], []
def nid(a):
    if a not in ids: ids[a] = len(ids); n.extend(round(v) for v in pos[a])
    return ids[a]
for a, b, k, s, d in keep:
    a, b = nid(a), nid(b); row = [a, b, k]; x, y = n[a * 2], n[a * 2 + 1]
    for px, py in s[1:-1]: px, py = round(px), round(py); row += [px - x, py - y]; x, y = px, py
    e.append(row)
from shapely.geometry import Polygon
M = lambda q: (q[0] * 32 - 16384, 16384 - q[1] * 32)
coast = []                                 # outlines of the land, for hints such as "90 m from the east coast"
for poly in json.load(open(ROOT + '/sources/openmap/land.json')):
    g = Polygon([M(q) for q in poly[0]])
    if g.area > 40000: coast.append([round(v) for q in g.exterior.simplify(10).coords for v in q])
signs = [[r['ref'], *map(round, M((r['x'], r['y'])))] for r in json.load(open(ROOT + '/sources/openmap/routes.json'))]
out = ROOT + '/site/roads.json'; json.dump({'n': n, 'e': e, 'c': coast, 's': signs}, open(out, 'w'), separators=(',', ':')); print(len(ids), 'junctions', len(e), 'roads', os.path.getsize(out) // 1024, 'KB')
