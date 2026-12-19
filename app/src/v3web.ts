// The money web: a few funders in the middle, the members they gave to on either side (Democrats left,
// Republicans right), one line per pair, thicker for more money. A match of money and seats, never a cause.
import { h, s, flat, db, get, usd, usdK, pct, plural, cap, num, share, shares, face, mark, partyBar, partyChip, bar, track, fold, link, memberHref, funderHref,
  title, sourceMoney, sourceVotes, kindsBar, ROLE, type Kid, type Member, type Body, type FunderPage, type View, type Dir } from './v3lib.js';

interface Gift { m: Member; total: number; gifts: number; first: string; last: string }
interface FNode { id: string; name: string; kind: string; spellings: number; total: number; toD: number; to: Gift[] }
interface Edge { f: FNode; m: Member; amt: number }
const STEPS = [0, 1000, 5000, 10000, 25000, 50000, 100000, 250000];
const MOST = 10; // funders drawn at once; more than this and the lines stop being readable
const fresh = () => ({ shown: [] as string[], focus: '', picked: '', parties: new Set(['D', 'R']), bodies: new Set<Body>(['House', 'Senate']), min: 0 });
let state = fresh();

async function node(id: string): Promise<FNode> {
  const f = await get<FunderPage>('funder/' + id);
  const to = f.gave_to.map(g => ({ m: db.member.get(g.member_id), total: g.total, gifts: g.gifts, first: g.first_date, last: g.last_date }))
    .filter((g): g is Gift => !!g.m).sort((a, b) => b.total - a.total);
  return { id: f.id, name: f.name, kind: f.kind, spellings: f.spellings.length, to, total: to.reduce((a, g) => a + g.total, 0), toD: to.filter(g => g.m.party === 'D').reduce((a, g) => a + g.total, 0) };
}
/** A point on the curve from a funder to a member: leaves and arrives level, so lines fan out without crossing the faces. */
function curve(x1: number, y1: number, x2: number, y2: number): { d: string; at: (t: number) => [number, number] } {
  const c = (x1 + x2) / 2, b = (t: number, p0: number, p1: number, p2: number, p3: number): number => (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3;
  return { d: `M${x1} ${y1}C${c} ${y1} ${c} ${y2} ${x2} ${y2}`, at: t => [b(t, x1, c, c, x2), b(t, y1, y1, y2, y2)] };
}
{ const [x, y] = curve(50, 20, 20, 80).at(0.5); console.assert(Math.abs(x - 35) < 1e-9 && Math.abs(y - 50) < 1e-9, 'curve midpoint'); }

export async function web(focusId: string): Promise<View> {
  if (!state.shown.length) state.shown = db.site.funders.slice(0, 7).map(f => f[0]);
  if (focusId) {
    if (!state.shown.includes(focusId)) state.shown = [focusId, ...state.shown].slice(0, MOST);
    state.focus = focusId; state.picked = '';
  }
  const nodes = new Map<string, FNode>();
  const fetchAll = async (): Promise<void> => { for (const n of await Promise.all(state.shown.filter(id => !nodes.has(id)).map(node))) nodes.set(n.id, n); };
  await fetchAll();
  if (!nodes.has(state.focus)) state.focus = state.shown[0];

  const edgesEl = s('svg', { class: 'edges', viewBox: '0 0 100 100', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
  const pills = h('div', { class: 'pills', 'aria-hidden': 'true' }), empty = h('p', { class: 'empty', hidden: true }, 'No gift from these donors passes the filters. Lower the minimum or add a donor.');
  const canvas = h('div', { class: 'canvas' }, edgesEl, pills, empty), caption = h('p', { class: 'caption' }), panel = h('aside', { class: 'panel', 'aria-live': 'polite' }), donorList = h('ul', { class: 'donors' });
  const made = new Map<string, HTMLElement>();
  let lines = new Map<string, SVGElement[]>();
  const hot = (key: string, on: boolean): void => { canvas.classList.toggle('hovering', on); for (const l of lines.get(key) || []) l.classList.toggle('hot', on); };
  const place = (key: string, build: () => HTMLElement, x: number, y: number, cls: string): HTMLElement => {
    let el = made.get(key);
    if (!el) { el = build(); el.addEventListener('mouseenter', () => hot(key, true)); el.addEventListener('mouseleave', () => hot(key, false)); made.set(key, el); canvas.append(el); }
    el.className = cls; el.style.cssText = `left:${x.toFixed(2)}%;top:${y.toFixed(2)}%`; el.dataset.live = '1';
    return el;
  };
  const focusOn = (id: string): void => { state.focus = id; state.picked = ''; history.replaceState(null, '', funderHref(id)); draw(); };

  function draw(): void {
    const fs = state.shown.map(id => nodes.get(id)).filter((f): f is FNode => !!f), focus = nodes.get(state.focus) || fs[0], min = STEPS[state.min];
    const all: Edge[] = fs.flatMap(f => f.to.filter(g => state.parties.has(g.m.party) && state.bodies.has(g.m.body) && g.total >= min).map(g => ({ f, m: g.m, amt: g.total })));
    const sum = new Map<Member, number>(), lead = new Map<Member, number>();
    for (const e of all) { sum.set(e.m, (sum.get(e.m) || 0) + e.amt); if (e.f === focus) lead.set(e.m, e.amt); }
    // The focused funder's largest recipients first, then whoever got the most from the rest.
    const ranked = [...sum.keys()].sort((a, b) => (lead.get(b) || 0) - (lead.get(a) || 0) || sum.get(b)! - sum.get(a)!);
    const narrow = matchMedia('(max-width: 760px)').matches, per = narrow ? 6 : 9, sides = [ranked.filter(m => m.party === 'D'), ranked.filter(m => m.party !== 'D')];
    const W = canvas.clientWidth || 820, H = canvas.clientHeight || 700, chip = narrow ? 30 : 100; // chip: half the width of a donor in the middle
    const at = new Map<Member | FNode, [number, number]>(), size = new Map<Member, number>();
    for (const el of made.values()) delete el.dataset.live;
    // Every member the focused donor gave to is drawn. A few get an arc with full labels; more get one labelled
    // column; more than fit that get packed columns of small faces, largest gifts nearest the donors.
    const shownOn = sides.map(list => list.slice(0, Math.max(per, list.filter(m => lead.has(m)).length)));
    shownOn.forEach((top, side) => {
      const n = top.length, sign = side ? 1 : -1;
      let spot: (i: number) => [number, number], cls = '', d = 44;
      if (n <= per) spot = i => { const t = n > 1 ? 2 * i / (n - 1) - 1 : 0, x = narrow ? 12 : 29 - 4 * (1 - t * t); return [side ? 100 - x : x, 50 + 41 * t]; };
      else if (!narrow && n <= Math.floor(H * 0.9 / 38)) { cls = ' md'; d = 34; spot = i => [side ? 73 : 27, 50 + (i - (n - 1) / 2) * 90 / n]; }
      else {
        let p = 32, rows = 1, cols = 1;
        for (p of [32, 26, 22]) { rows = Math.max(1, Math.floor(H * 0.92 / p)); cols = Math.ceil(n / rows); if (W / 2 - (chip + 40 + (cols - 1) * p) >= p / 2 + 4) break; }
        rows = Math.ceil(n / cols); cls = ' sm'; d = p - 8;
        spot = i => [50 + sign * (chip + 40 + Math.floor(i / rows) * p) / W * 100, 50 + (i % rows - (rows - 1) / 2) * p / H * 100];
      }
      top.forEach((m, i) => {
        const xy = spot(i), sub = m.party + ' · ' + (m.body === 'House' ? 'HD ' : 'SD ') + m.district + ' · ' + usdK(sum.get(m)!);
        at.set(m, xy); size.set(m, cls === ' sm' ? 0 : d);
        const el = place('m:' + m.id, () => h('button', { type: 'button', onclick: () => { state.picked = state.picked === m.id ? '' : m.id; draw(); } },
          face(m, { link: false }), h('span', { class: 'nl' }, h('b', null, m.name), h('small', null))), xy[0], xy[1], 'node m s' + side + cls + (state.picked === m.id ? ' on' : ''));
        el.style.setProperty('--d', d + 'px');
        el.querySelector('small')!.textContent = sub; el.title = cls === ' sm' ? m.name + ' (' + sub + ')' : '';
        el.setAttribute('aria-pressed', String(state.picked === m.id));
      });
    });
    fs.forEach((f, j) => {
      const step = Math.min(13, 74 / Math.max(1, fs.length - 1)), xy: [number, number] = [50, 50 + (j - (fs.length - 1) / 2) * step];
      at.set(f, xy);
      place('f:' + f.id, () => h('button', { type: 'button', onclick: () => focusOn(f.id) }, mark(f.name), h('span', { class: 'nl' }, h('b', null, f.name), h('small', null, usdK(f.total)))),
        xy[0], xy[1], 'node f' + (f === focus && !state.picked ? ' on' : '')).setAttribute('aria-pressed', String(f === focus));
    });
    for (const [key, el] of made) if (!el.dataset.live) { el.remove(); made.delete(key); }

    const drawn = all.filter(e => at.has(e.m)), max = Math.max(1, ...drawn.map(e => e.amt)), picked = db.member.get(state.picked);
    const lit = (e: Edge): boolean => picked && at.has(picked) ? e.m === picked : e.f === focus;
    lines = new Map();
    const paths: SVGElement[] = [], tags: HTMLElement[] = [];
    for (const e of [...drawn].sort((a, b) => Number(lit(a)) - Number(lit(b)))) { // lit lines last, so they sit on top
      const [x1, y1] = at.get(e.f)!, [x2, y2] = at.get(e.m)!, c = curve(x1, y1, x2, y2);
      const p = s('path', { d: c.d, class: 'edge' + (lit(e) ? ' on p' + e.m.party : ''), 'vector-effect': 'non-scaling-stroke', style: 'stroke-width:' + (1 + 6 * Math.sqrt(e.amt / max)).toFixed(1) + 'px' });
      paths.push(p);
      for (const key of ['m:' + e.m.id, 'f:' + e.f.id]) lines.set(key, [...(lines.get(key) || []), p]);
      if (lit(e) && (picked || size.get(e.m))) { const inward = x2 < 50 ? 1 : -1; tags.push(h('span', { class: 'pill p' + e.m.party, style: picked ? `left:calc(50% - ${inward * (narrow ? 52 : 122)}px);top:${y1.toFixed(2)}%` : `left:calc(${x2.toFixed(2)}% + ${inward * (size.get(e.m)! / 2 + 30)}px);top:${y2.toFixed(2)}%` }, usdK(e.amt))); }
    }
    edgesEl.replaceChildren(...paths); pills.replaceChildren(...tags);
    empty.hidden = drawn.length > 0;
    const got = shownOn.map(top => top.filter(m => lead.has(m)).length), extra = shownOn[0].length + shownOn[1].length - got[0] - got[1];
    canvas.classList.toggle('many', got[0] + got[1] > 40);
    caption.textContent = drawn.length ? `Every member ${focus.name} gave to is shown: ${plural(got[0], 'Democrat')} and ${plural(got[1], 'Republican')}`
      + (state.min || state.parties.size < 2 || state.bodies.size < 2 ? ', within the filters' : '') + (extra ? `. The other ${extra} received the most from the other donors shown.` : '.') : '';
    donorList.replaceChildren(...fs.map(f => h('li', { class: f === focus ? 'on' : null },
      h('button', { type: 'button', class: 'pick', onclick: () => focusOn(f.id) }, mark(f.name), h('span', null, f.name), h('span', { class: 'mono' }, usdK(f.total))),
      fs.length > 1 ? h('button', { type: 'button', class: 'x', 'aria-label': 'Remove ' + f.name, onclick: () => { state.shown = state.shown.filter(id => id !== f.id); if (state.focus === f.id) state.focus = state.shown[0]; draw(); } }, '×') : null)));
    panel.replaceChildren(...flat(picked && at.has(picked) ? memberPanel(picked, drawn.filter(e => e.m === picked), focusOn, () => { state.picked = ''; draw(); }) : funderPanel(focus)));
  }

  const toggle = <T extends string>(set: Set<T>, v: T, text: string, cls = ''): HTMLElement => h('button', { type: 'button', class: 'tog', 'aria-pressed': String(set.has(v)), onclick: (e: Event) => {
    if (set.has(v) && set.size > 1) set.delete(v); else set.add(v); // never empty: the last one stays on
    (e.currentTarget as HTMLElement).setAttribute('aria-pressed', String(set.has(v)));
    draw();
  } }, cls ? h('i', { class: 'key ' + cls }) : null, text);
  const minOut = h('output', null, 'any amount');
  const add = h('input', { type: 'search', list: 'all-funders', placeholder: 'Add a donor by name', 'aria-label': 'Add a donor by name', onchange: async (e: Event) => {
    const input = e.target as HTMLInputElement, row = db.site.funders.find(f => f[1].toLowerCase() === input.value.trim().toLowerCase());
    if (!row) return;
    input.value = '';
    state.shown = [row[0], ...state.shown.filter(id => id !== row[0])].slice(0, MOST);
    await fetchAll(); focusOn(row[0]);
  } });
  const rail = h('aside', { class: 'rail' },
    h('h1', { tabindex: -1 }, 'Money web'),
    h('p', { class: 'lede' }, 'Each line is money a donor gave a member since ' + db.site.period.from.slice(0, 4) + '. Thicker means more.'),
    h('h2', null, 'Party'), h('div', { class: 'togs' }, toggle(state.parties, 'D', 'Democrats', 'pD'), toggle(state.parties, 'R', 'Republicans', 'pR')),
    h('h2', null, 'Chamber'), h('div', { class: 'togs' }, toggle<Body>(state.bodies, 'House', 'House'), toggle<Body>(state.bodies, 'Senate', 'Senate')),
    h('h2', null, 'Smallest gift shown'), h('label', { class: 'range' }, h('span', { class: 'hide' }, 'Smallest gift shown'),
      h('input', { type: 'range', min: 0, max: STEPS.length - 1, step: 1, value: state.min, oninput: (e: Event) => { state.min = Number((e.target as HTMLInputElement).value); minOut.textContent = state.min ? usdK(STEPS[state.min]) + ' or more' : 'any amount'; draw(); } }), minOut),
    h('h2', null, 'Donors shown'), donorList, add, h('datalist', { id: 'all-funders' }, db.site.funders.map(f => h('option', { value: f[1] }))),
    h('p', { class: 'acts' }, h('button', { type: 'button', class: 'btn', onclick: () => { state = fresh(); history.replaceState(null, '', '#/'); dispatchEvent(new HashChangeEvent('hashchange')); } }, 'Reset'),
      link('#/funders', 'All ' + num(db.site.funders.length) + ' funders')));
  minOut.textContent = state.min ? usdK(STEPS[state.min]) + ' or more' : 'any amount';
  draw();
  let seen = '';
  new ResizeObserver(() => { const now = canvas.clientWidth + 'x' + canvas.clientHeight; if (now !== seen && canvas.clientWidth) { seen = now; draw(); } }).observe(canvas); // the packed columns are laid out in pixels
  return { title: 'Money web', wide: true, body: h('div', { class: 'web' }, rail,
    h('section', { class: 'stage', 'aria-label': 'The web of donors and members' }, h('div', { class: 'sides' }, h('span', { class: 'pD' }, 'Democrats'), h('span', null, 'Donors'), h('span', { class: 'pR' }, 'Republicans')), canvas, caption), panel) };
}

function funderPanel(f: FNode): Kid {
  const max = f.to[0]?.total || 1, d = f.total ? f.toD / f.total : 0;
  const rows = f.to.map(g => h('li', null, face(g.m), h('span', { class: 'grow' }, h('span', { class: 'line' }, link(memberHref(g.m), title(g.m)), h('span', { class: 'mono' }, usd(g.total))),
    bar(g.total, max, 'p' + g.m.party), h('small', null, plural(g.gifts, 'gift') + ' · ' + (g.first === g.last ? g.first : g.first + ' to ' + g.last)))));
  // How the members it gave to voted, each counted in proportion to the money; shown only with three or more of them.
  const gaps = f.to.length < 3 ? [] : db.site.directions.map((x, i) => {
    const got = f.to.map(g => [share(g.m, i), g.total]).filter((e): e is [number, number] => e[0] != null), all = shares(i, () => true);
    return { x, base: all.reduce((a, b) => a + b, 0) / (all.length || 1), v: got.length < 3 || !db.usable[i] ? null : got.reduce((a, [sh, v]) => a + sh * v, 0) / got.reduce((a, e) => a + e[1], 0) };
  }).filter((o): o is { x: Dir; base: number; v: number } => o.v != null).sort((a, b) => Math.abs(b.v - b.base) - Math.abs(a.v - a.base)).slice(0, 4);
  return [
    h('header', { class: 'phead' }, mark(f.name), h('div', null, h('h2', null, f.name), h('p', null, cap(f.kind) + (f.spellings > 1 ? ' · filed under ' + f.spellings + ' spellings' : '')))),
    h('p', { class: 'big mono' }, usd(f.total)),
    h('p', { class: 'sub' }, 'given to ' + plural(f.to.length, 'member') + ' of the ' + db.meta.session + ', since ' + db.site.period.from.slice(0, 4)),
    f.total ? [partyBar(f.toD, f.total), h('p', { class: 'split' }, h('span', null, pct(d) + ' to Democrats'), h('span', null, pct(1 - d) + ' to Republicans'))] : null,
    f.to.length ? [h('h3', null, 'Recipients ', h('span', { class: 'count' }, f.to.length)), h('ol', { class: 'recips' }, fold(rows, 8, 'recipients'))] : h('p', { class: 'sub' }, 'No gifts to members of this session.'),
    gaps.length ? [h('h3', null, 'How the members it funded voted'),
      h('p', { class: 'sub' }, 'The dot is the members it funded, counted by dollar. The ring is all ' + db.site.members.length + ' members. A gap is a match, not a cause: most of it follows from which party the money went to.'),
      h('ul', { class: 'leanings' }, gaps.map(o => h('li', null,
        h('span', { class: 'line' }, h('b', null, cap(o.v >= 0.5 ? o.x.side_1 : o.x.side_2)), h('span', { class: 'mono' }, pct(Math.max(o.v, 1 - o.v)) + ' · all ' + pct(o.v >= 0.5 ? o.base : 1 - o.base))),
        track('Funded members ' + pct(o.v) + ' toward ' + o.x.side_1 + ', all members ' + pct(o.base), [['ring', o.base], ['at', o.v]], o.x))))] : null,
    sourceMoney(), gaps.length ? sourceVotes() : null];
}

function memberPanel(m: Member, edges: Edge[], focusOn: (id: string) => void, close: () => void): Kid {
  const max = Math.max(1, ...edges.map(e => e.amt)), given = edges.reduce((a, e) => a + e.amt, 0);
  return [
    h('header', { class: 'phead' }, face(m, { link: false }), h('div', null, h('h2', null, m.name), h('p', null, ROLE[m.body] + ' · ', partyChip(m))),
      h('button', { type: 'button', class: 'x', 'aria-label': 'Back to the donor', onclick: close }, '×')),
    h('p', { class: 'big mono' }, usd(given)),
    h('p', { class: 'sub' }, 'from the donors shown' + (m.raised ? ', of ' + usd(m.raised) + ' raised since ' + db.site.period.from.slice(0, 4) + ' (' + pct(given / m.raised) + ')' : '')),
    h('h3', null, 'From the donors shown'),
    h('ol', { class: 'recips' }, [...edges].sort((a, b) => b.amt - a.amt).map(e => h('li', null, mark(e.f.name), h('span', { class: 'grow' },
      h('span', { class: 'line' }, h('button', { type: 'button', class: 'as-link', onclick: () => focusOn(e.f.id) }, e.f.name), h('span', { class: 'mono' }, usd(e.amt))), bar(e.amt, max))))),
    m.kinds && m.raised ? [h('h3', null, 'Where all their money came from'),
      kindsBar(m.kinds, m.raised)] : null,
    m.top.length ? [h('h3', null, 'Largest funders overall'), h('ol', { class: 'plain' }, m.top.map(([id, name, total]) => h('li', { class: 'line' }, link(funderHref(id), name), h('span', { class: 'mono' }, usd(total)))))] : null,
    h('p', null, h('a', { class: 'btn primary', href: memberHref(m) }, 'Open ' + m.name.split(' ')[0] + '\'s record')),
    sourceMoney()];
}
