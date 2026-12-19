// Design lab: five layouts over the same record, switched from the top bar. A prototype for choosing a direction,
// not the product. Data: static/data/lab.json (app/build_lab.py), topics.json and topic/<id>.json.
// Choices in this file: party is a letter and a shape, not a colour; the two end colours mark the two sides of a
// direction or the two ends of a topic; accent marks selection.
export {};

type Body = 'House' | 'Senate';
type Cell = 'A' | 'B' | 'y' | 'n' | '-' | '';
interface Dir { id: string; name: string; side_1: string; side_2: string }
interface LabMember { id: string; body: Body; party: string; district: string; name: string; photo: string | null; dirs: [number, number][]; raised: number | null; kinds: [number, number, number] | null; top: [string, string, number][] }
interface LabFunder { id: string; name: string; kind: string; total: number; to: [number, number][] }
interface Lab { directions: Dir[]; members: LabMember[]; funders: LabFunder[]; funders_total: number; period: { from: string; to: string } }
interface TopicCard { id: string; question: string; end_a: string; end_b: string; subject_ids: string[]; parent_id: string | null; bills: Record<string, number>; contested: Record<string, number> }
interface Topics { subjects: { id: string; name: string }[]; topics: TopicCard[] }
interface Tally { yeas: number; nays: number; contested: boolean; by_party: Record<string, [number, number]>; lis_url: string }
interface Bill { id: string; number: string; title: string; lis_url: string; end: string; reason: string; outcome: string | null; votes: Partial<Record<Body, Tally>> }
interface TopicPage { topic: TopicCard; children: { id: string; question: string }[]; bills: Bill[];
  chambers: Record<Body, { bills: string[]; members: { id: string; party: string; name: string; cells: Cell[] }[] }> }
interface Meta { session: string; retrieved: string; source_name: string; source_url: string }
type Kid = Node | string | number | null | false | undefined | Kid[];
type Attrs = Record<string, unknown> | null;

// ---- DOM helpers: every string reaches the page as a text node ----
const flat = (k: Kid): (Node | string)[] => Array.isArray(k) ? k.flatMap(flat) : k == null || k === false ? [] : [typeof k === 'number' ? String(k) : k];
const tipBox = document.getElementById('tip')!;
function tipOn(node: Element, text: string): void {
  node.setAttribute('aria-label', text);
  node.addEventListener('pointerenter', () => { tipBox.textContent = text; tipBox.hidden = false; });
  node.addEventListener('pointermove', e => placeTip(e as PointerEvent));
  node.addEventListener('pointerleave', () => { tipBox.hidden = true; });
}
function placeTip(e: PointerEvent): void {
  const w = tipBox.offsetWidth, x = Math.min(e.clientX + 14, innerWidth - w - 8);
  tipBox.style.left = Math.max(8, x) + 'px';
  tipBox.style.top = (e.clientY + 18 + tipBox.offsetHeight > innerHeight ? e.clientY - tipBox.offsetHeight - 10 : e.clientY + 18) + 'px';
}
function make<E extends Element>(node: E, attrs: Attrs, kids: Kid[]): E {
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'tip') tipOn(node, String(v));
    else if (k === 'style') (node as unknown as ElementCSSInlineStyle).style.cssText = String(v); // the CSP drops style attributes; the CSSOM is allowed
    else if (typeof v === 'function') node.addEventListener(k.slice(2), v as EventListener);
    else node.setAttribute(k, v === true ? '' : String(v));
  }
  node.append(...flat(kids));
  return node;
}
const h = (tag: string, attrs: Attrs, ...kids: Kid[]): HTMLElement => make(document.createElement(tag), attrs, kids);
const s = (tag: string, attrs: Attrs, ...kids: Kid[]): SVGElement => make(document.createElementNS('http://www.w3.org/2000/svg', tag), attrs, kids);
/** Attributes that make an SVG mark act as a button, for mouse and keyboard. */
const press = (fn: () => void): Record<string, unknown> => ({ tabindex: 0, role: 'button', onclick: fn,
  onkeydown: (e: KeyboardEvent) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fn(); } } });

// ---- small maths and words ----
const usd = (n: number): string => '$' + Math.round(n).toLocaleString('en-US');
const usdK = (n: number): string => n >= 1e6 ? '$' + (n / 1e6).toFixed(n >= 1e7 ? 0 : 1) + 'M' : n >= 1e3 ? '$' + Math.round(n / 1e3) + 'k' : '$' + n;
const pct = (x: number): string => Math.round(100 * x) + '%';
const clamp = (x: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, x));
const median = (v: number[]): number => { const a = [...v].sort((x, y) => x - y); return a.length ? (a[(a.length - 1) >> 1] + a[a.length >> 1]) / 2 : 0; };
const mean = (v: number[]): number => v.reduce((a, b) => a + b, 0) / (v.length || 1);
const trunc = (t: string, n: number): string => t.length > n ? t.slice(0, n - 1).trimEnd() + '…' : t;
const PARTY: Record<string, string> = { D: 'Democrats', R: 'Republicans' };
const KINDS = ['political committee', 'business or organisation', 'individual'];
const KIND_WORDS = ['individuals', 'businesses and organisations', 'political committees'];
const ENOUGH = 10; // a direction is drawn as an axis or a column only when the median member has this many counted votes on it

/** Squarified treemap: rectangles with areas in proportion to v, filling x, y, w, h. */
function squarify<T>(items: { v: number; d: T }[], x: number, y: number, w: number, h0: number): { d: T; x: number; y: number; w: number; h: number }[] {
  const out: { d: T; x: number; y: number; w: number; h: number }[] = [];
  const rest = items.filter(i => i.v > 0).sort((a, b) => b.v - a.v);
  const scale = w * h0 / rest.reduce((a, i) => a + i.v, 0);
  let hh = h0;
  const worst = (row: typeof rest, sum: number, short: number): number => {
    const side = sum * scale / short;
    return Math.max(...row.map(i => { const len = i.v * scale / side; return Math.max(side / len, len / side); }));
  };
  while (rest.length) {
    const short = Math.min(w, hh), row: typeof rest = [];
    let sum = 0;
    while (rest.length && (!row.length || worst([...row, rest[0]], sum + rest[0].v, short) <= worst(row, sum, short))) { sum += rest[0].v; row.push(rest.shift()!); }
    const side = sum * scale / short;
    let off = 0;
    for (const i of row) {
      const len = i.v * scale / side;
      out.push(w >= hh ? { d: i.d, x, y: y + off, w: side, h: len } : { d: i.d, x: x + off, y, w: len, h: side });
      off += len;
    }
    if (w >= hh) { x += side; w -= side; } else { y += side; hh -= side; }
  }
  return out;
}
{ // self-check: areas are proportional, add up to the whole and stay inside
  const r = squarify([6, 6, 4, 3, 2, 2, 1].map(v => ({ v, d: v })), 0, 0, 6, 4);
  console.assert(r.length === 7 && r.every(t => Math.abs(t.w * t.h - t.d) < 1e-9 && t.x >= -1e-9 && t.y >= -1e-9 && t.x + t.w <= 6 + 1e-9 && t.y + t.h <= 4 + 1e-9), 'squarify');
}

// ---- data and state ----
let L: Lab, T: Topics, META: Meta;
let usable: boolean[] = []; // per direction: enough votes to draw
const DESIGNS: [string, string, string][] = [
  ['web', 'Money web', 'Who gives to whom. Pick a funder to see every member it gave to, or a member to see who gave.'],
  ['space', 'Vote space', 'Every member placed by how they voted on three directions at once. Drag to turn it.'],
  ['atlas', 'Topic atlas', 'All the questions the session voted on, sized by bills. Darker means more of its bills had a contested vote.'],
  ['wall', 'Fingerprint wall', 'One small chart per member: each bar is a direction, up for its first side, down for its second.'],
  ['cross', 'Crossing', 'Money against votes: how the members a funder gave to voted on each direction, weighted by the amount.'],
];
const S = { design: 'web', member: null as number | null, funder: null as number | null, focus: null as 'member' | 'funder' | null, body: 'All' as 'All' | Body };
const stage = document.getElementById('stage')!;
const inBody = (m: LabMember): boolean => S.body === 'All' || m.body === S.body;
const share = (m: LabMember, d: number): number | null => { const [a, b] = m.dirs[d]; return a + b ? a / (a + b) : null; };
const who = (m: LabMember): string => (m.body === 'House' ? 'Del. ' : 'Sen. ') + m.name + ' (' + m.party + ')';
const shares = (d: number, keep: (m: LabMember) => boolean): number[] => L.members.filter(keep).map(m => share(m, d)).filter((v): v is number => v != null);
const partyMedian = (m: LabMember, d: number): number => median(shares(d, o => o.body === m.body && o.party === m.party));

function set(patch: Partial<typeof S>): void { Object.assign(S, patch); render(); }
const pickMember = (i: number | null): void => set({ member: i, focus: i == null ? null : 'member' });
const pickFunder = (i: number | null): void => set({ funder: i, focus: i == null ? null : 'funder' });

function render(): void {
  // keep scroll positions and keyboard focus across a redraw
  const scrolls = new Map([...stage.querySelectorAll<HTMLElement>('[data-keep]')].map(e => [e.dataset.keep!, e.scrollTop]));
  const focusKey = (document.activeElement as HTMLElement | null)?.dataset?.k;
  tipBox.hidden = true;
  stage.replaceChildren(VIEWS[S.design]());
  for (const e of stage.querySelectorAll<HTMLElement>('[data-keep]')) e.scrollTop = scrolls.get(e.dataset.keep!) || 0;
  if (focusKey) stage.querySelector<HTMLElement>('[data-k="' + focusKey + '"]')?.focus();
  for (const b of document.querySelectorAll<HTMLElement>('#designs button')) b.setAttribute('aria-pressed', String(b.dataset.design === S.design));
  document.getElementById('what')!.textContent = DESIGNS.find(d => d[0] === S.design)![2];
  if (location.hash !== '#' + S.design) history.replaceState(null, '', '#' + S.design);
}

// ---- shared pieces ----
function seg<V extends string>(label: string, options: [V, string][], current: V, choose: (v: V) => void): HTMLElement {
  return h('div', { class: 'field' }, h('span', { class: 'label' }, label),
    h('div', { class: 'seg', role: 'group', 'aria-label': label }, options.map(([v, text]) =>
      h('button', { type: 'button', 'aria-pressed': String(v === current), 'data-k': label + v, onclick: () => choose(v) }, text))));
}
const chamberSeg = (): HTMLElement => seg('Chamber', [['All', 'Both'], ['House', 'House'], ['Senate', 'Senate']], S.body, v => set({ body: v }));
function select(label: string, options: [number, string][], current: number, choose: (v: number) => void): HTMLElement {
  return h('label', { class: 'field' }, h('span', { class: 'label' }, label),
    h('select', { 'data-k': label, onchange: (e: Event) => choose(Number((e.target as HTMLSelectElement).value)) },
      options.map(([v, text]) => h('option', { value: v, selected: v === current }, text))));
}
/** A party mark: circle for D, square for R, diamond otherwise. Shape and letter carry party; colour never does. */
function mark(m: LabMember, x: number, y: number, r: number, attrs: Attrs): SVGElement {
  if (m.party === 'D') return s('circle', { cx: x, cy: y, r, ...attrs });
  const q = r * 0.88;
  return s('rect', { x: x - q, y: y - q, width: 2 * q, height: 2 * q, transform: m.party === 'R' ? null : `rotate(45 ${x} ${y})`, ...attrs });
}
const shapeKey = (): HTMLElement => h('p', { class: 'small key' },
  h('span', { class: 'dot' }), ' Democrat ', h('span', { class: 'sq' }), ' Republican. Party is a shape here, never a colour.');
/** Rows of name, amount and a bar scaled to the largest. */
function bars(rows: { label: Kid; value: number; click?: () => void; k?: string }[]): HTMLElement {
  const max = Math.max(1, ...rows.map(r => r.value));
  return h('ul', { class: 'bars' }, rows.map(r => h('li', null,
    r.click ? h('button', { type: 'button', class: 'link', 'data-k': r.k, onclick: r.click }, r.label) : h('span', null, r.label),
    h('span', { class: 'data' }, usd(r.value)),
    h('span', { class: 'bar', style: 'width:' + (100 * r.value / max).toFixed(1) + '%' }))));
}
const moneySource = (): HTMLElement => h('p', { class: 'small' }, 'Source: itemised contributions in ',
  h('a', { href: 'https://apps.elections.virginia.gov/SBE_CSV/CF/' }, 'Virginia Department of Elections reports'),
  ', ' + L.period.from + ' to ' + L.period.to + '. Funder names were matched by rule and not checked by a person.');
const voteSource = (): HTMLElement => h('p', { class: 'small' }, 'Source: final passage votes, ' + META.session + ', ',
  h('a', { href: META.source_url }, META.source_name), ', retrieved ' + META.retrieved + '. Direction tags were agreed by two raters and not checked by a person.');
/** The member's official photo, or nothing when the chamber's list had none. Decorative: the name is always beside it. */
const photo = (m: LabMember): Kid => m.photo ? h('img', { class: 'photo', src: '/data/photos/' + m.photo, alt: '', loading: 'lazy' }) : null;
const closeButton = (fn: () => void): HTMLElement => h('button', { type: 'button', class: 'plain close', onclick: fn }, 'Clear');

function directionRows(m: LabMember): HTMLElement {
  return h('ul', { class: 'dirs' }, L.directions.map((x, d) => {
    const v = share(m, d), n = m.dirs[d][0] + m.dirs[d][1];
    if (v == null) return h('li', { class: 'none' }, h('span', null, x.name), h('span', { class: 'small' }, 'no counted votes'));
    const side = v >= 0.5 ? x.side_1 : x.side_2;
    return h('li', { tip: x.name + '\n' + pct(v) + ' of ' + n + ' votes toward "' + x.side_1 + '"\n' + who(m).split(' (')[0] + "'s party in the " + m.body + ': median ' + pct(partyMedian(m, d)) },
      h('span', null, x.name),
      h('span', { class: 'small' }, h('span', { class: 'data' }, pct(Math.max(v, 1 - v))), ' ' + side + ', ', h('span', { class: 'data' }, n), ' votes'),
      h('span', { class: 'track' }, h('span', { class: 'tick', style: 'left:' + 100 * partyMedian(m, d) + '%' }), h('span', { class: 'at', style: 'left:' + 100 * v + '%' })));
  }));
}

function memberPanel(i: number): HTMLElement {
  const m = L.members[i];
  return h('aside', { class: 'side', 'data-keep': 'side' }, closeButton(() => pickMember(null)),
    photo(m), h('h2', null, m.name),
    h('p', { class: 'small' }, (PARTY[m.party] || m.party).replace(/s$/, '') + ', ' + (m.body === 'House' ? 'House of Delegates' : 'Senate') + ', district ', h('span', { class: 'data' }, m.district)),
    m.raised == null ? h('p', { class: 'small' }, 'No campaign committee matched to this member (not found by us).') : [
      h('p', { class: 'big data' }, usd(m.raised)), h('p', { class: 'small' }, 'raised in itemised contributions'),
      h('div', { class: 'stackbar' }, m.kinds!.map((k, j) => h('span', { style: 'flex:' + Math.max(k, 1), class: 'k' + j, tip: KIND_WORDS[j] + ': ' + usd(k) }))),
      h('p', { class: 'small' }, m.kinds!.map((k, j) => [h('span', { class: 'sw k' + j }), ' ' + pct(k / (m.raised || 1)) + ' ' + KIND_WORDS[j] + (j < 2 ? ' ' : '')])),
      h('h3', null, 'Largest funders'),
      bars(m.top.map(([id, name, total]) => {
        const fi = L.funders.findIndex(f => f.id === id);
        return { label: name, value: total, k: 'f' + id, click: fi < 0 ? undefined : () => pickFunder(fi) };
      })),
      moneySource()],
    h('h3', null, 'Votes by direction'),
    h('p', { class: 'small' }, 'The dot is this member. The tick is the median of the same party in the same chamber. Left end: the second side. Right end: the first side.'),
    directionRows(m), voteSource(),
    m.photo ? h('p', { class: 'small' }, 'Photo: the ' + (m.body === 'House' ? 'House of Delegates' : 'Senate of Virginia') + ' member list.') : null,
    h('p', null, h('a', { href: '/#/member/' + encodeURIComponent(m.id) }, 'Full record on the current site')));
}

function funderPanel(i: number): HTMLElement {
  const f = L.funders[i], to = f.to.filter(([mi]) => inBody(L.members[mi]));
  const total = to.reduce((a, e) => a + e[1], 0) || 1;
  const sumOf = (keep: (m: LabMember) => boolean): number => to.filter(([mi]) => keep(L.members[mi])).reduce((a, e) => a + e[1], 0);
  const parts = [...new Set(to.map(([mi]) => L.members[mi].party))].sort().map(p => [p, sumOf(m => m.party === p)] as [string, number]);
  return h('aside', { class: 'side', 'data-keep': 'side' }, closeButton(() => pickFunder(null)),
    h('h2', null, f.name), h('p', { class: 'small' }, f.kind),
    h('p', { class: 'big data' }, usd(total)),
    h('p', { class: 'small' }, 'given to ', h('span', { class: 'data' }, to.length), ' sitting members' + (S.body === 'All' ? '' : ' of the ' + S.body)),
    h('div', { class: 'stackbar' }, parts.map(([p, v], j) => h('span', { style: 'flex:' + Math.max(v, 1), class: 'k' + j * 2, tip: (PARTY[p] || p) + ': ' + usd(v) }, p))),
    h('p', { class: 'small' }, parts.map(([p, v]) => pct(v / total) + ' to ' + (PARTY[p] || p)).join(', ') + '.'),
    h('p', null, h('button', { type: 'button', class: 'plain', onclick: () => { crossCell = null; set({ design: 'cross' }); } }, 'See how these members voted')),
    h('h3', null, 'Members it gave to'),
    bars(to.map(([mi, v]) => ({ label: who(L.members[mi]), value: v, k: 'm' + mi, click: () => pickMember(mi) }))),
    moneySource(),
    h('p', null, h('a', { href: '/#/funder/' + encodeURIComponent(f.id) }, 'Full record on the current site')));
}
/** The side panel: the picked member, or the picked funder where the view shows funders, or the view's own opening words. */
const sidePanel = (empty: Kid[], funders = false): HTMLElement =>
  S.member != null && !(funders && S.focus === 'funder') ? memberPanel(S.member) : funders && S.funder != null ? funderPanel(S.funder) : h('aside', { class: 'side' }, empty);

// ---- 1. Money web ----
let kinds = new Set(KINDS);
let minGift = 0;
/** Funders of the chosen kinds with their gifts in view: chamber filter and minimum applied, largest first. */
function fundersInView(): { f: LabFunder; i: number; total: number; to: [number, number][] }[] {
  return L.funders.map((f, i) => {
    const to = f.to.filter(([mi, v]) => inBody(L.members[mi]) && v >= minGift);
    return { f, i, to, total: to.reduce((a, e) => a + e[1], 0) };
  }).filter(o => kinds.has(o.f.kind) && o.total > 0).sort((a, b) => b.total - a.total);
}
const kindChecks = (): HTMLElement => h('div', { class: 'field' }, h('span', { class: 'label' }, 'Kind of funder'), KINDS.map(k =>
  h('label', { class: 'check' }, h('input', { type: 'checkbox', checked: kinds.has(k), 'data-k': 'kind' + k,
    onchange: () => { kinds = new Set(KINDS.filter(o => (o === k) !== kinds.has(o))); render(); } }), ' ' + k)));

function viewWeb(): HTMLElement {
  const W = 1080, H = 690, cx = W / 2, cy = H / 2, all = fundersInView();
  const drawn = all.slice(0, 12);
  if (S.funder != null && !drawn.some(o => o.i === S.funder)) { const sel = all.find(o => o.i === S.funder); if (sel) drawn[drawn.length - 1] = sel; }
  // Members sit on two arcs: Democrats left, Republicans right; House on the outer ring, Senate on the inner.
  // ponytail: two parties assumed; a third would join the right arc. Give it its own arc when one is seated.
  const pos = new Map<number, [number, number]>();
  const rings: Body[] = S.body === 'All' ? ['House', 'Senate'] : [S.body];
  rings.forEach((body, ring) => [true, false].forEach(left => {
    const group = L.members.map((m, i) => ({ m, i })).filter(o => o.m.body === body && (o.m.party === 'D') === left).sort((a, b) => Number(a.m.district) - Number(b.m.district));
    group.forEach((o, j) => {
      const deg = left ? 106 + 148 * (j + 0.5) / group.length : 74 - 148 * (j + 0.5) / group.length, t = deg * Math.PI / 180;
      pos.set(o.i, [cx + (400 - ring * 70) * Math.cos(t), cy - (322 - ring * 62) * Math.sin(t)]);
    });
  }));
  const fpos = new Map(drawn.map((o, j) => [o.i, [cx + (j % 3 - 1) * 128, cy - 176 + Math.floor(j / 3) * 116] as [number, number]]));
  const maxTotal = Math.max(1, ...drawn.map(o => o.total));
  const hotFunder = S.focus === 'funder' ? S.funder : null, hotMember = S.focus === 'member' ? S.member : null, any = hotFunder != null || hotMember != null;
  const edges: SVGElement[] = [], hot: { fi: number; mi: number; v: number }[] = [];
  for (const o of drawn) for (const [mi, v] of o.to) {
    const isHot = o.i === hotFunder || mi === hotMember;
    if (isHot) hot.push({ fi: o.i, mi, v }); else edges.push(edge(o.i, mi, 'edge' + (any ? ' dim' : ''), 1));
  }
  const maxHot = Math.max(1, ...hot.map(e => e.v));
  function edge(fi: number, mi: number, cls: string, width: number): SVGElement {
    const [fx, fy] = fpos.get(fi)!, [mx, my] = pos.get(mi)!;
    return s('path', { class: cls, 'stroke-width': width, d: `M${fx} ${fy}Q${(fx + mx) / 2 * 0.8 + cx * 0.2} ${(fy + my) / 2 * 0.8 + cy * 0.2} ${mx} ${my}` });
  }
  hot.sort((a, b) => a.v - b.v).forEach(e => edges.push(edge(e.fi, e.mi, 'edge hot', 1 + 9 * Math.sqrt(e.v / maxHot))));
  const linked = new Set(hot.map(e => e.mi)), named = new Map(hotFunder == null ? [] : hot.slice(-12).map(e => [e.mi, e.v] as [number, number]));
  if (hotMember != null) named.set(hotMember, 0);
  // Name labels sit outside the ring; on each side, push a label down when it would land on the one above.
  const labelY = new Map<number, number>();
  for (const left of [true, false]) {
    let last = -Infinity;
    [...named.keys()].filter(i => pos.has(i) && (pos.get(i)![0] < cx) === left).sort((a, b) => pos.get(a)![1] - pos.get(b)![1])
      .forEach(i => { last = Math.max(pos.get(i)![1], last + 14); labelY.set(i, last); });
  }
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'web', role: 'group', 'aria-label': 'Funders in the middle, members around them' },
    s('text', { x: 16, y: 20, class: 'cap' }, 'Democrats'), s('text', { x: W - 16, y: 20, class: 'cap', 'text-anchor': 'end' }, 'Republicans'),
    s('text', { x: cx, y: 20, class: 'note', 'text-anchor': 'middle' }, rings.length > 1 ? 'outer ring: House · inner ring: Senate' : S.body),
    edges,
    [...pos].map(([i, [x, y]]) => {
      const m = L.members[i], on = !any || linked.has(i) || i === hotMember, amount = named.get(i);
      return s('g', { class: 'm' + (on ? '' : ' dim') + (i === S.member ? ' sel' : ''), 'data-k': 'wm' + i, ...press(() => pickMember(i)),
        tip: who(m) + ', district ' + m.district + (m.raised == null ? '' : '\n' + usd(m.raised) + ' raised') },
        mark(m, x, y, linked.has(i) || i === hotMember ? 6.5 : 4.5, null),
        named.has(i) ? s('text', { x: x + (x < cx ? -11 : 11), y: labelY.get(i)! + 4, 'text-anchor': x < cx ? 'end' : 'start', class: 'name' }, trunc(m.name, 22) + (amount ? '  ' + usdK(amount) : '')) : null);
    }),
    drawn.map(o => {
      const [x, y] = fpos.get(o.i)!, r = 9 + 25 * Math.sqrt(o.total / maxTotal), sel = o.i === hotFunder, dim = any && !sel && !(hotMember != null && o.to.some(e => e[0] === hotMember));
      return s('g', { class: 'f' + (sel ? ' sel' : '') + (dim ? ' dim' : ''), 'data-k': 'wf' + o.i, ...press(() => pickFunder(o.i)), tip: o.f.name + '\n' + usd(o.total) + ' to ' + o.to.length + ' members' },
        s('circle', { cx: x, cy: y, r }), s('text', { x, y: y + r + 13, 'text-anchor': 'middle', class: 'name' }, trunc(o.f.name, 17)),
        s('text', { x, y: y + r + 26, 'text-anchor': 'middle', class: 'amt' }, usdK(o.total)));
    }));
  const label = h('span', { class: 'data' }, minGift ? usd(minGift) + ' or more' : 'any amount');
  return h('div', { class: 'panes' },
    h('div', { class: 'rail', 'data-keep': 'rail' }, chamberSeg(), kindChecks(),
      h('label', { class: 'field' }, h('span', { class: 'label' }, 'Smallest total shown'), label,
        h('input', { type: 'range', min: 0, max: 50000, step: 2500, value: minGift, 'data-k': 'min',
          oninput: (e: Event) => { const v = Number((e.target as HTMLInputElement).value); label.textContent = v ? usd(v) + ' or more' : 'any amount'; },
          onchange: (e: Event) => { minGift = Number((e.target as HTMLInputElement).value); render(); } })),
      h('div', { class: 'field' }, h('span', { class: 'label' }, 'Funders, largest first'),
        h('p', { class: 'small' }, 'The ' + L.funders.length + ' largest of ' + L.funders_total.toLocaleString('en-US') + ' funders. The first twelve are drawn; pick any to draw it.'),
        bars(all.map(o => ({ label: o.f.name, value: o.total, k: 'rf' + o.i, click: () => pickFunder(o.i) }))))),
    h('div', { class: 'main' }, svg, shapeKey()),
    sidePanel([h('h2', null, 'Pick a funder or a member'),
      h('p', null, 'Each line is money from a funder to a sitting member. Lines get thicker with the amount once you pick one end.'),
      h('p', { class: 'small' }, 'A line shows that money was given. It does not show why, or what came of it.'), moneySource()], true));
}

// ---- 2. Vote space ----
let axes: [number, number, number] = [0, 7, 3];
let yaw = -0.62, pitch = 0.3, spinning = !matchMedia('(prefers-reduced-motion: reduce)').matches, sized = true, zoomed = true;
function viewSpace(): HTMLElement {
  const W = 820, H = 640, R = 168, AX = ['X', 'Y', 'Z'];
  const pts = L.members.map((m, i) => ({ m, i, p: axes.map(d => share(m, d)) })).filter(o => inBody(o.m));
  const shown = pts.filter(o => o.p.every(v => v != null)) as { m: LabMember; i: number; p: number[] }[];
  const maxRaised = Math.max(1, ...L.members.map(m => m.raised || 0));
  // Each axis runs from lo to hi: 0 to 100%, or zoomed to the tenth below the lowest share and the tenth above the highest.
  const range = [0, 1, 2].map(a => zoomed && shown.length ? [Math.floor(Math.min(...shown.map(o => o.p[a])) * 10) / 10, Math.ceil(Math.max(...shown.map(o => o.p[a])) * 10 + 1e-9) / 10] : [0, 1]);
  const at = (v: number, a: number): number => (v - range[a][0]) / (range[a][1] - range[a][0]) * 2 - 1;
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'space', role: 'group', 'aria-label': 'Members placed on three directions' });
  let hovering = false;
  const proj = (x: number, y: number, z: number): [number, number, number] => {
    const x1 = x * Math.cos(yaw) + z * Math.sin(yaw), z1 = -x * Math.sin(yaw) + z * Math.cos(yaw);
    const y1 = y * Math.cos(pitch) - z1 * Math.sin(pitch), z2 = y * Math.sin(pitch) + z1 * Math.cos(pitch), k = 6 / (6 + z2);
    return [W / 2 + x1 * k * R, H / 2 + 8 - y1 * k * R, z2];
  };
  const line = (a: number[], b: number[], cls: string): SVGElement => {
    const [x1, y1] = proj(a[0], a[1], a[2]), [x2, y2] = proj(b[0], b[1], b[2]);
    return s('line', { x1, y1, x2, y2, class: cls });
  };
  const draw = (): void => {
    const box: SVGElement[] = [];
    for (let a = 0; a < 3; a++) for (const u of [-1, 1]) for (const v of [-1, 1]) {
      const p = [0, 0, 0], q = [0, 0, 0];
      p[a] = -1; q[a] = 1; p[(a + 1) % 3] = q[(a + 1) % 3] = u; p[(a + 2) % 3] = q[(a + 2) % 3] = v;
      box.push(line(p, q, u === -1 && v === -1 ? 'axis' : 'cube'));
    }
    box.push(line([-1, -1, 0], [1, -1, 0], 'mid'), line([0, -1, -1], [0, -1, 1], 'mid'));
    const ends = [0, 1, 2].map(a => {
      const p = [-1, -1, -1]; p[a] = 1.14;
      const [x, y] = proj(p[0], p[1], p[2]);
      return s('text', { x: clamp(x, 8, W - 8), y: y + 14, class: 'axis-name', 'text-anchor': x > W - 200 ? 'end' : x < 200 ? 'start' : 'middle' }, AX[a] + '  ' + L.directions[axes[a]].side_1 + '  ' + pct(range[a][1]));
    });
    const [ox, oy] = proj(-1.1, -1.1, -1.1);
    const marks = shown.map(o => {
      const [x, y, z] = [at(o.p[0], 0), at(o.p[1], 1), at(o.p[2], 2)], [sx, sy, depth] = proj(x, y, z), [fx, fy] = proj(x, -1, z);
      return { o, sx, sy, depth, fx, fy };
    }).sort((a, b) => b.depth - a.depth);
    svg.replaceChildren(...box, ...ends, s('text', { x: ox, y: oy + 12, class: 'note', 'text-anchor': 'middle' }, range.map((r, a) => AX[a] + ' ' + pct(r[0])).join(' · ')),
      ...marks.map(k => s('circle', { cx: k.fx, cy: k.fy, r: 1.6, class: 'shadow' })),
      ...marks.flatMap(k => {
        const near = clamp((1.8 - k.depth) / 3.6, 0, 1), sel = k.o.i === S.member;
        const r = (sized && k.o.m.raised ? 3 + 7 * Math.sqrt(k.o.m.raised / maxRaised) : 4.5) * (0.75 + 0.5 * near);
        return [sel ? s('line', { x1: k.sx, y1: k.sy, x2: k.fx, y2: k.fy, class: 'stem' }) : null,
          mark(k.o.m, k.sx, k.sy, r, { class: 'pt' + (sel ? ' sel' : ''), style: 'opacity:' + (0.4 + 0.6 * near).toFixed(2), 'data-k': 'sp' + k.o.i, ...press(() => pickMember(k.o.i)),
            tip: who(k.o.m) + k.o.p.map((v, a) => '\n' + AX[a] + ' ' + pct(v) + ' toward "' + L.directions[axes[a]].side_1 + '"').join('') })].filter((e): e is SVGElement => !!e);
      }));
  };
  draw();
  // Drag to turn. Listen on the window while dragging so a plain click on a mark still reaches the mark.
  svg.addEventListener('pointerdown', e => {
    let px = e.clientX, py = e.clientY;
    const move = (ev: PointerEvent): void => {
      spinning = false; tipBox.hidden = true;
      yaw += (ev.clientX - px) * 0.008; pitch = clamp(pitch + (ev.clientY - py) * 0.008, -Math.PI / 2, Math.PI / 2);
      px = ev.clientX; py = ev.clientY; draw();
    };
    addEventListener('pointermove', move);
    addEventListener('pointerup', () => removeEventListener('pointermove', move), { once: true });
  });
  svg.addEventListener('pointerenter', () => { hovering = true; });
  svg.addEventListener('pointerleave', () => { hovering = false; });
  const spin = (): void => { if (!svg.isConnected) return; if (spinning && !hovering) { yaw += 0.0025; draw(); } requestAnimationFrame(spin); };
  requestAnimationFrame(() => requestAnimationFrame(spin));
  const turnTo = (y: number, p: number): void => { spinning = false; yaw = y; pitch = p; draw(); };
  const options = L.directions.map((x, d) => [d, x.name + (usable[d] ? '' : ' (few votes)')] as [number, string]);
  const axisField = (a: number): HTMLElement => h('div', { class: 'field' },
    select(AX[a] + ' axis', options, axes[a], v => { axes[a] = v; render(); }),
    h('p', { class: 'small' }, '100%: ' + L.directions[axes[a]].side_1 + '. 0%: ' + L.directions[axes[a]].side_2 + '.'));
  return h('div', { class: 'panes' },
    h('div', { class: 'rail', 'data-keep': 'rail' }, chamberSeg(), [0, 1, 2].map(axisField),
      h('div', { class: 'field' }, h('span', { class: 'label' }, 'Look from'), h('div', { class: 'seg' },
        h('button', { type: 'button', onclick: () => turnTo(0, 0) }, 'Front'), h('button', { type: 'button', onclick: () => turnTo(0, Math.PI / 2) }, 'Top'),
        h('button', { type: 'button', onclick: () => turnTo(-Math.PI / 2, 0) }, 'Side'), h('button', { type: 'button', onclick: () => turnTo(-0.62, 0.3) }, 'Corner')),
        h('p', { class: 'small' }, 'Front shows X against Y, top shows X against Z, side shows Z against Y.')),
      h('label', { class: 'check' }, h('input', { type: 'checkbox', checked: spinning, 'data-k': 'spin', onchange: (e: Event) => { spinning = (e.target as HTMLInputElement).checked; } }), ' Turn slowly'),
      h('label', { class: 'check' }, h('input', { type: 'checkbox', checked: zoomed, 'data-k': 'zoom', onchange: (e: Event) => { zoomed = (e.target as HTMLInputElement).checked; render(); } }), ' Zoom to where the votes are'),
      h('label', { class: 'check' }, h('input', { type: 'checkbox', checked: sized, 'data-k': 'sized', onchange: (e: Event) => { sized = (e.target as HTMLInputElement).checked; render(); } }), ' Size marks by money raised')),
    h('div', { class: 'main' }, svg, shapeKey(),
      h('p', { class: 'small' }, 'A member\'s place on an axis is the share of their counted votes that moved toward its first side. The small dots are each mark\'s spot on the floor. The axis ends carry their percentages. ' +
        (pts.length - shown.length ? (pts.length - shown.length) + ' members have no counted votes on one of these axes and are not drawn.' : ''))),
    sidePanel([h('h2', null, 'Pick a member'),
      h('p', null, 'Members who voted alike sit close together. Change an axis to see whether the groups hold on another question.'),
      voteSource()]));
}

// ---- 3. Topic atlas ----
let atlasSize: 'bills' | 'contested' = 'bills', atlasTopic: string | null = null;
const topicPages = new Map<string, Promise<TopicPage>>();
const sum = (r: Record<string, number>): number => Object.values(r).reduce((a, b) => a + b, 0);
function viewAtlas(): HTMLElement {
  const W = 1000, H = 660, value = (t: TopicCard): number => atlasSize === 'bills' ? Math.max(1, sum(t.bills)) : sum(t.contested);
  // Subjects are tags: a topic with two subjects is drawn under both.
  const groups = T.subjects.map(sub => ({ sub, topics: T.topics.filter(t => t.subject_ids.includes(sub.id) && value(t) > 0) })).filter(g => g.topics.length);
  const tiles = squarify(groups.map(g => ({ v: g.topics.reduce((a, t) => a + value(t), 0), d: g })), 0, 0, W, H).flatMap(g => {
    const head = g.h > 34 && g.w > 60 ? 15 : 0;
    return [head ? h('div', { class: 'subject', style: box(g.x, g.y, g.w, head) }, g.d.sub.name) : null,
      ...squarify(g.d.topics.map(t => ({ v: value(t), d: t })), g.x, g.y + head, g.w, g.h - head).map(r => {
        const t = r.d, n = sum(t.bills), c = sum(t.contested), dark = n ? c / n : 0;
        return h('button', { type: 'button', class: 'tile' + (t.id === atlasTopic ? ' sel' : '') + (dark > 0.55 ? ' deep' : ''), 'data-k': 't' + g.d.sub.id + t.id,
          style: box(r.x, r.y, r.w, r.h) + ';--d:' + (9 + 61 * dark).toFixed(0) + '%',
          tip: t.question + '\n' + g.d.sub.name + '\n' + n + (n === 1 ? ' bill, ' : ' bills, ') + c + ' with a contested vote',
          onclick: () => { atlasTopic = t.id; render(); } },
          r.w > 46 && r.h > 24 ? h('span', null, t.question) : null,
          r.w > 30 && r.h > 12 ? h('i', { style: 'background:linear-gradient(90deg,var(--end-a) ' + 100 * t.bills.A / (n || 1) + '%,var(--end-b) 0 ' + 100 * (t.bills.A + t.bills.B) / (n || 1) + '%,var(--hairline) 0)' }) : null);
      })];
  });
  function box(x: number, y: number, w: number, hh: number): string {
    return `left:${(100 * x / W).toFixed(3)}%;top:${(100 * y / H).toFixed(3)}%;width:${(100 * w / W).toFixed(3)}%;height:${(100 * hh / H).toFixed(3)}%`;
  }
  return h('div', { class: 'panes atlas' },
    h('div', { class: 'main' },
      h('div', { class: 'toolbar' }, seg('Size tiles by', [['bills', 'Bills'], ['contested', 'Bills with a contested vote']], atlasSize, v => { atlasSize = v; render(); }),
        h('p', { class: 'small key' }, h('span', { class: 'ramp' }), ' lighter to darker: share of the topic\'s bills with a contested vote. The strip under a tile: bills toward ',
          h('span', { class: 'chip end-a' }, 'A'), ' and ', h('span', { class: 'chip end-b' }, 'B'), ' of that topic.')),
      h('div', { class: 'treemap', style: 'aspect-ratio:' + W + '/' + H }, tiles),
      h('p', { class: 'small' }, T.topics.length + ' topics under ' + T.subjects.length + ' subjects. A topic tagged with two subjects appears under both. Topic wording is a draft.')),
    atlasTopic ? topicDrawer(atlasTopic) : h('aside', { class: 'side wide' }, h('h2', null, 'Pick a topic'),
      h('p', null, 'Each tile is a question with two named ends. Open one to see its bills and how every member voted on them.'),
      h('p', { class: 'small' }, 'A bill counts as contested when the smaller of yeas and nays is at least 10% of their sum.')));
}

function topicDrawer(id: string): HTMLElement {
  const panel = h('aside', { class: 'side wide', 'data-keep': 'side' }, h('p', { class: 'small' }, 'Loading the topic'));
  if (!topicPages.has(id)) topicPages.set(id, fetch('/data/topic/' + encodeURIComponent(id) + '.json').then(r => { if (!r.ok) throw new Error('not found'); return r.json(); }));
  topicPages.get(id)!.then(d => {
    const tally = (b: Bill, body: Body): Kid => {
      const t = b.votes[body];
      return t ? h('a', { class: 'data', href: t.lis_url, tip: body + ' final passage: ' + Object.entries(t.by_party).map(([p, [y, n]]) => p + ' ' + y + '-' + n).join(', ') }, body[0] + ' ' + t.yeas + '-' + t.nays) : null;
    };
    panel.replaceChildren(...flat([closeButton(() => { atlasTopic = null; render(); }),
      h('h2', null, d.topic.question),
      h('dl', { class: 'ends' }, h('dt', null, h('span', { class: 'chip end-a' }, 'A')), h('dd', null, d.topic.end_a), h('dt', null, h('span', { class: 'chip end-b' }, 'B')), h('dd', null, d.topic.end_b)),
      d.children.length ? h('p', { class: 'small' }, 'Includes the bills of ' + d.children.length + ' narrower topics.') : null,
      ...(['House', 'Senate'] as Body[]).filter(b => S.body === 'All' || S.body === b).map(body => heat(d, body)),
      h('h3', null, d.bills.length + (d.bills.length === 1 ? ' bill' : ' bills')),
      h('ul', { class: 'bills' }, d.bills.map(b => h('li', null,
        h('span', { class: 'chip ' + (b.end === 'A' ? 'end-a' : b.end === 'B' ? 'end-b' : 'none') }, b.end === 'mixed' ? 'A+B' : b.end),
        h('a', { class: 'data', href: b.lis_url }, b.number), ' ', tally(b, 'House'), ' ', tally(b, 'Senate'),
        b.outcome ? h('span', { class: 'small' }, ' ' + b.outcome) : null, h('div', { class: 'small' }, b.reason)))),
      voteSource(), h('p', null, h('a', { href: '/#/topic/' + encodeURIComponent(id) }, 'Full record on the current site'))]));
  }, () => panel.replaceChildren(h('p', null, 'This topic could not be loaded.')));
  return panel;
}

/** One chamber's votes on a topic as a grid: a row per member, a column per bill with a final passage vote. */
function heat(d: TopicPage, body: Body): Kid {
  const ch = d.chambers[body], cols = ch.bills.map(id => d.bills.find(b => b.id === id)!);
  if (!cols.length) return h('p', { class: 'small' }, 'No final passage vote in the ' + body + ' on this topic.');
  const rows = ch.members.map(m => {
    const a = m.cells.filter(c => c === 'A').length, n = a + m.cells.filter(c => c === 'B').length;
    return { m, v: n ? a / n : 0.5 };
  }).sort((x, y) => x.m.party.localeCompare(y.m.party) || y.v - x.v);
  const cw = clamp(Math.floor(430 / cols.length), 4, 22), rh = 5, left = 20, W = left + cols.length * cw, H = rows.length * rh;
  const says: Record<Cell, string> = { A: 'voted toward end A', B: 'voted toward end B', y: 'voted yes (not counted: mixed or side provision)', n: 'voted no (not counted: mixed or side provision)', '-': 'did not vote', '': 'no vote recorded' };
  const cls: Partial<Record<Cell, string>> = { A: 'ca', B: 'cb', y: 'cy', n: 'cy' };
  const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, width: W, height: H, class: 'heat', role: 'img', 'aria-label': body + ' votes: rows are members, columns are bills' },
    rows.flatMap((r, i) => r.m.cells.map((c, j) => cls[c] ? s('rect', { x: left + j * cw, y: i * rh, width: cw - 1, height: rh - 1, class: cls[c] }) : null)),
    [...new Set(rows.map(r => r.m.party))].map(p => {
      const first = rows.findIndex(r => r.m.party === p), count = rows.filter(r => r.m.party === p).length;
      return [s('text', { x: 0, y: (first + count / 2) * rh + 4, class: 'cap' }, p), s('line', { x1: 14, x2: 14, y1: first * rh + 1, y2: (first + count) * rh - 2, class: 'axis' })];
    }),
    rows.map((r, i) => L.members[S.member ?? -1]?.id === r.m.id ? s('rect', { x: left - 4, y: i * rh - 1, width: W - left + 4, height: rh + 1, class: 'rowsel' }) : null));
  svg.addEventListener('pointermove', e => {
    const b = svg.getBoundingClientRect(), i = Math.floor((e.clientY - b.top) / rh), j = Math.floor((e.clientX - b.left - left) / cw);
    if (!rows[i] || !cols[j]) { tipBox.hidden = true; return; }
    tipBox.textContent = rows[i].m.name + ' (' + rows[i].m.party + ')\n' + cols[j].number + ' (toward ' + cols[j].end + '): ' + says[rows[i].m.cells[j]];
    tipBox.hidden = false; placeTip(e);
  });
  svg.addEventListener('pointerleave', () => { tipBox.hidden = true; });
  return [h('h3', null, body + ': ' + rows.length + ' members by ' + cols.length + (cols.length === 1 ? ' bill' : ' bills')),
    h('p', { class: 'small' }, 'Each row is a member, sorted within the party by share toward end A. Each column is a bill. Blank: no counted vote.'), h('div', { class: 'scroll' }, svg)];
}

// ---- 4. Fingerprint wall ----
let wallSort: 'party' | 'raised' | 'dir' | 'far' = 'party', wallDir = 0;
/** How far a member sits from their own party's median in their chamber: the mean gap over directions with enough votes. */
function farFromParty(m: LabMember): number {
  return mean(L.directions.map((_, d) => { const v = share(m, d); return usable[d] && v != null ? Math.abs(v - partyMedian(m, d)) : null; }).filter((v): v is number => v != null));
}
function viewWall(): HTMLElement {
  const far = new Map(L.members.map(m => [m, wallSort === 'far' ? farFromParty(m) : 0]));
  const by: Record<typeof wallSort, (a: LabMember, b: LabMember) => number> = {
    party: (a, b) => a.body.localeCompare(b.body) || a.party.localeCompare(b.party) || a.name.localeCompare(b.name),
    raised: (a, b) => (b.raised || 0) - (a.raised || 0),
    dir: (a, b) => (share(b, wallDir) ?? -1) - (share(a, wallDir) ?? -1),
    far: (a, b) => far.get(b)! - far.get(a)!,
  };
  const list = L.members.map((m, i) => ({ m, i })).filter(o => inBody(o.m)).sort((a, b) => by[wallSort](a.m, b.m));
  const glyph = (m: LabMember): SVGElement => s('svg', { viewBox: '0 0 128 40', class: 'glyph', 'aria-hidden': 'true' },
    s('line', { x1: 0, x2: 128, y1: 20, y2: 20, class: 'mid' }),
    m.dirs.some(([a, b]) => a + b) ? null : s('text', { x: 0, y: 14, class: 'note' }, 'no counted votes'),
    L.directions.map((x, d) => {
      const v = share(m, d), xx = d * 8 + 1;
      if (v == null) return s('circle', { cx: xx + 3, cy: 20, r: 1, class: 'shadow' });
      const len = Math.max(1, Math.abs(v - 0.5) * 38);
      return s('rect', { x: xx, y: v >= 0.5 ? 20 - len : 20, width: 6, height: len, class: (v >= 0.5 ? 'ca' : 'cb') + (usable[d] ? '' : ' thin') + (wallSort === 'dir' && d === wallDir ? ' on' : ''),
        tip: x.name + '\n' + pct(Math.max(v, 1 - v)) + ' toward "' + (v >= 0.5 ? x.side_1 : x.side_2) + '" (' + (m.dirs[d][0] + m.dirs[d][1]) + ' votes)' });
    }));
  const cards = list.map(o => h('button', { type: 'button', class: 'card' + (o.i === S.member ? ' sel' : ''), 'data-k': 'c' + o.i, 'data-name': o.m.name.toLowerCase(), onclick: () => pickMember(o.i) },
    photo(o.m), h('span', { class: 'who' }, o.m.name), h('span', { class: 'small' }, o.m.party + ' · ' + o.m.body + ' ', h('span', { class: 'data' }, o.m.district),
      wallSort === 'far' ? [' · ', h('span', { class: 'data' }, Math.round(100 * far.get(o.m)!) + ' pts')] : o.m.raised == null ? null : [' · ', h('span', { class: 'data' }, usdK(o.m.raised))]),
    glyph(o.m)));
  return h('div', { class: 'panes' },
    h('div', { class: 'rail', 'data-keep': 'rail' }, chamberSeg(),
      h('label', { class: 'field' }, h('span', { class: 'label' }, 'Find a member'),
        h('input', { type: 'search', 'data-k': 'find', oninput: (e: Event) => { const q = (e.target as HTMLInputElement).value.trim().toLowerCase(); for (const c of cards) c.hidden = !c.dataset.name!.includes(q); } })),
      h('div', { class: 'field' }, h('span', { class: 'label' }, 'Order'), ([['party', 'Chamber, party, name'], ['raised', 'Money raised'], ['far', 'Distance from own party'], ['dir', 'One direction']] as [typeof wallSort, string][]).map(([v, text]) =>
        h('label', { class: 'check' }, h('input', { type: 'radio', name: 'order', checked: wallSort === v, 'data-k': 'o' + v, onchange: () => { wallSort = v; render(); } }), ' ' + text)),
        wallSort === 'far' ? h('p', { class: 'small' }, 'Points: the average gap between the member and the median of their party in their chamber, over directions with enough votes.') : null),
      h('div', { class: 'field' }, h('span', { class: 'label' }, 'The bars, left to right'),
        h('ol', { class: 'legend' }, L.directions.map((x, d) => h('li', null,
          h('button', { type: 'button', class: 'link' + (wallSort === 'dir' && wallDir === d ? ' on' : ''), 'data-k': 'd' + d, tip: 'Up: ' + x.side_1 + '\nDown: ' + x.side_2 + '\nPick to order the wall by this direction',
            onclick: () => { wallSort = 'dir'; wallDir = d; render(); } }, x.name + (usable[d] ? '' : ' (few votes)'))))))),
    h('div', { class: 'main', 'data-keep': 'wall' },
      h('p', { class: 'small key' }, h('span', { class: 'chip end-a' }, 'up'), ' toward a direction\'s first side, ', h('span', { class: 'chip end-b' }, 'down'), ' toward its second. Bar length: how far from an even split. Faint bars rest on few votes.' +
        (wallSort === 'dir' ? ' Ordered by "' + L.directions[wallDir].side_1 + '", largest share first.' : '')),
      h('div', { class: 'wall' }, cards)),
    sidePanel([h('h2', null, 'Pick a member'),
      h('p', null, 'Scan for the cards that look unlike their neighbours, then open one. Order by distance from own party to bring those to the top.'), voteSource()]));
}

// ---- 5. Crossing ----
let crossMode: 'diff' | 'raw' = 'diff', crossCell: [number, number] | null = null, crossSort: number | null = null;
function viewCross(): HTMLElement {
  const cols = L.directions.map((_, d) => d).filter(d => usable[d]);
  const base = new Map(cols.map(d => [d, mean(shares(d, inBody))]));
  // Recipients' share toward side 1, weighted by the amount each received; null with fewer than three recipients.
  const weighted = (to: [number, number][], d: number): number | null => {
    const got = to.map(([mi, v]) => [share(L.members[mi], d), v]).filter((e): e is [number, number] => e[0] != null);
    return got.length < 3 ? null : got.reduce((a, [sh, v]) => a + sh * v, 0) / got.reduce((a, e) => a + e[1], 0);
  };
  let rows = fundersInView().slice(0, 30).map(o => ({ ...o, cells: new Map(cols.map(d => [d, weighted(o.to, d)])) }));
  if (S.funder != null && !rows.some(r => r.i === S.funder)) { const o = fundersInView().find(r => r.i === S.funder); if (o) rows.push({ ...o, cells: new Map(cols.map(d => [d, weighted(o.to, d)])) }); }
  if (crossSort != null) rows = rows.sort((a, b) => (b.cells.get(crossSort!) ?? -1) - (a.cells.get(crossSort!) ?? -1));
  const table = h('table', { class: 'cross' },
    h('thead', null, h('tr', null, h('th', { scope: 'col' }, h('button', { type: 'button', class: 'link', onclick: () => { crossSort = null; render(); } }, 'Funder, largest first')),
      cols.map(d => h('th', { scope: 'col', class: 'dir', 'aria-sort': crossSort === d ? 'descending' : null },
        h('button', { type: 'button', class: 'link', 'data-k': 'cs' + d, tip: L.directions[d].name + '\nFirst side: ' + L.directions[d].side_1 + '\nSecond side: ' + L.directions[d].side_2 + '\nAll members: ' + pct(base.get(d)!) + ' toward the first side\nPick to order by this column',
          onclick: () => { crossSort = d; render(); } }, L.directions[d].name))))),
    h('tbody', null, rows.map(r => h('tr', { class: r.i === S.funder ? 'sel' : null },
      h('th', { scope: 'row' }, h('button', { type: 'button', class: 'link', 'data-k': 'cf' + r.i, onclick: () => { crossCell = null; pickFunder(r.i); } }, trunc(r.f.name, 38)), ' ', h('span', { class: 'data small' }, usdK(r.total))),
      cols.map(d => {
        const v = r.cells.get(d)!;
        if (v == null) return h('td', { class: 'none', tip: 'Fewer than three members with counted votes' }, '');
        const t = clamp((v - (crossMode === 'diff' ? base.get(d)! : 0.5)) / 0.25, -1, 1), sel = crossCell?.[0] === r.i && crossCell[1] === d;
        return h('td', { class: 'data' + (sel ? ' sel' : ''), style: `background:color-mix(in oklab, var(${t >= 0 ? '--end-a' : '--end-b'}) ${Math.round(Math.abs(t) * 58)}%, var(--surface))` },
          h('button', { type: 'button', 'data-k': 'cc' + r.i + '-' + d, onclick: () => { crossCell = [r.i, d]; set({ funder: r.i, focus: 'funder' }); },
            tip: r.f.name + '\n' + L.directions[d].name + '\nMembers it gave to: ' + pct(v) + ' toward "' + L.directions[d].side_1 + '", weighted by amount\nAll members: ' + pct(base.get(d)!) },
          crossMode === 'diff' ? (v >= base.get(d)! ? '+' : '−') + Math.abs(Math.round(100 * (v - base.get(d)!))) : Math.round(100 * v)));
      })))));
  return h('div', { class: 'panes' },
    h('div', { class: 'rail', 'data-keep': 'rail' }, chamberSeg(), kindChecks(),
      seg('Number in each cell', [['diff', 'Gap from all members'], ['raw', 'Share']], crossMode, v => { crossMode = v; render(); }),
      h('p', { class: 'small' }, crossMode === 'diff' ? 'Points above or below the share for all members in view.' : 'Percent of counted votes toward the column\'s first side.'),
      h('p', { class: 'small key' }, h('span', { class: 'chip end-a' }, '+'), ' more toward the column\'s first side. ', h('span', { class: 'chip end-b' }, '−'), ' more toward its second side.'),
      h('p', { class: 'small' }, 'A match between money and votes is a correlation. Most of what shows here follows from which party a funder gives to.'),
      h('p', { class: 'small' }, L.directions.filter((_, d) => !usable[d]).map(x => x.name).join(', ') + ': left out, too few votes.')),
    h('div', { class: 'main', 'data-keep': 'cross' }, h('div', { class: 'scroll' }, table)),
    crossCell && L.funders[crossCell[0]] ? crossPanel(crossCell[0], crossCell[1], base.get(crossCell[1]) ?? 0.5) : sidePanel([h('h2', null, 'Pick a cell'),
      h('p', null, 'A row is a funder. A column is a direction. The cell says how the members that funder gave to voted, counting each member in proportion to the money.'),
      moneySource(), voteSource()], true));
}

function crossPanel(fi: number, d: number, base: number): HTMLElement {
  const f = L.funders[fi], x = L.directions[d], W = 300, H = 230, pad = 38;
  const got = f.to.filter(([mi, v]) => inBody(L.members[mi]) && v >= minGift).map(([mi, v]) => ({ mi, m: L.members[mi], v, sh: share(L.members[mi], d) })).filter((o): o is { mi: number; m: LabMember; v: number; sh: number } => o.sh != null);
  const max = Math.max(1, ...got.map(o => o.v)), px = (v: number): number => pad + (W - pad - 10) * Math.sqrt(v / max), py = (v: number): number => 10 + (H - pad - 10) * (1 - v);
  const w = got.reduce((a, o) => a + o.sh * o.v, 0) / (got.reduce((a, o) => a + o.v, 0) || 1);
  return h('aside', { class: 'side', 'data-keep': 'side' }, closeButton(() => { crossCell = null; render(); }),
    h('h2', null, f.name), h('p', { class: 'small' }, x.name),
    h('p', null, 'The ' + got.length + ' members it gave to voted toward "' + x.side_1 + '" on ', h('span', { class: 'data' }, pct(w)), ' of counted votes, weighted by amount. All members in view: ', h('span', { class: 'data' }, pct(base)), '.'),
    s('svg', { viewBox: `0 0 ${W} ${H}`, class: 'scatter', role: 'group', 'aria-label': 'Amount received against share of votes' },
      [0, 0.5, 1].map(v => [s('line', { x1: pad, x2: W - 10, y1: py(v), y2: py(v), class: 'cube' }), s('text', { x: pad - 6, y: py(v) + 4, 'text-anchor': 'end', class: 'note' }, pct(v))]),
      s('line', { x1: pad, x2: W - 10, y1: py(base), y2: py(base), class: 'stem' }),
      s('text', { x: W - 10, y: py(base) - 4, 'text-anchor': 'end', class: 'note' }, 'all members'),
      [0, max / 4, max].map(v => s('text', { x: px(v), y: H - 16, 'text-anchor': v === max ? 'end' : 'middle', class: 'note' }, usdK(Math.round(v)))),
      s('text', { x: W - 10, y: H - 2, 'text-anchor': 'end', class: 'note' }, 'amount received'),
      got.map(o => mark(o.m, px(o.v), py(o.sh), 4.5, { class: 'pt' + (o.mi === S.member ? ' sel' : ''), ...press(() => set({ member: o.mi })), tip: who(o.m) + '\n' + usd(o.v) + ' received\n' + pct(o.sh) + ' toward "' + x.side_1 + '"' }))),
    h('p', { class: 'small' }, 'Up: ' + x.side_1 + '. Down: ' + x.side_2 + '. Each mark is one member.'), shapeKey(),
    h('h3', null, 'Largest amounts'),
    h('ul', { class: 'bars' }, got.slice(0, 10).map(o => h('li', null, h('span', null, who(o.m)), h('span', { class: 'data' }, usdK(o.v) + ' · ' + pct(o.sh))))),
    moneySource(), voteSource());
}

// ---- shell ----
const VIEWS: Record<string, () => HTMLElement> = { web: viewWeb, space: viewSpace, atlas: viewAtlas, wall: viewWall, cross: viewCross };
const go = (design: string): void => { if (VIEWS[design]) set({ design }); };
document.getElementById('designs')!.append(...DESIGNS.map(([id, name], i) =>
  h('button', { type: 'button', 'data-design': id, title: 'Key ' + (i + 1), onclick: () => go(id) }, name)));
addEventListener('keydown', e => {
  const typing = /^(INPUT|SELECT|TEXTAREA)$/.test((e.target as HTMLElement).tagName);
  if (!typing && !e.metaKey && !e.ctrlKey && !e.altKey && DESIGNS[Number(e.key) - 1]) go(DESIGNS[Number(e.key) - 1][0]);
});
addEventListener('hashchange', () => { const d = location.hash.slice(1); if (d !== S.design) go(d); });
const json = <X>(name: string): Promise<X> => fetch('/data/' + name + '.json').then(r => { if (!r.ok) throw new Error(name); return r.json(); });
Promise.all([json<Lab>('lab'), json<Topics>('topics'), json<Meta>('meta')]).then(([lab, topics, meta]) => {
  L = lab; T = topics; META = meta;
  usable = L.directions.map((_, d) => median(L.members.map(m => m.dirs[d][0] + m.dirs[d][1])) >= ENOUGH);
  if (VIEWS[location.hash.slice(1)]) S.design = location.hash.slice(1);
  render();
}, () => stage.replaceChildren(h('p', { class: 'main' }, 'The lab data is missing. Run python3 -I app/build_lab.py, then reload.')));
