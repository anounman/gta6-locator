// "Where in Leonida?" Five photos a day, the same five for everybody, and "Dare a friend": one photo, one tap.
// No server: the date picks the photos, and a dare lives in its link. open(what, arg, api) is called by the main page.
let api, L0 = null, raf = 0, gm = null, tick = 0, back = null, frozen = [], cur = null, wait = 0, start = 0, sized = null, watch = null, busy = false;
const DAY = 864e5, DAY0 = Date.UTC(2026, 10, 18); // 19 November 2026 is No. 1
export const today = (t = new Date()) => Math.max(1, Math.round((Date.UTC(t.getFullYear(), t.getMonth(), t.getDate()) - DAY0) / DAY));
const $ = (s, r = L0) => r.querySelector(s), $$ = (s, r = L0) => [...r.querySelectorAll(s)], nf = n => Math.round(n).toLocaleString('en-US');
const calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches, E = s => api.esc(s);
const I = { x: 'M5 5L19 19M19 5L5 19', big: 'M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15', small: 'M9 4V9H4M20 9H15V4M15 20V15H20M4 15H9V20', share: 'M12 15V3M7 8L12 3L17 8M4 13V21H20V13', save: 'M12 3V15M7 10L12 15L17 10M4 21H20', send: 'M3 11L21 3L15 21L11 13Z', plus: 'M12 4V20M4 12H20', minus: 'M4 12H20' };
const ic = n => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${I[n]}"/></svg>`;

// Blocked storage must not hand out a second go: what was written is also kept here until the page is left.
const mem = {}, get = k => { let v; try { v = api.store(k) } catch { } return v ?? mem[k] }, put = (k, v) => { mem[k] = v; try { api.store(k, v) } catch { } };

/* ---------- which photos ---------- */
const id = m => m.f.replace(/\.\w+$/, '').replace(/^b-L/, '');
// Easy ones first. OUT shows its own name in big letters, so a search would give it away. Anything not listed counts as hard.
const EASY = '438 187 196 2731 317 185 671 70 1604 127 168 113'.split(' '),
  MID = '1570 3017 245 150 1548 1883 158 1977 262 1006 1039 1559 3422 430 609 482 871 333 672 833 3754 3764 1498 195'.split(' '),
  OUT = '1197 7123 7117 676 2754 393 931 300 3648 5251 6229 1676'.split(' ');
const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 };
const mix = (l, seed) => { const r = rnd(seed), a = [...l].sort(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a };
const byId = () => new Map(api.marks.map(m => [id(m), m]));
// Five piles, one per round. Each pile runs through completely before a photo comes back.
function piles() {
  const have = byId(), half = a => [a.filter((_, i) => i % 2 === 0), a.filter((_, i) => i % 2)], e = mix(EASY.filter(x => have.has(x)), 9176), m = half(mix(MID.filter(x => have.has(x)), 411)),
    h = half(mix([...have.keys()].filter(x => !EASY.includes(x) && !MID.includes(x) && !OUT.includes(x)), 87)), P = [e, ...m, ...h];
  if (P.every(p => p.length)) return P;
  const all = mix([...have.keys()], 5); return [0, 1, 2, 3, 4].map(k => all.filter((_, i) => i % 5 === k));
}
function five(n) { const M = byId(); return piles().map((p, k) => { const l = p.length, lap = Math.floor(n / l); return M.get(p[(n + lap * [0, 1, 2, 0, 1][k]) % l]) }) }
function practice() {
  const M = byId(), no = new Set([...five(today()), ...five(today() + 1)].map(id)); let seen = get('seen'); if (!Array.isArray(seen)) seen = [];
  const L = piles().map(p => { let c = p.filter(x => !no.has(x) && !seen.includes(x)); if (!c.length) { seen = seen.filter(x => !p.includes(x)); c = p.filter(x => !no.has(x)) } if (!c.length) c = p; const x = c[Math.floor(Math.random() * c.length)]; seen.push(x); return M.get(x) });
  put('seen', seen); return L;
}

/* ---------- points ---------- */
const points = d => d < 60 ? 1000 : Math.round(1000 * Math.exp(-(d - 60) / 3000)); // 1 km off gives 731, 3 km 375, 8 km 71
const RANK = [[4600, 'Location scout'], [3800, 'Taxi driver'], [2800, 'Local'], [1600, 'Snowbird'], [0, 'Tourist']], rank = t => RANK.find(r => t >= r[0])[1];
const SQ = p => p >= 900 ? 0 : p >= 600 ? 1 : p >= 300 ? 2 : 3, EMO = ['🟩', '🟨', '🟧', '🟥'], sum = R => R.reduce((a, r) => a + r.p, 0);
const sq = p => `<i class="q q${SQ(p)}"></i>`, away = d => d < 60 ? 'Spot on' : api.dist(d) + ' away';
const okR = r => r && Number.isFinite(r.p) && Number.isFinite(r.d) && Array.isArray(r.g) && r.g.every(Number.isFinite);
const saved = () => { const s = get('play'); return s && s.d === today() && Array.isArray(s.r) && s.r.length && s.r.length < 6 && s.r.every(okR) ? s : null };
const streak = () => { const s = get('streak'); return s && s.d >= today() - 1 ? s.n : 0 };
const dares = () => { const s = get('dares'); return s && typeof s === 'object' && !Array.isArray(s) ? s : {} };

/* ---------- the layer ---------- */
let css; const style = () => css ||= new Promise((ok, no) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = new URL('./play.css', import.meta.url); l.onload = ok; l.onerror = () => { css = null; l.remove(); no(new Error('play.css did not load')) }; document.head.append(l) });
export async function open(what, arg, a) {
  const my = ++wait; await style(); if (my !== wait) return; api = a; if (!L0) mount();
  if (!(api.marks?.length > 4)) return broken('No photos yet', 'The photos did not load. Check your connection and try again.', false);
  if (what === 'dare') return dared(String(arg ?? ''));
  if (what === 'daresend') { const m = api.marks.find(m => m.i === +arg); return m ? send([{ m, d: null }], 0) : play() }
  play();
}
function mount() {
  back = document.activeElement; L0 = document.createElement('div'); L0.className = 'ov'; L0.id = 'ov-play'; L0.tabIndex = -1; L0.setAttribute('role', 'dialog'); L0.setAttribute('aria-modal', 'true');
  frozen = [...document.body.children].filter(e => e.id !== 'toast' && !e.inert && !/^(SCRIPT|STYLE|LINK)$/.test(e.tagName)); frozen.forEach(e => e.inert = true); document.body.append(L0); document.addEventListener('keydown', key, true); document.addEventListener('visibilitychange', fresh); addEventListener('popstate', gone);
  // The score picture opens on top and wakes the page up when it closes. The game is still open then, so the page goes back to sleep.
  watch = new MutationObserver(() => { if (L0 && !L0.inert) frozen.forEach(e => e.inert = true) }); watch.observe(L0, { attributeFilter: ['inert'] });
}
const gone = () => close(), fresh = () => { if (start && !document.hidden && start !== today()) play() }; // Back closes the game; a start screen left open overnight shows the new day
const key = e => {
  const w = L0 && !L0.inert && $('.photo.slide'), go = { ArrowLeft: -90, ArrowRight: 90 }[e.key]; if (w && go) { w.scrollLeft += go; return e.preventDefault() }
  if (e.key !== 'Escape' || !L0 || L0.inert) return; e.stopPropagation(); e.preventDefault(); const f = $('.copy .btn') || $('.photo.full .exp'); f ? f.click() : close();
};
function clean() { cancelAnimationFrame(raf); clearInterval(tick); gm?.off(); gm = null; cur = null; start = 0; sized && removeEventListener('resize', sized); sized = null }
export function close(quiet) {
  wait++; if (!L0) return; const k = cur; clean(); watch.disconnect(); document.removeEventListener('keydown', key, true); document.removeEventListener('visibilitychange', fresh); removeEventListener('popstate', gone); L0.remove(); L0 = null; frozen.forEach(e => e.inert = false); frozen = []; back?.isConnected && back.focus?.({ preventScroll: true });
  if (quiet !== true) { api.close(); if (k?.kind === 'day' && k.R.length < 5) api.toast(k.n !== today() ? 'A new day has started. Five new photos are ready.' : k.R.length ? 'Your game is saved. Carry on any time today.' : 'Your five photos will wait for you today.') }
}
// One screen at a time. The first button is not focused by force: a phone would show a frame around it.
function screen(html, name, cls = '') { clean(); L0.setAttribute('aria-label', name); L0.innerHTML = `<div class="scr ${cls}"><button class="sq x" aria-label="Close">${ic('x')}</button>${html}</div>`; $('.x').onclick = close; L0.focus({ preventScroll: true });
  const e = $('.scr'), t = performance.now(); e.addEventListener('click', q => { if (q.detail && q.timeStamp - t < 400) { q.stopPropagation(); q.preventDefault() } }, true); return e; // the second half of a double tap belongs to the screen before
}
// The main page takes broken pictures out of the document, so each one is put back before the second try.
function src(im, m, small) {
  const dir = small ? ['th/', 'p/'] : ['p/', 'th/'], box = im.parentNode, next = im.nextSibling; let n = 0;
  im.onerror = () => { if (!im.isConnected && box.isConnected) box.insertBefore(im, next?.parentNode === box ? next : null); if (++n < 2) return im.src = dir[n] + m.f; im.onerror = null; im.dispatchEvent(new Event('lost')) }; im.src = dir[0] + m.f;
}
const pics = L => $$('img[data-k]').forEach(im => src(im, L[+im.dataset.k], im.hasAttribute('data-th')));
// Big lines that fill the width.
function fit(max) {
  const f = () => { if (!L0) return; for (const b of $$('.fit span')) { b.style.fontSize = '100px'; b.style.fontSize = Math.min(max, innerHeight * .2, 99 * b.parentNode.clientWidth / b.offsetWidth) + 'px' } };
  f(); document.fonts?.ready.then(f); sized && removeEventListener('resize', sized); addEventListener('resize', sized = f);
}
const poster = (m, lines, text, acts, name, small) => { const e = screen(`<div class="gi"><img data-k="0" alt=""><div class="in">${lines}<div class="tx">${text}</div><div class="bt">${acts}</div></div></div>`, name, 'pic'); m && pics([m]); fit(innerWidth >= 900 ? small || 200 : 190); return e };
function broken(h, t, game = true) {
  const m = byId().get('1559') || api.marks?.[0], e = poster(m, `<h1 class="fit"><span>${E(h)}</span></h1>`, `<p>${E(t)}</p>`, game ? `<button class="btn" data-a>Play today's five</button>` : `<button class="btn" data-a>Back to the map</button>`, h, 120); $('[data-a]', e).onclick = () => game ? play() : close();
}

/* ---------- daily game ---------- */
function play() {
  const n = today(), s = saved(), have = byId(), day = five(n), L = day.map((m, i) => s?.r[i] && have.get(s.r[i].m) || m), R = s ? s.r : [];
  if (R.length === 5) return result({ kind: 'day', n, L, R });
  const k = R.length, hero = five(n + 6)[0], sk = streak();
  const e = poster(hero, `<h1 class="fit"><span>Where in</span><span>Leonida?</span></h1>`, `${sk > 1 ? `<p class="chip2">${sk} days in a row</p>` : ''}${k ? `<p>You stopped at photo ${k + 1} of 5, with <b>${nf(sum(R))}</b> points so far.</p>` : `<p>Five photos from around the state. Tap the map where you think each one was taken. Same five for everyone today.</p>`}`,
    `<button class="btn" data-a>${k ? 'Carry on' : 'Start'}</button>`, 'Where in Leonida?');
  new Image().src = 'p/' + L[k].f; $('[data-a]', e).onclick = () => today() === n ? round({ kind: 'day', n, L, R }) : play(); start = n;
}
function round(G) {
  const k = G.R.length, m = G.L[k], one = G.L.length === 1; let g = null, seen = 0, side = 0, shown = 0, at = 0, rev = 1, exact = null;
  const e = screen(`<div class="photo"><img data-k="${k}" alt="Photo ${one ? '' : k + 1 + ' '}to find on the map" draggable="false"><p class="miss">This photo did not load.<button class="btn two" data-re>Try again</button></p><p class="wait" role="status"></p>${k ? '' : '<span class="ask">Where is this?</span>'}<div class="mini" aria-hidden="true"><span>Slide to look around</span><b><i></i></b></div><button class="sq exp" aria-label="Bigger photo" aria-expanded="false">${ic('big')}</button></div>
    <div class="hud">${one ? `<b class="vs">${G.vs.d >= 60 ? 'Beat ' + api.dist(G.vs.d) : 'One tap'}</b>` : `<div class="seg" role="img" aria-label="Photo ${k + 1} of 5">${G.L.map((_, i) => `<i class="${i < k ? 'done q' + SQ(G.R[i].p) : i === k ? 'now' : ''}"></i>`).join('')}</div><span class="sc num" aria-label="Points so far">${nf(sum(G.R))}</span>`}</div>
    <div class="gm"><canvas tabindex="0" role="application" aria-label="Map. Arrow keys move it, plus and minus zoom, Enter puts your pin in the middle."></canvas><i class="aim"></i><div class="zm"><button class="sq" data-z="1.8" aria-label="Zoom in">${ic('plus')}</button><button class="sq" data-z=".55" aria-label="Zoom out">${ic('minus')}</button></div><div class="bot"><div role="status" class="say"></div><button class="btn go" disabled>Tap the map</button></div></div>`, `Photo ${k + 1} of ${G.L.length}`, 'game');
  cur = G; pics(G.L); if (G.L[k + 1]) { const n = new Image(); n.src = 'p/' + G.L[k + 1].f; n.decode?.().catch(() => { }) }
  const b = $('.go', e), ph = $('.photo', e), img = $('img', ph), ex = $('.exp', e), mini = $('.mini', ph), th = new Image();
  // Nobody should lock in a guess before the photo was there. The small copy stands in until the big one has loaded.
  const say = () => { if (shown) return; b.disabled = !g || !seen; b.textContent = !g ? 'Tap the map' : seen ? 'Lock it in' : 'Loading the photo' }, ready = () => { seen = 1; $('.wait', e).textContent = ''; say() };
  ph.style.backgroundImage = `url("th/${m.f}")`; th.onload = () => { ready(); gm?.dirty() }; th.onerror = () => { th.onerror = null; th.src = 'p/' + m.f }; th.src = 'th/' + m.f;
  img.addEventListener('load', () => { ready(); look() }); img.addEventListener('lost', () => { ph.classList.add('gone'); ready() }); setTimeout(() => { if (!seen && e.isConnected) $('.wait', e).textContent = 'Loading the photo' }, 400);
  $('[data-re]', e).onclick = () => { ph.classList.remove('gone'); src(img, m) };
  // Bigger photo: as tall as the screen. When it is wider than the screen it slides, and a small copy of the whole photo shows which part is in view.
  let mid = .5; const frm = $('i', mini), wide = () => ph.scrollWidth - ph.clientWidth > 4, look = () => {
    const f = ph.classList.contains('full'), w = f && wide(); ph.classList.toggle('slide', w); if (!w) return; const l = mid * ph.scrollWidth - ph.clientWidth / 2; if (Math.abs(l - ph.scrollLeft) > 1) ph.scrollLeft = l;
    mini.style.aspectRatio = img.naturalWidth / img.naturalHeight || 16 / 9; mini.style.backgroundImage = `url("${img.src}")`; frm.style.width = ph.clientWidth / ph.scrollWidth * 100 + '%'; frm.style.left = ph.scrollLeft / ph.scrollWidth * 100 + '%';
  };
  ph.onscroll = () => { if (!ph.classList.contains('slide') || !wide()) return; const n = (ph.scrollLeft + ph.clientWidth / 2) / ph.scrollWidth; if (Math.abs(n - mid) > .02) mini.classList.add('used'); mid = n; frm.style.left = ph.scrollLeft / ph.scrollWidth * 100 + '%' };
  const slide = q => { if (q.type === 'pointerdown') mini.setPointerCapture(q.pointerId); else if (!mini.hasPointerCapture(q.pointerId)) return; const r = mini.getBoundingClientRect(); ph.scrollLeft = (q.clientX - r.left) / r.width * ph.scrollWidth - ph.clientWidth / 2 }; mini.onpointerdown = mini.onpointermove = slide;
  ex.onclick = () => { const f = ph.classList.toggle('full'); e.classList.toggle('wide', f); for (const o of $$('.x,.hud,.gm', e)) o.inert = f; mid = .5; if (!f) ph.scrollLeft = 0; look(); ex.innerHTML = ic(f ? 'small' : 'big'); ex.setAttribute('aria-label', f ? 'Smaller photo' : 'Bigger photo'); ex.setAttribute('aria-expanded', f) }; img.onclick = () => ex.click(); addEventListener('resize', sized = look);
  const drop = (x, y) => { if (shown) return; g = [x, y]; M.dirty(); say() };
  const M = gm = new GMap($('canvas', e), {
    onPut: drop, pin: () => shown ? null : g,
    over(c, M) {
      if (!g) return; const a = [M.X(g[0]), M.Y(g[1])]; if (!shown) return tag(c, a[0], a[1], 1);
      const q = [M.X(m.x), M.Y(m.y)]; line(c, a, [a[0] + (q[0] - a[0]) * rev, a[1] + (q[1] - a[1]) * rev]); if (rev > .98) side = frame(c, q[0], q[1], th, 84, 50, side, [a[0] - 16, a[1] - 38, a[0] + 16, a[1] + 2], M); tag(c, a[0], a[1], .8);
    }
  }); $$('[data-z]', e).forEach(z => z.onclick = () => M.fly(M.x, M.y, M.s * z.dataset.z, 240));
  M.pad = { t: 0, r: 0, l: 0, b: 84 }; M.home(0);
  function lock(quick) {
    if (!g || shown) return; shown = 1; at = performance.now(); const d = Math.round(Math.hypot(g[0] - m.x, g[1] - m.y)), p = points(d); G.R = [...G.R, { m: id(m), p, d, g: g.map(Math.round) }]; keep(G);
    const last = G.R.length === G.L.length; $('.say', e).innerHTML = `<div class="res"><b class="${m.n.length > 22 ? 'm' : ''}">${E(m.n)}</b><span>${quick ? 'You already placed this one. ' : ''}${d < 60 ? 'Spot on' : `You were ${api.dist(d)} away`}</span><div class="pt num"><span class="sr">${p} points</span><i aria-hidden="true" style="min-width:${String(p).length}ch">0</i><small aria-hidden="true">points</small></div></div>`;
    b.disabled = false; b.textContent = one ? 'See who won' : last ? 'See my score' : 'Next photo'; if (one && G.vs.d == null) b.textContent = 'See how you did'; if (ph.classList.contains('full')) ex.click(); e.classList.add('told');
    const n = $('.pt i', e), now = $$('.seg i', e)[k], sc = $('.sc', e), was = sum(G.R) - p; M.pad = { t: innerWidth >= 900 ? 90 : 62, l: 0, r: 0, b: $('.bot', e).offsetHeight + 8 }; M.fit([g, [m.x, m.y]], innerWidth < 380 ? 44 : 56, 750, .45);
    const end = () => { rev = 1; n.textContent = p; if (now) now.className = 'done q' + SQ(p); if (sc) sc.textContent = nf(was + p); M.dirty() };
    if (calm()) return end(); rev = 0; const t0 = at, ez = f => 1 - (1 - f) ** 3, st = t => { const l = Math.min(1, Math.max(0, (t - t0 - 350) / 700)), c = Math.min(1, Math.max(0, (t - t0 - 650) / 750)); rev = ez(l); n.textContent = Math.round(p * ez(c)); if (sc) sc.textContent = nf(was + p * ez(c)); M.dirty(); c < 1 ? raf = requestAnimationFrame(st) : end() }; raf = requestAnimationFrame(st);
  }
  // A short wait after locking, so a double tap does not skip the answer.
  b.onclick = () => { if (!shown) return lock(); if (performance.now() - at < 450) return; if (one) return versus(G); G.R.length < G.L.length ? round(G) : result(G, true) };
  // One go per photo: a place already guessed today in a dare counts here too.
  const old = G.kind === 'day' && dares()[id(m)]; if (old && old.t === G.n && okR(old)) { g = [...old.g]; b.disabled = false; lock(true) }
}
function keep(G) {
  const r = G.R[G.R.length - 1]; if (G.kind === 'dare') { const s = dares(), k = Object.keys(s); if (k.length > 80) delete s[k[0]]; s[r.m] = { ...r, t: today() }; return put('dares', s) }
  if (G.kind !== 'day') return; put('play', { d: G.n, r: G.R });
  if (G.R.length === 5) { const s = get('streak') || { n: 0, d: -9 }; if (s.d !== G.n) put('streak', { n: s.d === G.n - 1 ? s.n + 1 : 1, d: G.n }) }
}
const left = () => { const n = new Date(), m = Math.ceil((new Date(n.getFullYear(), n.getMonth(), n.getDate() + 1) - n) / 6e4), h = Math.floor(m / 60); return h ? `${h} h ${m % 60} min` : `${m} min` };
function result(G, fresh) {
  const { L, R } = G, t = sum(R), d = G.kind === 'day', sk = d ? streak() : 0, r = rank(t);
  const e = screen(`<div class="end"><div class="main"><p class="no">${d ? 'Photo set No. ' + G.n : 'Practice'}</p><h1 class="num"><span class="sr">${nf(t)} points</span><span aria-hidden="true" class="big">${nf(fresh && !calm() ? 0 : t)}</span></h1>
    <p class="of">out of 5,000. That makes you a <b>${r.toLowerCase()}</b>.</p>${sk > 1 ? `<p class="chip2">${sk} days in a row</p>` : ''}
    <div class="list">${L.map((m, i) => `<button class="row" data-m="${m.i}" aria-label="${E(m.n)}, ${away(R[i].d)}, ${R[i].p} points. Open this place"><span class="im"><img data-k="${i}" data-th alt=""></span><span><b${m.n.length > 18 ? ' class="m"' : ''}>${E(m.n)}</b><small>${sq(R[i].p)}${away(R[i].d)}</small></span><u class="num">${R[i].p}</u></button>`).join('')}</div>
    ${d ? `<button class="btn" data-s>${ic('share')}Share my score</button><div class="two"><button class="btn two" data-p>${ic('save')}Picture</button><button class="btn two" data-d>${ic('send')}Dare a friend</button></div><button class="btn two" data-r>Practise with five more</button>` : `<button class="btn" data-r>Five more</button><div class="two"><button class="btn two" data-t>Today's score</button><button class="btn two" data-d>${ic('send')}Dare a friend</button></div>`}
    <p class="next">${d ? '<span data-n></span> Sharing never names the places.' : 'Practice does not change your score for today.'}</p></div>
    <figure class="all"><canvas role="img" aria-label="Map with your five guesses and the right places"></canvas><figcaption><i class="pn me"></i>You<i class="pn"></i>The right place</figcaption></figure></div>`, 'Your score', 'pg');
  pics(L); $$('[data-m]', e).forEach(b => b.onclick = () => { const i = +b.dataset.m, a = api; close(); a.goto('mark', i) });
  const on = (s, f) => { const b = $(`[data-${s}]`, e); if (b) b.onclick = f }, best = R.reduce((b, x, i) => x.p > R[b].p ? i : b, 0);
  on('s', () => share(`Where in Leonida? No. ${G.n}\n${R.map(x => EMO[SQ(x.p)]).join('')} ${nf(t)} of 5,000\nRank: ${r}${sk > 1 ? `, ${sk} days in a row` : ''}\nGTA 6, unofficial fan map. Beat me: ${api.link('play')}`));
  on('p', () => api.open('gamecard', { pts: R.map(x => x.p), total: t, rank: r, day: G.n, streak: sk })); on('d', () => send(L.map((m, i) => ({ m, d: R[i].d })), best, G)); on('r', () => round({ kind: 'prac', n: G.n, L: practice(), R: [] })); on('t', play);
  if (d) { const n = $('[data-n]', e), f = () => { if (today() !== G.n) { n.innerHTML = '<button class="lk">Today\'s five are ready. Play</button>'; $('button', n).onclick = play; clearInterval(tick) } else n.textContent = `New photos in ${left()}.` }; f(); tick = setInterval(f, 15e3) }
  const M = gm = new GMap($('.all canvas', e), { still: 1, over(c, M) { L.forEach((m, i) => line(c, [M.X(R[i].g[0]), M.Y(R[i].g[1])], [M.X(m.x), M.Y(m.y)])); L.forEach((m, i) => { tag(c, M.X(R[i].g[0]), M.Y(R[i].g[1]), .5); box(c, M.X(m.x), M.Y(m.y)) }) } }); M.bounds = [...R.map(x => x.g), ...L.map(m => [m.x, m.y])]; M.size();
  if (fresh && !calm()) { const n = $('.big', e), t0 = performance.now(), st = q => { const f = Math.min(1, Math.max(0, (q - t0 - 150) / 900)); n.textContent = nf(t * (1 - (1 - f) ** 3)); if (f < 1) raf = requestAnimationFrame(st) }; raf = requestAnimationFrame(st) }
}

/* ---------- dare a friend ---------- */
// A link can say anything, so a name is cut to 14 letters and loses control and direction marks. It is escaped where it is shown.
const name14 = s => [...String(s).replace(/[\p{C}\p{Zl}\p{Zp}]/gu, '').replace(/\s+/g, ' ').trim()].slice(0, 14).join('').trim();
const code = (m, d, nm) => `${id(m)}.${d == null ? 'x' : d}${nm ? '.' + encodeURIComponent(nm).replace(/[!'()*.~_-]/g, c => '%' + c.charCodeAt(0).toString(16).toUpperCase()) : ''}`;
function read(a) {
  const q = /^([\w-]{1,24})\.(x|\d{1,5})(?:\.(.*))?$/s.exec(a), m = q && byId().get(q[1]); if (!m) return null;
  let n = q[3] || ''; try { n = decodeURIComponent(n) } catch { n = n.replace(/%[\da-f]{0,2}/gi, '') } return { m, d: q[2] === 'x' || +q[2] > 25e3 ? null : +q[2], nm: name14(n) };
}
function dared(a) {
  const v = read(a); if (!v) return broken('This dare is broken', 'The link may have been cut off on the way. Ask your friend to send it again, or play today\'s five photos.');
  const { m, d } = v, k = id(m), day = saved()?.r.find(r => r.m === k), old = day || dares()[k], G = { kind: 'dare', L: [m], R: [], vs: v }; if (okR(old)) return versus({ ...G, R: [old] }, true);
  const who = v.nm || 'A friend', e = poster(m, `<h1 class="fit"><span>${E(who)}</span><span>dares you</span></h1>`, `<p>${d == null ? 'Where was this photo taken?' : d < 60 ? `${E(who)} found the <b>exact spot</b>.` : `${E(who)} got within <b>${api.dist(d)}</b> of this place.`} You get one tap on the map.</p>`, `<button class="btn" data-a>Take the dare</button>`, who + ' dares you');
  $('[data-a]', e).onclick = () => round(G);
}
function versus(G, before) {
  const v = G.vs, m = G.L[0], r = G.R[0], who = v.nm || 'Your friend', same = v.d != null && away(v.d) === away(r.d), w = v.d == null ? (r.d < 1500 ? 1 : -1) : same ? 0 : Math.sign(v.d - r.d), h = v.d == null ? (r.d < 500 ? 'Found it' : r.d < 1500 ? 'So close' : 'Way off') : w > 0 ? 'You win' : w ? (r.d - v.d < 400 ? 'So close' : 'You lose') : 'A draw';
  const e = poster(m, `<h1 class="fit"><span>${h}</span></h1>`, `<p>${before ? 'You already guessed this one. ' : ''}It was <b>${E(m.n)}</b>.</p><div class="duel">${[['You', r.d, w >= 0], ...(v.d == null ? [] : [[who, v.d, w <= 0]])].map(q => `<div class="${q[2] ? 'won' : ''}"><small>${E(q[0])}</small><b class="num">${q[1] < 60 ? 'Spot on' : api.dist(q[1])}</b></div>`).join('')}</div>`,
    `<button class="btn" data-d>${ic('send')}Dare someone else</button><div class="two"><button class="btn two" data-b>${ic('share')}Send result</button><button class="btn two" data-a>Today's five</button></div>`, h, 220);
  $('[data-a]', e).onclick = play; $('[data-d]', e).onclick = () => send([{ m, d: r.d }], 0, G);
  $('[data-b]', e).onclick = () => share(`${v.d == null ? 'Dare taken.' : w > 0 ? 'Dare beaten!' : w ? 'You won this one.' : 'A draw!'} ${r.d < 60 ? 'I found the exact spot' : `I was ${api.dist(r.d)} away`}${v.d == null ? '' : v.d < 60 ? ', you were spot on' : `, you were ${api.dist(v.d)} away`}.\nYour turn: five new GTA 6 photos a day on this unofficial fan map: ${api.link('play')}`);
}
function send(P, k, G) {
  const e = screen(`<div class="send"><h1>Dare a friend</h1><div class="ph"><img data-k="${k}" alt="${E(P[k].m.n)}"></div>${P.length > 1 ? `<div class="th5" role="group" aria-label="Which photo?">${P.map((p, i) => `<button data-i="${i}" aria-pressed="${i === k}" aria-label="${E(p.m.n)}, ${away(p.d)}"><img data-k="${i}" data-th alt=""></button>`).join('')}</div>` : ''}
    <p class="lead" data-l></p><form><label for="play-nm">Your name</label><input id="play-nm" maxlength="14" autocomplete="nickname" enterkeyhint="send" placeholder="A friend"><button class="btn">${ic('send')}Send the dare</button></form><p class="next">The link carries only the photo, your distance and this name.</p>${G ? `<button class="btn two" data-b>Back</button>` : ''}</div>`, 'Dare a friend', 'pg');
  pics(P.map(p => p.m)); const i = $('input', e), old = get('name'); if (typeof old === 'string') i.value = name14(old);
  const say = () => { const d = P[k].d; $('[data-l]', e).innerHTML = `They see this photo and get one tap on the map. ${d == null ? 'They do not see what the place is called.' : d < 60 ? 'You were <b>spot on</b>, so a draw is the best they can do.' : `They have to beat your <b>${api.dist(d)}</b>.`}` }; say();
  $$('[data-i]', e).forEach(b => b.onclick = () => { k = +b.dataset.i; $$('[data-i]', e).forEach(q => q.setAttribute('aria-pressed', q === b)); const im = $('.ph img', e); im.alt = P[k].m.n; src(im, P[k].m); say() });
  const bk = $('[data-b]', e); if (bk) bk.onclick = () => G.kind === 'dare' ? versus(G, true) : result(G);
  $('form', e).onsubmit = ev => { ev.preventDefault(); const nm = name14(i.value), { m, d } = P[k]; put('name', nm); i.blur(); share(`${d == null ? 'Where in GTA 6 is this?' : d < 60 ? 'I found the exact spot of this GTA 6 photo.' : `I got within ${api.dist(d)} of this place in GTA 6.`} You get one tap on the map. Can you ${d == null ? 'find it' : d < 60 ? 'match that' : 'beat me'}?${nm ? ' ' + nm : ''}\nUnofficial fan map: ${api.link('dare/' + code(m, d, nm))}`) };
}

/* ---------- sending text ---------- */
async function share(text) {
  if (busy) return; if (navigator.share && matchMedia('(pointer:coarse)').matches) try { busy = true; return await navigator.share({ text }) } catch (x) { if (/^(Abort|InvalidState)Error$/.test(x?.name)) return } finally { busy = false }
  try { await navigator.clipboard.writeText(text); return api.toast('Copied. Paste it into any chat.') } catch { }
  if (!L0) return; $('.copy')?.remove(); const w = document.createElement('div'); w.className = 'copy'; w.innerHTML = `<div role="group" aria-label="Copy this text"><h2>Copy this text</h2><textarea readonly rows="6" aria-label="Text to send"></textarea><button class="btn">Done</button></div>`; $('.scr').append(w); const t = $('textarea', w); t.value = text; $('button', w).onclick = () => w.remove(); t.focus(); t.select();
}

/* ---------- map: pan, pinch, wheel, keys. World units are the game's metres, x east, y north; s is css pixels per metre ---------- */
const WX = -12288, WY = 12288, WW = 16384, WH = 21504, SEA = { n: '#081024', g: '#2f91b1' }, WHOLE = [[-8000, -7900], [2500, 9200]];
const TS = new Set(('1_0_0 2_0_0 2_0_1 2_0_2 2_1_0 2_1_1 2_1_2 3_0_1 3_0_2 3_0_3 3_0_4 3_1_0 3_1_1 3_1_2 3_1_3 3_1_4 3_2_0 3_2_1 3_2_2 3_2_3 3_2_4 3_3_1 3_3_2 3_3_3 ' +
  '4_1_3 4_1_4 4_1_5 4_1_6 4_1_8 4_1_9 4_2_2 4_2_3 4_2_4 4_2_5 4_2_6 4_2_7 4_2_8 4_2_9 4_3_1 4_3_2 4_3_3 4_3_4 4_3_5 4_3_6 4_3_7 4_3_8 4_3_9 4_4_1 4_4_2 4_4_3 4_4_4 4_4_5 4_4_6 4_4_7 4_4_8 4_4_9 4_5_1 4_5_2 4_5_3 4_5_4 4_5_5 4_5_6 4_5_7 4_5_8 4_6_2 4_6_3 4_6_4 4_6_5 4_6_6 4_6_7 4_7_4 4_7_5 4_7_6').split(' '));
const tiles = new Map(); // big pictures, so only a few are kept
function tile(u, ask) {
  let i = tiles.get(u); if (i) { tiles.delete(u); tiles.set(u, i); return i.ok ? i : null } if (!ask) return null;
  i = new Image(); i.decoding = 'async'; i.onload = () => { i.ok = 1; gm?.dirty() }; i.onerror = () => setTimeout(() => tiles.delete(u), 3e3); i.src = u; tiles.set(u, i);
  if (tiles.size > 14) for (const k of tiles.keys()) { if (tiles.size <= 12) break; if (!/1_0_0/.test(k) && k !== u) tiles.delete(k) } return null;
}
class GMap {
  constructor(cv, o) { Object.assign(this, { cv, cx: cv.getContext('2d'), x: -2700, y: 650, s: .03, min: .011, max: 1.4, pad: { t: 0, b: 0, l: 0, r: 0 } }, o); this.auto = 1; this.ro = new ResizeObserver(() => this.size()); this.ro.observe(cv); this.size(); if (!o.still) this.bind(); document.fonts?.ready.then(() => this.dirty()) }
  off() { this.ro.disconnect(); cancelAnimationFrame(this.a); cancelAnimationFrame(this.q); this.dead = 1 }
  size() { const r = this.cv.getBoundingClientRect(); if (!r.width) return; this.w = this.cv.clientWidth; this.h = this.cv.clientHeight; this.D = Math.min(2, devicePixelRatio || 1); this.cv.width = Math.round(this.w * this.D); this.cv.height = Math.round(this.h * this.D); if (this.bounds) this.fit(this.bounds, 44, 0, .2); else if (this.auto) this.home(0); this.draw() }
  dirty() { if (!this.q && !this.dead) this.q = requestAnimationFrame(() => { this.q = 0; this.draw() }) }
  home(ms) { if (this.w) this.fit(WHOLE, 4, ms, .09); this.auto = 1 }
  get mx() { return (this.w + this.pad.l - this.pad.r) / 2 } get my() { return (this.h + this.pad.t - this.pad.b) / 2 }
  X(x) { return (x - this.x) * this.s + this.mx } Y(y) { return (this.y - y) * this.s + this.my }
  U(px) { return (px - this.mx) / this.s + this.x } V(py) { return this.y - (py - this.my) / this.s }
  draw() {
    const { cx, w, h, D, s } = this; if (!w || this.dead) return; const l = api.dark() ? 'n' : 'g'; cx.setTransform(D, 0, 0, D, 0, 0); cx.fillStyle = SEA[l]; cx.fillRect(0, 0, w, h); cx.imageSmoothingQuality = 'high';
    const b = tile(l + '/1_0_0.webp', 1); if (b) cx.drawImage(b, this.X(WX), this.Y(WY), WW * s, WH * s);
    const z = Math.min(4, Math.max(1, Math.round(Math.log2(s * D) + 4.35)));
    for (let k = Math.max(2, z - 1); k <= z; k++) {
      const m = 2048 * 2 ** (4 - k), x0 = Math.floor((this.U(0) - WX) / m), x1 = Math.floor((this.U(w) - WX) / m), y0 = Math.floor((WY - this.V(0)) / m), y1 = Math.floor((WY - this.V(h)) / m);
      for (let x = x0; x <= x1; x++)for (let y = y0; y <= y1; y++) { if (!TS.has(k + '_' + x + '_' + y)) continue; const im = tile(`${l}/${k}_${x}_${y}.webp`, k === z); if (im) cx.drawImage(im, this.X(WX + x * m), this.Y(WY - y * m), m * s + .6, m * s + .6) }
    }
    this.names(); this.over?.(cx, this);
  }
  names() { // the biggest towns first, never on top of each other
    const c = this.cx, B = []; c.save(); c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'miter'; c.miterLimit = 2; c.lineWidth = 4; c.strokeStyle = '#080b18cc'; c.fillStyle = '#fff'; try { c.letterSpacing = '.4px' } catch { }
    for (const [n, x, y, z] of this.T ||= [...api.towns].sort((a, b) => b[3] - a[3])) {
      if (z * this.s < 3.1) continue; const X = this.X(x), Y = this.Y(y), f = z * this.s > 40 || z > 700 ? 20 : z > 170 ? 17 : 15; c.font = `800 ${f}px "Big Shoulders",sans-serif`; const t = n.toUpperCase(), w = c.measureText(t).width / 2 + 7, q = [X - w, Y - f * .7, X + w, Y + f * .7]; if (q[0] < 0 || q[1] < 0 || q[2] > this.w || q[3] > this.h - this.pad.b) continue;
      if (B.some(b => q[0] < b[2] && q[2] > b[0] && q[1] < b[3] && q[3] > b[1])) continue; B.push(q); c.strokeText(t, X, Y); c.fillText(t, X, Y);
    } c.restore();
  }
  clamp() { this.s = Math.min(this.max, Math.max(this.min, this.s)); this.x = Math.min(3600, Math.max(-9600, this.x)); this.y = Math.min(9800, Math.max(-9000, this.y)) }
  zoomAt(px, py, f) { const u = this.U(px), v = this.V(py); this.auto = 0; this.s = Math.min(this.max, Math.max(this.min, this.s * f)); this.x = u - (px - this.mx) / this.s; this.y = v + (py - this.my) / this.s; this.clamp(); this.dirty() }
  fly(x, y, s = this.s, ms = 700) {
    cancelAnimationFrame(this.a); this.auto = 0; s = Math.min(this.max, Math.max(this.min, s)); if (!ms || calm()) { Object.assign(this, { x, y, s }); this.clamp(); return this.dirty() }
    const a = { x: this.x, y: this.y, s: this.s }, t0 = performance.now(), st = t => { let k = Math.min(1, (t - t0) / ms); k = k < .5 ? 4 * k ** 3 : 1 - (2 - 2 * k) ** 3 / 2; this.s = Math.exp(Math.log(a.s) * (1 - k) + Math.log(s) * k); const p = k === 1 ? 1 : Math.abs(s / a.s - 1) > .05 ? (1 / this.s - 1 / a.s) / (1 / s - 1 / a.s) : k; this.x = a.x + (x - a.x) * p; this.y = a.y + (y - a.y) * p; this.dirty(); if (k < 1) this.a = requestAnimationFrame(st) }; this.a = requestAnimationFrame(st);
  }
  fit(P, m, ms, cap) { const xs = P.map(p => p[0]), ys = P.map(p => p[1]), a = Math.min(...xs), b = Math.max(...xs), c = Math.min(...ys), d = Math.max(...ys), W = Math.max(40, this.w - this.pad.l - this.pad.r - 2 * m), H = Math.max(40, this.h - this.pad.t - this.pad.b - 2 * m); this.fly((a + b) / 2, (c + d) / 2, Math.min(cap, W / Math.max(1, b - a), H / Math.max(1, d - c)), ms) }
  bind() {
    const c = this.cv, P = new Map(); let mv = 0, last = 0, vx = 0, vy = 0, hold = null; const at = e => { const r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] };
    c.addEventListener('pointerdown', e => { if (e.button) return; cancelAnimationFrame(this.a); c.setPointerCapture(e.pointerId); const n = at(e); P.set(e.pointerId, n); hold = null; if (P.size === 1) { mv = 0; vx = vy = 0; const g = this.pin(); if (g) { const X = this.X(g[0]), Y = this.Y(g[1]); if (Math.abs(n[0] - X) < 26 && n[1] > Y - 54 && n[1] < Y + 12) hold = [X - n[0], Y - n[1]] } } });
    c.addEventListener('pointermove', e => {
      const o = P.get(e.pointerId); if (!o) return; const n = at(e);
      if (P.size === 1) { const dx = n[0] - o[0], dy = n[1] - o[1]; if (!mv && Math.hypot(dx, dy) < 7) return; mv ||= 1; this.auto = 0; if (hold) this.onPut(this.U(n[0] + hold[0]), this.V(n[1] + hold[1])); else if (mv === 1) { this.x -= dx / this.s; this.y += dy / this.s; vx = vx * .5 + dx * .5; vy = vy * .5 + dy * .5; last = e.timeStamp; this.clamp(); this.dirty() } }
      else if (P.size === 2) { const q = [...P].find(([k]) => k !== e.pointerId)[1], d0 = Math.hypot(o[0] - q[0], o[1] - q[1]), d1 = Math.hypot(n[0] - q[0], n[1] - q[1]); mv = 2; this.x -= (n[0] - o[0]) / 2 / this.s; this.y += (n[1] - o[1]) / 2 / this.s; this.zoomAt((n[0] + q[0]) / 2, (n[1] + q[1]) / 2, d1 / Math.max(8, d0)) }
      P.set(e.pointerId, n);
    });
    const up = e => {
      if (!P.delete(e.pointerId)) return; if (P.size) { mv = 1; vx = vy = 0; return } const n = at(e); if (!mv && e.type === 'pointerup') this.onPut(this.U(n[0]), this.V(n[1]));
      else if (mv === 1 && !hold && !calm() && e.timeStamp - last < 60 && Math.hypot(vx, vy) > 3) { const g = () => { vx *= .93; vy *= .93; this.x -= vx / this.s; this.y += vy / this.s; this.clamp(); this.dirty(); if (Math.hypot(vx, vy) > .4) this.a = requestAnimationFrame(g) }; this.a = requestAnimationFrame(g) }
    };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up); c.addEventListener('wheel', e => { e.preventDefault(); cancelAnimationFrame(this.a); const n = at(e); this.zoomAt(n[0], n[1], Math.exp(-e.deltaY * (e.deltaMode ? .05 : .0016))) }, { passive: false });
    c.addEventListener('keydown', e => { const k = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key], v = (e.shiftKey ? 10 : 50) / this.s; if (k) { this.auto = 0; this.x += k[0] * v; this.y += k[1] * v; this.clamp(); this.dirty() } else if (e.key === '+' || e.key === '=') this.zoomAt(this.mx, this.my, 1.35); else if (e.key === '-') this.zoomAt(this.mx, this.my, .74); else if (e.key === 'Enter' || e.key === ' ') this.onPut(this.x, this.y); else return; e.preventDefault() });
  }
}
// Square-cut pin, its tip on the exact spot.
function tag(g, x, y, k) { g.save(); g.translate(x, y); g.scale(k, k); const p = new Path2D('M-17-44H9L17-36V-12L0 0L-17-12Z'); g.shadowColor = '#0009'; g.shadowBlur = 10; g.shadowOffsetY = 3; g.fillStyle = '#d4124f'; g.fill(p); g.shadowColor = 'transparent'; g.lineWidth = 2.4; g.lineJoin = 'miter'; g.strokeStyle = '#fff'; g.stroke(p); g.fillStyle = '#fff'; g.fillRect(-6, -31, 12, 12); g.restore() }
function line(g, a, b) { g.save(); g.setLineDash([10, 7]); for (const [w, c] of [[5, '#080b18'], [3, '#ffd23f']]) { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke() } g.restore() }
function box(g, x, y) { g.fillStyle = '#080b18'; g.fillRect(x - 7, y - 7, 14, 14); g.fillStyle = '#ffd23f'; g.fillRect(x - 5, y - 5, 10, 10) }
// The photo stands above the right place. When the guess, the panel or the edge is in the way it goes below, right or left. Returns the side it took.
function frame(g, x, y, im, w, h, was, no, M) {
  const Z = Math.max(y - h + 10, Math.min(y - h / 2, M.h - M.pad.b - h)), at = k => [[x - w / 2, y - h - 13], [x - w / 2, y + 13], [x + 23, Z], [x - w - 23, Z]][k].map(Math.round), ok = k => { const [l, t] = at(k); return l > 6 && t > 6 && l + w < M.w - 6 && t + h + 3 < M.h - M.pad.b + 4 && !(l - 3 < no[2] && l + w + 3 > no[0] && t - 3 < no[3] && t + h + 3 > no[1]) };
  const k = ok(was) ? was : [0, 1, 2, 3].find(ok) ?? was, [l, t] = at(k), b = 3, X = Math.round(x), Y = Math.round(y), tip = [[[-8, -10], [8, -10]], [[-8, 10], [8, 10]], [[20, -8], [20, 8]], [[-20, -8], [-20, 8]]][k];
  g.save(); g.shadowColor = '#000a'; g.shadowBlur = 8; g.shadowOffsetY = 2; g.fillStyle = '#ffd23f'; g.beginPath(); g.rect(l - b, t - b, w + 2 * b, h + 2 * b); g.moveTo(X, Y); for (const q of tip) g.lineTo(X + q[0], Y + q[1]); g.closePath(); g.fill(); g.restore();
  if (im.complete && im.naturalWidth) { const r = Math.max(w / im.naturalWidth, h / im.naturalHeight), sw = w / r, sh = h / r; g.drawImage(im, (im.naturalWidth - sw) / 2, (im.naturalHeight - sh) / 2, sw, sh, l, t, w, h) } return k;
}
matchMedia('(prefers-color-scheme:dark)').addEventListener('change', () => gm?.dirty());
