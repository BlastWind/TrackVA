// The people-first site (static/v2.html): faces, plain sentences, and the record one click behind each of them.
// Data: static/data/v2.json and v2/member/<id>.json (app/build_v2.py), plus the topic, money and funder files the
// first site already uses. Wording stays neutral: what was voted, what was given, never why.
import { h, s, flat, type Kid } from './dom.js';

type Body = 'House' | 'Senate';
type Cell = 'A' | 'B' | 'y' | 'n' | '-' | '';
type Split = Record<string, [number, number]>;
interface Dir { id: string; name: string; side_1: string; side_2: string }
interface Member { id: string; body: Body; party: string; district: string; name: string; photo: string | null; dirs: [number, number][];
  raised: number | null; kinds: [number, number, number] | null; top: [string, string, number][]; compared: number; breaks: number }
type FunderRow = [id: string, name: string, kind: string, total: number, members: number, toD: number];
interface Site { directions: Dir[]; members: Member[]; funders: FunderRow[]; period: { from: string; to: string } }
interface TopicCard { id: string; question: string; end_a: string; end_b: string; subject_ids: string[]; parent_id: string | null; bills: Record<string, number>; contested: Record<string, number> }
interface Topics { subjects: { id: string; name: string }[]; topics: TopicCard[] }
interface Tally { yeas: number; nays: number; contested: boolean; by_party: Split; date: string; lis_url: string }
interface Bill { id: string; number: string; title: string; lis_url: string; end: string; reason: string; outcome: string | null; via: { id: string; question: string } | null; votes: Partial<Record<Body, Tally>> }
interface TopicPage { topic: TopicCard; subjects: { id: string; name: string }[]; parent: { id: string; question: string } | null; children: { id: string; question: string }[]; bills: Bill[];
  chambers: Record<Body, { bills: string[]; members: { id: string; cells: Cell[] }[] }> }
interface Break { number: string; lis_url: string; roll_url: string; date: string; vote: 'Y' | 'N'; by_party: Split; yeas: number; nays: number; topic: string; reason: string }
interface MemberVotes { breaks: Break[]; topics: [id: string, a: number, b: number][] }
interface Money { total_raised: number; contributions: number; committees: { name: string }[]; top_funders: { id: string; name: string; kind: string; total: number; gifts: number }[] }
interface FunderPage { id: string; name: string; kind: string; status: string; spellings: string[]; gave_to: { member_id: string; total: number; gifts: number; first_date: string; last_date: string }[] }
interface Meta { session: string; retrieved: string; source_name: string; source_url: string }
interface Pin { delegate: { id: string; name: string }; senator: { id: string; name: string } }
type View = { title: string; body: Kid };

// ---- words and numbers ----
const usd = (n: number): string => '$' + Math.round(n).toLocaleString('en-US');
const usdK = (n: number): string => n >= 1e6 ? '$' + (n / 1e6).toFixed(n >= 1e7 ? 0 : 1) + 'M' : n >= 1e3 ? '$' + Math.round(n / 1e3) + 'k' : '$' + Math.round(n);
const pct = (x: number): string => Math.round(100 * x) + '%';
const times = (n: number): string => n === 1 ? 'once' : n === 2 ? 'twice' : n.toLocaleString('en-US') + ' times';
const plural = (n: number, one: string, many = one + 's'): string => n.toLocaleString('en-US') + ' ' + (n === 1 ? one : many);
const cap = (t: string): string => t.charAt(0).toUpperCase() + t.slice(1);
const median = (v: number[]): number => { const a = [...v].sort((x, y) => x - y); return a.length ? (a[(a.length - 1) >> 1] + a[a.length >> 1]) / 2 : 0; };
const PARTY: Record<string, string> = { D: 'Democrat', R: 'Republican', I: 'Independent' };
const partyWord = (p: string): string => PARTY[p] || p;
const KIND_WORDS = ['people', 'businesses and groups', 'political committees'];
const ROLE: Record<Body, string> = { House: 'Delegate', Senate: 'Senator' };
const ENOUGH = 10; // a direction is shown only when the median member has this many counted votes on it

/** Circles packed around the largest: radii come in largest first; none overlap. */
function pack(radii: number[]): { x: number; y: number; r: number }[] {
  const out: { x: number; y: number; r: number }[] = [];
  for (const r of radii) {
    // ponytail: walks a spiral until the circle fits, O(n²) checks; fine for the few hundred members a funder can reach
    for (let t = 0; ; t += 0.3) {
      const x = 0.5 * t * Math.cos(t), y = 0.5 * t * Math.sin(t);
      if (out.every(o => Math.hypot(o.x - x, o.y - y) >= o.r + r + 2)) { out.push({ x, y, r }); break; }
    }
  }
  return out;
}
{ const p = pack([30, 20, 20, 10, 10, 10, 5]);
  console.assert(p.every((a, i) => p.every((b, j) => i === j || Math.hypot(a.x - b.x, a.y - b.y) >= a.r + b.r)), 'pack overlaps'); }

/** Seats of a half-circle chamber, left to right: [x, y] in 0..1 of a box twice as wide as tall. */
function hemicycle(n: number, rows: number): [number, number][] {
  const radii = Array.from({ length: rows }, (_, j) => 0.42 + 0.58 * j / (rows - 1)), sum = radii.reduce((a, b) => a + b, 0);
  const counts = radii.map(r => Math.round(n * r / sum));
  counts[rows - 1] += n - counts.reduce((a, b) => a + b, 0);
  return radii.flatMap((r, j) => Array.from({ length: counts[j] }, (_, k) => Math.PI * (1 - (k + 0.5) / counts[j])).map(t => [t, r] as [number, number]))
    .sort((a, b) => b[0] - a[0] || a[1] - b[1]).map(([t, r]) => [0.5 + 0.47 * r * Math.cos(t), 0.96 - 0.9 * r * Math.sin(t)]);
}
console.assert(hemicycle(100, 5).length === 100 && hemicycle(40, 3).length === 40, 'hemicycle seats');

// ---- data ----
let SITE: Site, TOPICS: Topics, META: Meta;
let byId = new Map<string, Member>(), topicById = new Map<string, TopicCard>(), usable: boolean[] = [];
let bills: [number: string, title: string, topic: string][] | null = null;
const cache = new Map<string, Promise<unknown>>();
function get<X>(path: string): Promise<X> {
  if (!cache.has(path)) cache.set(path, fetch('/data/' + path + '.json').then(r => { if (!r.ok) throw new Error(path); return r.json(); }));
  return cache.get(path) as Promise<X>;
}
const share = (m: Member, d: number): number | null => { const [a, b] = m.dirs[d]; return a + b ? a / (a + b) : null; };
const shares = (d: number, keep: (m: Member) => boolean): number[] => SITE.members.filter(keep).map(m => share(m, d)).filter((v): v is number => v != null);
const readPin = (): Pin | null => { try { const p = JSON.parse(localStorage.getItem('trackva-pin') || 'null'); return p?.delegate?.id && p?.senator?.id ? p : null; } catch { return null; } };

// ---- small pieces ----
const link = (href: string, ...kids: Kid[]): HTMLElement => h('a', { href }, kids);
const memberHref = (m: { id: string }): string => '#/member/' + encodeURIComponent(m.id);
const topicHref = (id: string): string => '#/topic/' + encodeURIComponent(id);
const funderHref = (id: string): string => '#/funder/' + encodeURIComponent(id);
const title = (m: Member): string => (m.body === 'House' ? 'Del. ' : 'Sen. ') + m.name;
const initials = (m: Member): string => m.name.replace(/"[^"]*"/g, '').split(/\s+/).filter(w => /^[A-Z]/.test(w) && w.length > 2).map(w => w[0]).slice(0, 2).join('');
/** A member's face in a ring of their party's colour. The party letter is always in the text beside or under it. */
function face(m: Member, opts: { link?: boolean; note?: string } = {}): HTMLElement {
  const label = title(m) + ' (' + m.party + ')' + (opts.note ? ', ' + opts.note : '');
  const inner = m.photo ? h('img', { src: '/data/photos/' + m.photo, alt: '', loading: 'lazy' }) : h('span', { 'aria-hidden': 'true' }, initials(m));
  return opts.link === false ? h('span', { class: 'face p' + m.party, role: 'img', 'aria-label': label }, inner)
    : h('a', { class: 'face p' + m.party, href: memberHref(m), title: label, 'aria-label': label }, inner);
}
const who = (m: Member): HTMLElement => h('a', { class: 'who', href: memberHref(m) }, face(m, { link: false }),
  h('span', null, h('b', null, m.name), h('small', null, partyWord(m.party) + ' · ' + m.body + ' ' + m.district)));
/** Money split by party as one bar: Democrats from the left, Republicans from the right. */
function partyBar(toD: number, total: number): HTMLElement {
  const d = total ? toD / total : 0;
  return h('span', { class: 'pbar', role: 'img', 'aria-label': pct(d) + ' to Democrats, ' + pct(1 - d) + ' to Republicans' },
    h('i', { class: 'pD', style: 'flex:' + Math.max(d, 0.001) }), h('i', { class: 'pR', style: 'flex:' + Math.max(1 - d, 0.001) }));
}
/** A roll call as one bar: yes votes solid from the left, no votes hollow on the right, each coloured by party. */
function tallyBar(t: Tally, label: string): HTMLElement {
  const parts = Object.entries(t.by_party).sort();
  return h('a', { class: 'tally', href: t.lis_url, title: 'Roll call on LIS' },
    h('span', { class: 'tnum' }, label + ' ' + t.yeas + '–' + t.nays),
    h('span', { class: 'tbar', role: 'img', 'aria-label': parts.map(([p, [y, n]]) => partyWord(p) + 's ' + y + ' yes, ' + n + ' no').join('; ') },
      parts.map(([p, [y]]) => y ? h('i', { class: 'yes p' + p, style: 'flex:' + y }) : null), h('i', { class: 'gap' }),
      parts.map(([p, [, n]]) => n ? h('i', { class: 'no p' + p, style: 'flex:' + n }) : null)));
}
const bar = (value: number, max: number): HTMLElement => h('span', { class: 'bar' }, h('i', { style: 'width:' + (100 * value / (max || 1)).toFixed(1) + '%' }));
const sourceVotes = (): HTMLElement => h('p', { class: 'source' }, 'Votes: final passage roll calls, ' + META.session + ', from the ', link(META.source_url, META.source_name), ', retrieved ' + META.retrieved + '.');
const sourceMoney = (): HTMLElement => h('p', { class: 'source' }, 'Money: itemised contributions reported to the ', link('https://apps.elections.virginia.gov/SBE_CSV/CF/', 'Virginia Department of Elections'),
  ', ' + SITE.period.from + ' to ' + SITE.period.to + '. Donor names were matched by rule and have not been checked by a person.');
function tabs(base: string, current: string, names: [string, string][]): HTMLElement {
  return h('nav', { class: 'tabs', 'aria-label': 'Views' }, names.map(([id, text]) => h('a', { href: base + (id ? '/' + id : ''), 'aria-current': id === current ? 'page' : null }, text)));
}
/** A text box that hides the rows that do not contain what was typed. */
function filterBox(label: string, rows: () => HTMLElement[], after?: () => void): HTMLElement {
  return h('label', { class: 'filter' }, h('span', null, label), h('input', { type: 'search', oninput: (e: Event) => {
    const q = (e.target as HTMLInputElement).value.trim().toLowerCase().split(/\s+/);
    for (const r of rows()) r.hidden = !q.every(w => (r.dataset.text || r.textContent || '').toLowerCase().includes(w));
    after?.();
  } }));
}
/** The first few of a list, with one button to show the rest. */
function fold(items: HTMLElement[], first: number, noun: string): Kid {
  if (items.length <= first) return items;
  items.slice(first).forEach(i => { i.hidden = true; });
  const more = h('button', { type: 'button', class: 'more', onclick: () => { items.forEach(i => { i.hidden = false; }); more.remove(); } }, 'Show all ' + items.length + ' ' + noun);
  return [items, more];
}

// ---- home ----
function chamber(body: Body, rows: number): HTMLElement {
  const members = SITE.members.filter(m => m.body === body).sort((a, b) => a.party.localeCompare(b.party) || Number(a.district) - Number(b.district));
  const seats = hemicycle(members.length, rows), counts = ['D', 'R'].map(p => members.filter(m => m.party === p).length);
  return h('figure', { class: 'chamber' },
    h('figcaption', null, h('h2', null, body === 'House' ? 'House of Delegates' : 'Senate'),
      h('p', null, h('span', { class: 'key pD' }), counts[0] + ' Democrats ', h('span', { class: 'key pR' }), counts[1] + ' Republicans')),
    h('div', { class: 'seats seats-' + body }, members.map((m, i) => { const f = face(m); f.style.cssText = `left:${(100 * seats[i][0]).toFixed(2)}%;top:${(100 * seats[i][1]).toFixed(2)}%`; return f; })));
}
function home(): View {
  const pin = readPin(), mine = pin ? [byId.get(pin.delegate.id), byId.get(pin.senator.id)].filter((m): m is Member => !!m) : [];
  const split = [...TOPICS.topics].map(t => ({ t, c: Object.values(t.contested).reduce((a, b) => a + b, 0), n: Object.values(t.bills).reduce((a, b) => a + b, 0) })).sort((a, b) => b.c - a.c).slice(0, 7);
  const top = SITE.funders.slice(0, 7), raised = SITE.members.reduce((a, m) => a + (m.raised || 0), 0);
  const tries: [string, string][] = [['Dominion Energy', 'a donor'], ['HB 19', 'a bill'], ['data centers', 'a topic'], ['1000 Bank St, Richmond', 'an address']];
  return { title: 'TrackVA', body: [
    h('section', { class: 'hero' },
      h('h1', { tabindex: -1 }, 'How Virginia\'s legislators voted, and who funded them.'),
      h('p', null, 'The ' + META.session + ': ' + SITE.members.length + ' members, ' + TOPICS.topics.length + ' questions they voted on, and ' + usdK(raised) + ' in campaign money. All from public records.'),
      h('p', { class: 'tries' }, 'Search for ', tries.map(([q, what], i) => [i ? ', ' : '', h('button', { type: 'button', class: 'try', onclick: () => fillSearch(q) }, q), ' (' + what + ')']), '.')),
    mine.length ? h('section', null, h('h2', null, 'Your legislators'), h('div', { class: 'cards' }, mine.map(memberCard)),
      h('p', null, h('button', { type: 'button', class: 'more', onclick: () => { localStorage.removeItem('trackva-pin'); route(); } }, 'Forget them'))) : null,
    h('section', { class: 'chambers' }, chamber('House', 5), chamber('Senate', 3),
      h('p', { class: 'source' }, 'Grouped by party, not by seat. Pick a face to see that member. Photos: each chamber\'s own member list.')),
    h('section', { class: 'two' },
      h('div', null, h('h2', null, 'Where they split most'),
        h('ol', { class: 'rows' }, split.map(({ t, c, n }) => h('li', null, link(topicHref(t.id), t.question), h('small', null, c + ' of ' + plural(n, 'bill') + ' split the chamber')))),
        h('p', null, link('#/topics', 'All ' + TOPICS.topics.length + ' topics'))),
      h('div', null, h('h2', null, 'Who gave the most'),
        h('ol', { class: 'rows' }, top.map(f => h('li', null, h('span', { class: 'line' }, link(funderHref(f[0]), f[1]), h('span', { class: 'num' }, usdK(f[3]))),
          partyBar(f[5], f[3]), h('small', null, 'to ' + plural(f[4], 'member') + ', ' + pct(f[5] / f[3]) + ' of it to Democrats')))),
        h('p', null, link('#/money', 'All ' + SITE.funders.length.toLocaleString('en-US') + ' funders')))),
    sourceVotes(), sourceMoney()] };
}
function memberCard(m: Member): HTMLElement {
  return h('a', { class: 'card', href: memberHref(m), 'data-text': m.name + ' ' + m.district + ' ' + partyWord(m.party) + ' ' + m.body },
    face(m, { link: false }), h('b', null, m.name), h('small', null, partyWord(m.party) + ' · ' + m.body + ' ' + m.district),
    h('small', { class: 'num' }, m.raised == null ? 'no money matched' : usdK(m.raised) + ' raised', m.compared ? ' · with party ' + pct(1 - m.breaks / m.compared) : ''));
}

// ---- member ----
async function member(id: string, tab: string): Promise<View> {
  const m = byId.get(id);
  if (!m) throw new Error('No member with that id.');
  const pin = readPin(), mine = pin && (pin.delegate.id === id || pin.senator.id === id);
  const head = h('header', { class: 'scope' }, face(m, { link: false }),
    h('div', null, h('h1', { tabindex: -1 }, m.name),
      h('p', null, ROLE[m.body] + ' for district ' + m.district + ' · ' + partyWord(m.party) + (mine ? ' · your ' + ROLE[m.body].toLowerCase() : ''))),
    h('dl', { class: 'facts' },
      h('div', null, h('dt', null, 'Raised'), h('dd', null, m.raised == null ? 'Not found' : usd(m.raised)), h('small', null, m.raised == null ? 'no campaign committee matched' : 'since ' + SITE.period.from.slice(0, 4))),
      h('div', null, h('dt', null, 'Voted with most ' + partyWord(m.party) + 's'), h('dd', null, m.compared ? pct(1 - m.breaks / m.compared) : 'No votes'),
        h('small', null, m.compared ? 'broke ' + times(m.breaks) + ' in ' + plural(m.compared, 'vote') : 'none on record this session')),
      h('div', null, h('dt', null, 'Largest funder'), h('dd', { class: 'text' }, m.top[0] ? link(funderHref(m.top[0][0]), m.top[0][1]) : 'None found'), h('small', null, m.top[0] ? usd(m.top[0][2]) : ''))));
  const body = tab === 'money' ? await memberMoney(m) : await memberVotes(m);
  return { title: m.name, body: [head, tabs(memberHref(m), tab, [['', 'Votes'], ['money', 'Money']]), body] };
}

async function memberVotes(m: Member): Promise<Kid> {
  const d = await get<MemberVotes>('v2/member/' + m.id), own = partyWord(m.party) + 's';
  // The loneliest votes first: the fewer of their own party voted the same way, the higher.
  const mateCount = (b: Break): number => (b.by_party[m.party] || [0, 0])[b.vote === 'Y' ? 0 : 1];
  const breaks = [...d.breaks].sort((a, b) => mateCount(a) - mateCount(b)).map(b => {
    const [y, n] = b.by_party[m.party], t = topicById.get(b.topic);
    return h('li', null,
      h('p', null, h('b', null, 'Voted ' + (b.vote === 'Y' ? 'yes' : 'no') + ' on ', link(b.lis_url, b.number)), ' ', b.reason),
      h('small', null, 'Most ' + own + ' voted ' + (b.vote === 'Y' ? 'no' : 'yes') + ' (' + y + '–' + n + '). ', t ? ['Topic: ', link(topicHref(t.id), t.question), '.'] : null),
      tallyBar({ ...b, contested: true, lis_url: b.roll_url }, m.body));
  });
  const leanings = SITE.directions.map((x, i) => ({ x, i, v: share(m, i), n: m.dirs[i][0] + m.dirs[i][1] })).filter(o => usable[o.i] && o.v != null).map(o => {
    const v = o.v!, meds = ['D', 'R'].map(p => median(shares(o.i, k => k.body === m.body && k.party === p)));
    return h('li', null, h('span', { class: 'line' }, h('b', null, cap(v >= 0.5 ? o.x.side_1 : o.x.side_2)), h('span', { class: 'num' }, pct(Math.max(v, 1 - v)) + ' of ' + o.n + ' votes')),
      h('span', { class: 'track', role: 'img', 'aria-label': pct(v) + ' toward ' + o.x.side_1 + '. Median Democrat ' + pct(meds[0]) + ', median Republican ' + pct(meds[1]) },
        h('i', { class: 'tick pD', style: 'left:' + 100 * meds[0] + '%' }), h('i', { class: 'tick pR', style: 'left:' + 100 * meds[1] + '%' }), h('i', { class: 'at', style: 'left:' + 100 * v + '%' })),
      h('span', { class: 'poles' }, h('small', null, o.x.side_2), h('small', null, o.x.side_1)));
  });
  const topicRows = d.topics.map(([id, a, b]) => ({ t: topicById.get(id), a, b })).filter(o => o.t).sort((x, y) => y.a + y.b - x.a - x.b).map(({ t, a, b }) =>
    h('li', null, link(topicHref(t!.id), t!.question),
      h('small', null, plural(Math.max(a, b), 'vote') + ' toward: ' + (a >= b ? t!.end_a : t!.end_b) + (Math.min(a, b) ? '. ' + plural(Math.min(a, b), 'vote') + ' the other way.' : '.'))));
  const shownTopics = fold(topicRows, 8, 'topics');
  return [
    h('section', null, h('h2', null, m.breaks ? 'Broke with most ' + own + ' ' + times(m.breaks) : 'Never broke with most ' + own),
      h('p', { class: 'lede' }, m.compared ? 'Out of ' + plural(m.compared, 'final vote') + ' where most of the party voted one way.' + (m.breaks ? ' The loneliest votes come first.' : '') : 'No final votes on record this session.'),
      h('ul', { class: 'rows breaks' }, fold(breaks, 5, 'votes'))),
    leanings.length ? h('section', null, h('h2', null, 'Which way they lean'),
      h('p', { class: 'lede' }, 'Each line gathers votes from many topics that push the same way. The dot is ' + m.name.split(' ')[0] + '. The ticks are the median ',
        h('span', { class: 'key pD' }), 'Democrat and ', h('span', { class: 'key pR' }), 'Republican in the ' + m.body + '.'),
      h('ul', { class: 'rows leanings' }, leanings)) : null,
    topicRows.length ? h('section', null, h('h2', null, 'By topic'), filterBox('Find a topic', () => topicRows),
      h('ul', { class: 'rows' }, shownTopics)) : null,
    sourceVotes(), h('p', { class: 'source' }, 'Topic wording and the tags behind "which way they lean" were agreed by two AI raters and have not been checked by a person.')];
}

async function memberMoney(m: Member): Promise<Kid> {
  if (m.raised == null) return h('section', null, h('p', { class: 'lede' }, 'We could not match a campaign committee to this member, so there is no money to show. That is a gap in our matching, not a finding.'));
  const d = await get<Money>('money/' + m.id), max = d.top_funders[0]?.total || 1;
  return [
    h('section', null, h('h2', null, usd(d.total_raised) + ' from ' + plural(d.contributions, 'contribution')),
      h('div', { class: 'kinds' }, m.kinds!.map((k, i) => h('div', { style: 'flex:' + Math.max(k, d.total_raised * 0.08) }, h('i', { class: 'k' + i }), h('b', null, pct(k / d.total_raised)), h('small', null, KIND_WORDS[i])))),
      h('p', { class: 'source' }, 'Counted: money given to ' + d.committees.map(c => c.name).join(' and ') + '.')),
    h('section', null, h('h2', null, 'Largest funders'),
      h('ol', { class: 'rows' }, d.top_funders.map(f => h('li', null, h('span', { class: 'line' }, link(funderHref(f.id), f.name), h('span', { class: 'num' }, usd(f.total))),
        bar(f.total, max), h('small', null, f.kind + ' · ' + plural(f.gifts, 'gift'))))),
    ), sourceMoney()];
}

// ---- funder ----
async function funder(id: string): Promise<View> {
  const f = await get<FunderPage>('funder/' + id);
  const to = f.gave_to.map(g => ({ m: byId.get(g.member_id), ...g })).filter((g): g is typeof g & { m: Member } => !!g.m).sort((a, b) => b.total - a.total);
  const total = to.reduce((a, g) => a + g.total, 0), toD = to.filter(g => g.m.party === 'D').reduce((a, g) => a + g.total, 0), max = to[0]?.total || 1;
  const circles = pack(to.map(g => Math.max(11, 62 * Math.sqrt(g.total / max))));
  const x0 = Math.min(...circles.map(c => c.x - c.r)), x1 = Math.max(...circles.map(c => c.x + c.r)), y0 = Math.min(...circles.map(c => c.y - c.r)), y1 = Math.max(...circles.map(c => c.y + c.r));
  const bubbles = h('div', { class: 'bubbles', style: `aspect-ratio:${(x1 - x0).toFixed(0)}/${(y1 - y0).toFixed(0)};max-width:${Math.min(900, (x1 - x0) * 1.5).toFixed(0)}px` }, to.map((g, i) => {
    const c = circles[i], el = face(g.m, { note: usd(g.total) });
    el.style.cssText = `left:${(100 * (c.x - c.r - x0) / (x1 - x0)).toFixed(2)}%;top:${(100 * (c.y - c.r - y0) / (y1 - y0)).toFixed(2)}%;width:${(200 * c.r / (x1 - x0)).toFixed(2)}%`;
    if (c.r > 34) el.append(h('span', { class: 'tag' }, usdK(g.total)));
    return el;
  }));
  // How the members it gave to voted, each counted in proportion to the money; shown only with three or more of them.
  const gaps = to.length < 3 ? [] : SITE.directions.map((x, i) => {
    const got = to.map(g => [share(g.m, i), g.total]).filter((e): e is [number, number] => e[0] != null);
    const all = shares(i, () => true), base = all.reduce((a, b) => a + b, 0) / (all.length || 1);
    return { x, base, v: got.length < 3 || !usable[i] ? null : got.reduce((a, [sh, v]) => a + sh * v, 0) / got.reduce((a, e) => a + e[1], 0) };
  }).filter((o): o is { x: Dir; base: number; v: number } => o.v != null).sort((a, b) => Math.abs(b.v - b.base) - Math.abs(a.v - a.base));
  const list = to.map(g => h('li', null, h('span', { class: 'line' }, who(g.m), h('span', { class: 'num' }, usd(g.total))), bar(g.total, max),
    h('small', null, plural(g.gifts, 'gift') + ', ' + (g.first_date === g.last_date ? g.first_date : g.first_date + ' to ' + g.last_date))));
  return { title: f.name, body: [
    h('header', { class: 'scope' },
      h('div', null, h('h1', { tabindex: -1 }, f.name), h('p', null, cap(f.kind) + (f.spellings.length > 1 ? ' · filed under ' + f.spellings.length + ' spellings' : ''))),
      h('dl', { class: 'facts' },
        h('div', null, h('dt', null, 'Gave'), h('dd', null, usd(total)), h('small', null, 'since ' + SITE.period.from.slice(0, 4))),
        h('div', null, h('dt', null, 'To'), h('dd', null, plural(to.length, 'member')), h('small', null, 'of ' + SITE.members.length + ' in the 2026 session')),
        h('div', null, h('dt', null, 'Party split'), h('dd', null, pct(toD / (total || 1)) + ' D · ' + pct(1 - toD / (total || 1)) + ' R'), partyBar(toD, total)))),
    to.length ? h('section', null, h('h2', null, 'Who it funded'), h('p', { class: 'lede' }, 'Each face is a member. The bigger the face, the more money.'), bubbles) : h('p', { class: 'lede' }, 'No gifts to members of the 2026 session.'),
    gaps.length ? h('section', null, h('h2', null, 'How the members it funded voted'),
      h('p', { class: 'lede' }, 'The dot is the members it funded, counted by dollar. The ring is all ' + SITE.members.length + ' members. A gap is a match, not a cause: most of it follows from which party the money went to.'),
      h('ul', { class: 'rows leanings' }, gaps.map(o => h('li', null,
        h('span', { class: 'line' }, h('b', null, cap(o.v >= 0.5 ? o.x.side_1 : o.x.side_2)), h('span', { class: 'num' }, pct(Math.max(o.v, 1 - o.v)) + ' · everyone ' + pct(o.v >= 0.5 ? o.base : 1 - o.base))),
        h('span', { class: 'track', role: 'img', 'aria-label': 'Funded members ' + pct(o.v) + ' toward ' + o.x.side_1 + ', all members ' + pct(o.base) },
          h('i', { class: 'ring', style: 'left:' + 100 * o.base + '%' }), h('i', { class: 'at', style: 'left:' + 100 * o.v + '%' })),
        h('span', { class: 'poles' }, h('small', null, o.x.side_2), h('small', null, o.x.side_1)))))) : null,
    to.length ? h('section', null, h('h2', null, 'Every gift'), h('ol', { class: 'rows' }, fold(list, 8, 'members'))) : null,
    sourceMoney(), gaps.length ? sourceVotes() : null] };
}

// ---- topic ----
let topicBody: Body = 'House';
async function topic(id: string, billNumber: string): Promise<View> {
  const d = await get<TopicPage>('topic/' + id), t = d.topic;
  const view = h('div', null);
  const draw = (): void => {
    const ch = d.chambers[topicBody];
    const placed = ch.members.map(r => {
      const a = r.cells.filter(c => c === 'A').length, n = a + r.cells.filter(c => c === 'B').length;
      return { m: byId.get(r.id), a, n };
    }).filter((o): o is { m: Member; a: number; n: number } => !!o.m && o.n > 0);
    const bins: typeof placed[] = Array.from({ length: 10 }, () => []);
    for (const o of placed) bins[Math.min(9, Math.floor((1 - o.a / o.n) * 10))].push(o);
    view.replaceChildren(...flat([
      h('div', { class: 'seg', role: 'group', 'aria-label': 'Chamber' }, (['House', 'Senate'] as Body[]).map(b =>
        h('button', { type: 'button', 'aria-pressed': String(b === topicBody), onclick: () => { topicBody = b; draw(); } }, b))),
      placed.length ? h('div', { class: 'spectrum', role: 'group', 'aria-label': 'Members from always A on the left to always B on the right' },
        bins.map(bin => h('div', null, bin.sort((x, y) => x.m.party.localeCompare(y.m.party) || x.m.name.localeCompare(y.m.name)).map(o =>
          face(o.m, { note: o.a + ' of ' + o.n + ' votes toward A' })))))
        : h('p', { class: 'lede' }, 'No ' + topicBody + ' member has a counted vote on this topic.'),
      placed.length ? h('div', { class: 'poles wide' }, h('small', null, 'Always voted toward A'), h('small', null, 'Split'), h('small', null, 'Always voted toward B')) : null,
      placed.length ? h('p', { class: 'source' }, plural(placed.length, 'member') + ' placed by the share of their votes that moved toward each end, over ' + plural(ch.bills.length, 'bill') + ' with a final vote in the ' + topicBody + '.') : null]));
  };
  draw();
  const billRows = d.bills.map(b => h('li', { id: 'bill-' + b.number.replace(' ', ''), class: b.number === billNumber ? 'hit' : null },
    h('p', null, h('span', { class: 'chip e' + b.end }, b.end === 'mixed' ? 'A and B' : 'Toward ' + b.end), ' ', h('b', null, link(b.lis_url, b.number)), ' ', b.reason),
    h('small', null, b.title, b.outcome ? ' · ' + cap(b.outcome) : '', b.via ? [' · from the narrower topic ', link(topicHref(b.via.id), b.via.question)] : null),
    h('span', { class: 'tallies' }, (['House', 'Senate'] as Body[]).map(body => b.votes[body] ? tallyBar(b.votes[body]!, body) : null))));
  return { title: t.question, body: [
    h('header', { class: 'scope' }, h('div', null, h('h1', { tabindex: -1 }, t.question),
      h('p', null, d.subjects.map(x => x.name).join(' · '), d.parent ? [' · part of ', link(topicHref(d.parent.id), d.parent.question)] : null))),
    h('div', { class: 'ends' },
      h('div', null, h('span', { class: 'chip eA' }, 'A'), h('p', null, cap(t.end_a))),
      h('div', null, h('span', { class: 'chip eB' }, 'B'), h('p', null, cap(t.end_b)))),
    h('section', null, h('h2', null, 'Where each member stands'), view),
    h('section', null, h('h2', null, plural(d.bills.length, 'bill')), h('ul', { class: 'rows bills' }, billRows.length > 12 && !billNumber ? fold(billRows, 10, 'bills') : billRows)),
    d.children.length ? h('section', null, h('h2', null, 'Narrower topics'), h('ul', { class: 'rows' }, d.children.map(c => h('li', null, link(topicHref(c.id), c.question))))) : null,
    sourceVotes(), h('p', { class: 'source' }, 'The question, its two ends and which end each bill moves toward are drafts, agreed by two AI raters and not checked by a person. A and B are only labels.')] };
}

// ---- lists ----
function topics(): View {
  const sum = (r: Record<string, number>): number => Object.values(r).reduce((a, b) => a + b, 0);
  const groups = TOPICS.subjects.map(sub => {
    const rows = TOPICS.topics.filter(t => t.subject_ids.includes(sub.id)).sort((a, b) => sum(b.bills) - sum(a.bills)).map(t =>
      h('li', null, link(topicHref(t.id), t.question), h('small', null, plural(sum(t.bills), 'bill') + (sum(t.contested) ? ', ' + sum(t.contested) + ' split the chamber' : ''))));
    return { rows, el: h('details', { open: true }, h('summary', null, sub.name, h('small', null, ' ' + rows.length)), h('ul', { class: 'rows' }, rows)) };
  });
  return { title: 'Topics', body: [
    h('header', { class: 'scope' }, h('div', null, h('h1', { tabindex: -1 }, 'Topics'), h('p', null, TOPICS.topics.length + ' questions the ' + META.session + ' voted on, grouped by subject. Each has two ends a bill can move toward.'))),
    filterBox('Find a topic', () => groups.flatMap(g => g.rows), () => { for (const g of groups) g.el.hidden = g.rows.every(r => r.hidden); }),
    groups.map(g => g.el)] };
}

let memberSort = 'name', memberBody: 'All' | Body = 'All';
function members(): View {
  const order: Record<string, (a: Member, b: Member) => number> = {
    name: (a, b) => a.name.split(' ').pop()!.localeCompare(b.name.split(' ').pop()!),
    raised: (a, b) => (b.raised || 0) - (a.raised || 0),
    breaks: (a, b) => b.breaks / (b.compared || 1) - a.breaks / (a.compared || 1),
  };
  const cards = SITE.members.filter(m => memberBody === 'All' || m.body === memberBody).sort(order[memberSort]).map(memberCard);
  return { title: 'Members', body: [
    h('header', { class: 'scope' }, h('div', null, h('h1', { tabindex: -1 }, 'Members'), h('p', null, 'Everyone who sat in the ' + META.session + '.'))),
    h('div', { class: 'controls' },
      h('div', { class: 'seg', role: 'group', 'aria-label': 'Chamber' }, (['All', 'House', 'Senate'] as const).map(b =>
        h('button', { type: 'button', 'aria-pressed': String(b === memberBody), onclick: () => { memberBody = b; route(); } }, b === 'All' ? 'Both chambers' : b))),
      h('label', { class: 'filter' }, h('span', null, 'Order by'), h('select', { onchange: (e: Event) => { memberSort = (e.target as HTMLSelectElement).value; route(); } },
        ([['name', 'Last name'], ['raised', 'Most money raised'], ['breaks', 'Broke with party most often']] as const).map(([v, text]) => h('option', { value: v, selected: v === memberSort }, text)))),
      filterBox('Find a member', () => cards)),
    h('div', { class: 'cards' }, cards)] };
}

function money(): View {
  const max = SITE.funders[0][3];
  const rows = SITE.funders.map(f => h('li', { 'data-text': f[1] + ' ' + f[2] }, h('span', { class: 'line' }, link(funderHref(f[0]), f[1]), h('span', { class: 'num' }, usd(f[3]))),
    bar(f[3], max), partyBar(f[5], f[3]), h('small', null, f[2] + ' · to ' + plural(f[4], 'member') + ', ' + pct(f[5] / f[3]) + ' to Democrats')));
  const shown = fold(rows, 40, 'funders');
  return { title: 'Money', body: [
    h('header', { class: 'scope' }, h('div', null, h('h1', { tabindex: -1 }, 'Money'),
      h('p', null, SITE.funders.length.toLocaleString('en-US') + ' people, businesses and committees gave to members of the ' + META.session + ', largest first.'))),
    filterBox('Find a funder', () => rows, () => document.querySelector('.more')?.remove()),
    h('ol', { class: 'rows' }, shown), sourceMoney()] };
}

// ---- search ----
const box = document.getElementById('q') as HTMLInputElement, results = document.getElementById('results')!;
type Hit = { href?: string; run?: () => void; kind: string; text: string; sub?: string };
function find(q: string): Hit[] {
  const words = q.toLowerCase().split(/\s+/).filter(Boolean), has = (t: string): boolean => words.every(w => t.toLowerCase().includes(w));
  if (!words.length) return [];
  const number = q.toUpperCase().replace(/\s+/g, '').replace(/^([A-Z]+)(\d+)$/, '$1 $2');
  const hits: Hit[] = [];
  if (/^\d+\s+\S+.*\s\S+/.test(q.trim())) hits.push({ run: () => lookup(q), kind: 'Address', text: 'Find the legislators for ' + q.trim(), sub: 'Sent to the U.S. Census geocoder and Virginia\'s Who\'s My Legislator. Not saved.' });
  hits.push(...SITE.members.filter(m => has(m.name)).slice(0, 5).map(m => ({ href: memberHref(m), kind: ROLE[m.body], text: m.name, sub: partyWord(m.party) + ', district ' + m.district })));
  hits.push(...(bills || []).filter(b => b[0] === number).concat((bills || []).filter(b => b[0] !== number && words.length > 0 && has(b[1])).slice(0, 3)).slice(0, 4)
    .map(b => ({ href: topicHref(b[2]) + '/' + encodeURIComponent(b[0]), kind: 'Bill', text: b[0], sub: b[1] })));
  hits.push(...TOPICS.topics.filter(t => has(t.question)).slice(0, 4).map(t => ({ href: topicHref(t.id), kind: 'Topic', text: t.question })));
  hits.push(...SITE.funders.filter(f => has(f[1])).slice(0, 4).map(f => ({ href: funderHref(f[0]), kind: 'Funder', text: f[1], sub: usdK(f[3]) + ' to ' + plural(f[4], 'member') })));
  return hits;
}
function showResults(): void {
  const hits = find(box.value);
  results.hidden = !box.value.trim();
  results.replaceChildren(...flat(hits.length ? hits.map(x => h('li', null, h(x.href ? 'a' : 'button', { href: x.href, type: x.href ? null : 'button', onclick: () => { closeSearch(); x.run?.(); } },
    h('small', null, x.kind), h('span', null, h('b', null, x.text), x.sub ? h('small', null, x.sub) : null))))
    : h('li', { class: 'none' }, 'Nothing matches. Try a last name, a bill number like HB 19, a donor, or a street address with city.')));
}
function closeSearch(): void { results.hidden = true; box.value = ''; }
function fillSearch(q: string): void { box.value = q; box.focus(); showResults(); }
const said = document.getElementById('said')!;
async function lookup(address: string): Promise<void> {
  said.textContent = 'Looking up that address…';
  let out: { error?: string; delegate?: Pin['delegate']; senator?: Pin['senator'] };
  try { out = await (await fetch('/api/lookup', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ address }) })).json(); }
  catch { out = { error: 'The lookup service could not be reached. Search for your legislator by name instead.' }; }
  if (out.error || !out.delegate || !out.senator) { said.textContent = out.error || 'The lookup gave an answer we could not read. Search by name instead.'; return; }
  localStorage.setItem('trackva-pin', JSON.stringify({ delegate: out.delegate, senator: out.senator })); // the two members only; the address is never stored
  said.textContent = 'Found: ' + out.delegate.name + ' and ' + out.senator.name + '.';
  if (location.hash === '' || location.hash === '#/') route(); else location.hash = '#/';
}
box.addEventListener('input', showResults);
box.addEventListener('focus', () => { get<typeof bills>('v2-bills').then(b => { bills = b; }, () => {}); if (box.value.trim()) showResults(); });
document.getElementById('search')!.addEventListener('submit', e => { e.preventDefault(); results.querySelector<HTMLElement>('a, button')?.click(); });
document.getElementById('search')!.addEventListener('keydown', e => {
  const items = [...results.querySelectorAll<HTMLElement>('a, button')], i = items.indexOf(document.activeElement as HTMLElement);
  if (e.key === 'Escape') { closeSearch(); box.focus(); }
  else if (e.key === 'ArrowDown' && items.length) { e.preventDefault(); items[Math.min(i + 1, items.length - 1)].focus(); }
  else if (e.key === 'ArrowUp' && items.length) { e.preventDefault(); (i <= 0 ? box : items[i - 1]).focus(); }
});
document.addEventListener('click', e => { if (!(e.target as Element).closest('#search')) results.hidden = true; });

// ---- shell ----
const app = document.getElementById('app')!;
let turn = 0;
async function route(): Promise<void> {
  const mine = ++turn, [, name = '', arg = '', extra = ''] = location.hash.split('/').map(decodeURIComponent);
  for (const a of document.querySelectorAll<HTMLAnchorElement>('#nav a')) a.setAttribute('aria-current', String(a.getAttribute('href') === '#/' + name.replace(/^(member)$/, 'members').replace(/^topic$/, 'topics').replace(/^funder$/, 'money')));
  let view: View;
  try {
    view = name === 'member' ? await member(arg, extra) : name === 'funder' ? await funder(arg) : name === 'topic' ? await topic(arg, extra)
      : name === 'topics' ? topics() : name === 'members' ? members() : name === 'money' ? money() : home();
  } catch {
    view = { title: 'Not found', body: h('section', { class: 'hero' }, h('h1', { tabindex: -1 }, 'That page is not here.'), h('p', null, 'The link may be old. ', link('#/', 'Start from the front page'), ' or use the search above.')) };
  }
  if (mine !== turn) return; // a newer page was asked for while this one loaded
  results.hidden = true;
  app.replaceChildren(...flat(view.body));
  document.title = view.title === 'TrackVA' ? 'TrackVA: how Virginia\'s legislators voted and who funded them' : view.title + ' | TrackVA';
  const hit = app.querySelector<HTMLElement>('.hit');
  if (hit) hit.scrollIntoView({ block: 'center' }); else scrollTo(0, 0);
  app.querySelector<HTMLElement>('h1')?.focus({ preventScroll: true });
}
Promise.all([get<Site>('v2'), get<Topics>('topics'), get<Meta>('meta')]).then(([site, t, meta]) => {
  SITE = site; TOPICS = t; META = meta;
  byId = new Map(site.members.map(m => [m.id, m])); topicById = new Map(t.topics.map(x => [x.id, x]));
  usable = site.directions.map((_, d) => median(site.members.map(m => m.dirs[d][0] + m.dirs[d][1])) >= ENOUGH);
  addEventListener('hashchange', route);
  route();
}, () => app.replaceChildren(h('section', { class: 'hero' }, h('h1', null, 'The data has not been built yet.'), h('p', null, 'Run python3 -I app/build_v2.py, then reload this page.'))));
