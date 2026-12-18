'use strict';
// Every piece of data reaches the page through h(), which adds strings as text nodes. No innerHTML anywhere.
// The shapes below are the JSON files app/export_json.py writes into static/data/.
type BodyName = 'House' | 'Senate';
type End = 'A' | 'B' | 'mixed';
type Cell = 'A' | 'B' | 'y' | 'n' | '-' | ''; // counted toward an end; vote on a mixed bill; did not vote; no vote recorded
interface Topic { id: string; question: string; end_a: string; end_b: string }
interface TopicCard extends Topic { subject_id: string; bills: Record<End, number>; contested: Record<End, number> }
interface Tally { yeas: number; nays: number; contested: boolean; date: string; history_raw: string; lis_url: string }
interface Member { id: string; body: BodyName; party: string; district: string; name: string }
interface Bill { id: string; number: string; title: string; lis_url: string; end: End; centrality: 'main' | 'secondary'; reason: string; votes: Partial<Record<BodyName, Tally>> }
interface Chamber { bills: string[]; members: (Member & { cells: Cell[] })[] }
interface TopicPage { topic: Topic; bills: Bill[]; chambers: Record<BodyName, Chamber> }
interface MemberBill { number: string; lis_url: string; end: End; centrality: 'main' | 'secondary'; reason: string; vote: string; toward: 'A' | 'B' | null; tally: Tally }
interface MemberPage { member: Member; topics: (Topic & { bills: MemberBill[] })[] }
interface Meta { basis: string[]; source_url: string; source_name: string; session: string; retrieved: string }
interface Period { from: string; to: string }
interface TopFunder { id: string; name: string; kind: string; total: number; gifts: number; first_date: string; last_date: string }
interface Money { period: Period; basis: string; status: string; total_raised: number; contributions: number; source: string;
  by_kind: Record<string, { total: number; share: number }>; top_funders: TopFunder[]; committees: { name: string }[] }
interface Funder { id: string; name: string; kind: string; status: string; spellings: string[]; period: Period; total_given: number; source: string;
  gave_to: { member_id: string; name: string; total: number; gifts: number; first_date: string; last_date: string }[] }
interface Person { id: string; name: string }
interface Pin { delegate: Person; senator: Person }
type Kid = Node | string | null | false | undefined | Kid[];
type View = [title: string, body: Kid[]];
type Sort = 'name' | 'most' | 'least'; // most: largest share toward end A first

const el = (id: string): HTMLElement => document.getElementById(id)!;
const app = el('app');
const BODIES: BodyName[] = ['House', 'Senate'];
const BODY_TITLE: Record<BodyName, string> = { House: 'Del.', Senate: 'Sen.' };
const ROLE: Record<BodyName, string> = { House: 'your delegate', Senate: 'your senator' };
let pin = readPin();
let showAll = false; // uncontested bills in the matrix
let sort: Sort = 'name';

const flat = (kid: Kid): (Node | string)[] => (Array.isArray(kid) ? kid.flatMap(flat) : kid == null || kid === false ? [] : [kid]);

function h(tag: string, attrs: Record<string, unknown> | null, ...kids: Kid[]): HTMLElement {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v as EventListener);
    else if (k === 'checked') (e as HTMLInputElement).checked = true;
    else e.setAttribute(k, String(v));
  }
  e.append(...flat(kids));
  return e;
}

async function api<T>(path: string): Promise<T> {
  const r = await fetch('/data/' + path + '.json');
  if (!r.ok) throw new Error(r.status === 404 ? 'Not found.' : 'The local server returned an error.');
  return r.json();
}

function readPin(): Pin | null {
  try {
    const p = JSON.parse(localStorage.getItem('trackva-pin') ?? 'null');
    const ok = (m: any) => m && typeof m.id === 'string' && typeof m.name === 'string';
    return p && ok(p.delegate) && ok(p.senator) ? p : null;
  } catch (e) { return null; }
}
const pinned = (id: string) => !!pin && (pin.delegate.id === id || pin.senator.id === id);
const pinnedFirst = <T extends { id: string }>(members: T[]) => [...members.filter(m => pinned(m.id)), ...members.filter(m => !pinned(m.id))];
const memberHref = (id: string) => '#/member/' + encodeURIComponent(id);
const topicHref = (id: string) => '#/topic/' + encodeURIComponent(id);
const short = (s: string) => (s.length <= 48 ? s : s.slice(0, 48).replace(/\s+\S*$/, '') + '…');
const dollars = (n: number) => '$' + Math.round(n).toLocaleString('en-US');
const funderHref = (id: string) => '#/funder/' + encodeURIComponent(id);
const count = (n: number, word: string) => n + ' ' + word + (n === 1 ? '' : 's');

function memberLabel(m: Member): Kid {
  return [h('a', { href: memberHref(m.id) }, m.name), m.party ? ' (' + m.party + ')' : '',
    pinned(m.id) && h('span', { class: 'small' }, ' ', ROLE[m.body])];
}

function endChip(end: End): HTMLElement {
  if (end === 'A') return h('span', { class: 'chip end-a' }, 'A');
  if (end === 'B') return h('span', { class: 'chip end-b' }, 'B');
  return h('span', { class: 'chip none' }, 'mixed');
}

function endWords(topic: Topic, end: End): Kid {
  if (end === 'A') return [endChip('A'), topic.end_a];
  if (end === 'B') return [endChip('B'), topic.end_b];
  return [endChip(end), 'parts of the bill move toward each end; listed, not counted'];
}

function endsLegend(topic: Topic): HTMLElement {
  return h('dl', { class: 'ends' },
    h('dt', null, endChip('A')), h('dd', null, 'End A: ', topic.end_a),
    h('dt', null, endChip('B')), h('dd', null, 'End B: ', topic.end_b));
}

function tallyLink(t: Tally | undefined): Kid {
  if (!t) return h('span', { class: 'small' }, 'no final passage vote');
  return [h('a', { class: 'data', href: t.lis_url, title: t.history_raw + ' (' + t.date + ')' }, t.yeas + '-' + t.nays),
    t.contested ? '' : h('span', { class: 'small' }, ' uncontested')];
}

function summary(topic: Topic, a: number, n: number): string {
  return n ? 'toward A (' + short(topic.end_a) + '): ' + a + ' of ' + n : 'no counted votes';
}

// ---- views ----

async function topicsView(): Promise<View> {
  const { subjects, topics } = await api<{ subjects: { id: string; name: string }[]; topics: TopicCard[] }>('topics');
  const line = (t: TopicCard, end: End, words: string) => h('li', null, endChip(end), words, ' ',
    h('span', { class: 'small' }, count(t.bills[end], 'bill') + ', ' + t.contested[end] + ' with a contested floor vote'));
  return ['Topics', [
    h('p', null, 'Each topic is a neutral question with two named ends. Pick a topic to see its bills and how each member voted on them.'),
    subjects.map(s => {
      const mine = topics.filter(t => t.subject_id === s.id);
      return h('details', { class: 'card' }, h('summary', null, h('strong', null, s.name), ' ', h('span', { class: 'small' }, count(mine.length, 'topic'))),
        h('ul', { class: 'stack' }, mine.map(t => h('li', null,
          h('h2', null, h('a', { href: topicHref(t.id) }, t.question)),
          h('ul', null, line(t, 'A', t.end_a), line(t, 'B', t.end_b),
            t.bills.mixed ? line(t, 'mixed', 'parts move toward each end') : null)))));
    })]];
}

function matrix(topic: Topic, body: BodyName, chamber: Chamber, bills: Bill[], rerender: () => void): HTMLElement {
  const all = chamber.bills.map((id, i) => ({ bill: bills.find(b => b.id === id)!, i }));
  const cols = all.filter(c => showAll || c.bill.votes[body]!.contested);
  const hidden = all.length - cols.length;
  const rows = chamber.members.map(m => {
    const cells = cols.map(c => m.cells[c.i]);
    const a = cells.filter(c => c === 'A').length, n = a + cells.filter(c => c === 'B').length;
    return { m, cells, a, n, share: n ? a / n : -1 };
  });
  if (sort !== 'name') rows.sort((x, y) => (sort === 'most' ? y.share - x.share : (x.n ? x.share : 2) - (y.n ? y.share : 2)));
  const ordered = [...rows.filter(r => pinned(r.m.id)), ...rows.filter(r => !pinned(r.m.id))];
  const toggle = h('label', null, h('input', { type: 'checkbox', checked: showAll, onchange: (e: Event) => { showAll = (e.target as HTMLInputElement).checked; rerender(); } }),
    ' Show uncontested bills' + (showAll ? '' : ' (' + hidden + ' hidden)'));
  const cellText: Record<Cell, string> = { A: 'A', B: 'B', y: 'Y', n: 'N', '-': '–', '': '' };
  const cellSays: Record<Cell, string> = { A: 'voted toward end A', B: 'voted toward end B', y: 'voted yes on a mixed or side-provision bill, not counted',
    n: 'voted no on a mixed or side-provision bill, not counted', '-': 'did not vote', '': 'no vote recorded' };
  const cellClass: Partial<Record<Cell, string>> = { A: 'cell end-a', B: 'cell end-b' };
  const head = [h('h2', null, 'How ' + body + ' members voted on this topic'),
    h('p', { class: 'small' }, 'Final passage votes in the ' + body + '. A bill counts as contested when the smaller of yeas and nays is at least 10% of their sum. ' +
      'A = voted toward end A, B = voted toward end B, Y or N = vote on a bill that is mixed or touches this topic only in a side provision (not counted), – = did not vote.'),
    toggle];
  if (!all.length) return h('section', { class: 'stack' }, head[0], h('p', null, 'None of this topic\'s bills had a final passage vote in the ' + body + '.'));
  if (!cols.length) return h('section', { class: 'stack' }, head, h('p', null, 'No contested final passage votes in the ' + body + ' on this topic.'));
  const sortButton = (label: string, next: Sort) => h('button', { class: 'plain', type: 'button', onclick: () => { sort = next; rerender(); } }, label);
  return h('section', { class: 'stack' }, head,
    h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': body + ' votes on this topic' },
      h('table', { class: 'matrix' },
        h('caption', null, 'Rows are members, columns are bills. The last column says each row in words.'),
        h('thead', null, h('tr', null,
          h('th', { scope: 'col', 'aria-sort': sort === 'name' ? 'ascending' : null }, sortButton('Member', 'name')),
          cols.map(c => h('th', { scope: 'col', class: 'bill' },
            h('a', { class: 'data', href: c.bill.lis_url, title: c.bill.title }, c.bill.number), h('br', null), endChip(c.bill.end), c.bill.centrality === 'secondary' ? h('span', { class: 'small', title: 'side provision: not counted' }, '*') : null)),
          h('th', { scope: 'col', 'aria-sort': sort === 'most' ? 'descending' : sort === 'least' ? 'ascending' : null },
            sortButton('Share toward end A' + (sort === 'most' ? ' (largest first)' : sort === 'least' ? ' (smallest first)' : ''), sort === 'most' ? 'least' : 'most')))),
        h('tbody', null, ordered.map(r => h('tr', { class: pinned(r.m.id) ? 'pinned' : null },
          h('th', { scope: 'row' }, memberLabel(r.m)),
          r.cells.map((c, i) => h('td', { class: cellClass[c] || 'cell none', title: r.m.name + ', ' + cols[i].bill.number + ': ' + cellSays[c] },
            cellText[c])),
          h('td', { class: 'summary' }, summary(topic, r.a, r.n))))))));
}

async function topicView(id: string): Promise<View> {
  const d = await api<TopicPage>('topic/' + encodeURIComponent(id));
  const sections = h('div', { class: 'sections' });
  const draw = () => sections.replaceChildren(...BODIES.map(body => matrix(d.topic, body, d.chambers[body], d.bills, draw)));
  draw();
  return [d.topic.question, [
    endsLegend(d.topic),
    h('section', { class: 'stack' }, h('h2', null, 'Bills on this topic'),
      h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': 'Bills on this topic' }, h('table', null,
        h('caption', null, 'Tallies are yeas-nays on final passage and link to the roll call on LIS. Bill numbers link to the bill on LIS.'),
        h('thead', null, h('tr', null, ['Bill', 'Moves toward', 'Why', 'House', 'Senate'].map(t => h('th', { scope: 'col' }, t)))),
        h('tbody', null, d.bills.map(b => h('tr', null,
          h('th', { scope: 'row' }, h('a', { class: 'data', href: b.lis_url }, b.number), h('div', { class: 'small' }, b.title)),
          h('td', null, endWords(d.topic, b.end), b.centrality === 'secondary' ? h('div', { class: 'small' }, 'Side provision of this bill: listed, not counted.') : null),
          h('td', null, b.reason),
          h('td', null, tallyLink(b.votes.House)),
          h('td', null, tallyLink(b.votes.Senate)))))))),
    sections]];
}

const KIND_WORDS: Record<string, string> = { individuals: 'individuals', businesses_and_organisations: 'businesses and organisations', political_committees: 'political committees' };

function moneySection(m: Money | null): HTMLElement {
  if (!m) return h('section', { class: 'stack' }, h('h2', null, 'Campaign money received'), h('p', null, 'No candidate committee was matched to this member, so no contributions are shown.'));
  return h('section', { class: 'stack' }, h('h2', null, 'Campaign money received'),
    h('p', null, 'Received ', h('span', { class: 'data' }, dollars(m.total_raised)), ' in ', count(m.contributions, 'itemised contribution'), ', ' + m.period.from + ' to ' + m.period.to +
      ', through ' + m.committees.map(c => c.name).join(', ') + '. ',
      Object.entries(m.by_kind).map(([k, v]) => Math.round(v.share * 100) + '% from ' + (KIND_WORDS[k] || k)).join(', ') + '.'),
    h('p', { class: 'small' }, m.basis + ' Donor names are grouped by rule (' + m.status + '), so one funder may appear under more than one name. ',
      h('a', { href: m.source }, 'Source: Virginia Department of Elections bulk files'), '.'),
    h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': 'Largest funders' }, h('table', null,
      h('caption', null, 'The 25 funders that gave the most in this period.'),
      h('thead', null, h('tr', null, ['Funder', 'Kind', 'Total', 'Gifts', 'First and last gift'].map(x => h('th', { scope: 'col' }, x)))),
      h('tbody', null, m.top_funders.map(f => h('tr', null,
        h('th', { scope: 'row' }, h('a', { href: funderHref(f.id) }, f.name)),
        h('td', null, f.kind),
        h('td', { class: 'data' }, dollars(f.total)),
        h('td', { class: 'data' }, String(f.gifts)),
        h('td', { class: 'data' }, f.first_date + ' to ' + f.last_date)))))));
}

async function funderView(id: string): Promise<View> {
  const f = await api<Funder>('funder/' + encodeURIComponent(id));
  return [f.name, [
    h('p', null, 'Kind: ' + f.kind + '. Gave ', h('span', { class: 'data' }, dollars(f.total_given)), ' to the members below, ' + f.period.from + ' to ' + f.period.to + '.'),
    f.spellings.length > 1 ? h('p', null, 'Names in the filings treated as this funder: ' + f.spellings.join('; ') + '.') : null,
    h('p', { class: 'small' }, 'Grouping of names and the kind are ' + f.status + '. Itemised cash contributions to sitting members only. ',
      h('a', { href: f.source }, 'Source: Virginia Department of Elections bulk files'), '.'),
    h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': 'Members this funder gave to' }, h('table', null,
      h('thead', null, h('tr', null, ['Member', 'Total', 'Gifts', 'First and last gift'].map(x => h('th', { scope: 'col' }, x)))),
      h('tbody', null, f.gave_to.map(g => h('tr', { class: pinned(g.member_id) ? 'pinned' : null },
        h('th', { scope: 'row' }, h('a', { href: memberHref(g.member_id) }, g.name)),
        h('td', { class: 'data' }, dollars(g.total)),
        h('td', { class: 'data' }, String(g.gifts)),
        h('td', { class: 'data' }, g.first_date + ' to ' + g.last_date))))))]];
}

async function memberView(id: string): Promise<View> {
  const d = await api<MemberPage>('member/' + encodeURIComponent(id));
  const money = await api<Money>('money/' + encodeURIComponent(id)).catch(() => null);
  const m = d.member;
  const voteWords: Record<string, string> = { Y: 'Yes', N: 'No' };
  return [BODY_TITLE[m.body] + ' ' + m.name + (m.party ? ' (' + m.party + ')' : ''), [
    h('p', null, m.body === 'House' ? 'House of Delegates' : 'Senate of Virginia',
      m.district ? [', district ', h('span', { class: 'data' }, m.district)] : ', district not available',
      m.party ? '' : ', party not available', pinned(m.id) ? ' (' + ROLE[m.body] + ')' : ''),
    moneySection(money),
    h('h2', null, 'Votes by topic'),
    d.topics.length ? null : h('p', null, 'No final passage votes by this member on the listed topics.'),
    d.topics.map(t => {
      const a = t.bills.filter(b => b.toward === 'A').length, n = a + t.bills.filter(b => b.toward === 'B').length;
      return h('section', { class: 'stack' },
        h('h2', null, h('a', { href: topicHref(t.id) }, t.question)),
        endsLegend(t),
        h('p', null, 'Voted ', summary(t, a, n), '.'),
        h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': 'Votes on ' + t.question }, h('table', null,
          h('thead', null, h('tr', null, ['Bill', 'Bill moves toward', 'Vote', 'Vote moved toward', 'Tally'].map(x => h('th', { scope: 'col' }, x)))),
          h('tbody', null, t.bills.map(b => h('tr', null,
            h('th', { scope: 'row' }, h('a', { class: 'data', href: b.lis_url }, b.number)),
            h('td', null, endWords(t, b.end), h('div', { class: 'small' }, b.reason)),
            h('td', null, voteWords[b.vote] || 'did not vote'),
            h('td', null, b.toward ? endWords(t, b.toward) : !voteWords[b.vote] ? 'no position' : b.end === 'mixed' ? 'not counted (mixed bill)' : 'not counted (side provision of the bill)'),
            h('td', null, tallyLink(b.tally))))))));
    })]];
}

async function membersView(): Promise<View> {
  const members = await api<Member[]>('members');
  return ['Members', BODIES.map(body => h('section', { class: 'stack' },
    h('h2', null, body === 'House' ? 'House of Delegates' : 'Senate of Virginia'),
    h('ul', { class: 'members' }, pinnedFirst(members.filter(m => m.body === body)).map(m =>
      h('li', { class: pinned(m.id) ? 'pinned' : null }, memberLabel(m),
        m.district ? [' ', h('span', { class: 'data' }, 'district ' + m.district)] : null)))))];
}

// ---- shell ----

async function route(): Promise<void> {
  let title: string, body: Kid[];
  try {
    const [, view, arg = ''] = location.hash.split('/').map(decodeURIComponent);
    [title, body] = await (view === 'topic' ? topicView(arg) : view === 'member' ? memberView(arg) : view === 'funder' ? funderView(arg)
      : view === 'members' ? membersView() : topicsView());
  } catch (e) {
    [title, body] = ['Could not show this page', [h('p', null, e instanceof Error ? e.message : 'Unreadable address.'), h('p', null, h('a', { href: '#/' }, 'Back to topics'))]];
  }
  const h1 = h('h1', { tabindex: '-1' }, title);
  app.replaceChildren(h1, ...flat(body));
  document.title = title + ' | TrackVA';
  h1.focus();
}

function drawPin(message?: string): void {
  const kids: Kid[] = pin ? ['Your delegate: ', h('a', { href: memberHref(pin.delegate.id) }, pin.delegate.name),
    '. Your senator: ', h('a', { href: memberHref(pin.senator.id) }, pin.senator.name), '. ',
    h('button', { class: 'plain', type: 'button', onclick: () => { pin = null; localStorage.removeItem('trackva-pin'); drawPin(); route(); } }, 'Clear'), ' '] : [];
  el('pin').replaceChildren(...flat(kids), message || '');
}

el('find').addEventListener('submit', async e => {
  e.preventDefault();
  const input = el('address') as HTMLInputElement;
  drawPin('Looking up…');
  let out: { error?: string; delegate?: Person; senator?: Person };
  try {
    const r = await fetch('/api/lookup', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ address: input.value }) });
    out = await r.json();
  } catch (err) {
    out = { error: 'The local server could not be reached. You can pick your members from the members list instead.' };
  }
  if (out.error || !out.delegate || !out.senator) return drawPin(out.error || 'The local server gave an unreadable answer.');
  pin = { delegate: out.delegate, senator: out.senator }; // the members only: the address is never stored
  localStorage.setItem('trackva-pin', JSON.stringify(pin));
  input.value = '';
  drawPin();
  route();
});

api<Meta>('meta').then(meta => {
  el('draft').replaceChildren('Draft. Topics, their ends and the assignment of bills to them are drafts: ' + meta.basis.join('; ') + '.');
  el('footer').replaceChildren('Source: ', h('a', { href: meta.source_url }, meta.source_name),
    ' bulk data files, ' + meta.session + ', retrieved ' + meta.retrieved + '. Votes shown are final passage floor votes only.');
});
window.addEventListener('hashchange', route);
drawPin();
route();
