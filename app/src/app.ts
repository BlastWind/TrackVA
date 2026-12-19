'use strict';
// Every piece of data reaches the page through h(), which adds strings as text nodes. No innerHTML anywhere.
// The shapes below are the JSON files app/export_json.py writes into static/data/.
type BodyName = 'House' | 'Senate';
type End = 'A' | 'B' | 'mixed';
type Cell = 'A' | 'B' | 'y' | 'n' | '-' | ''; // counted toward an end; vote on a mixed bill; did not vote; no vote recorded
type Motion = 'report' | 'kill' | 'other'; // what a committee voted on; only report and kill have a direction
interface Topic { id: string; question: string; end_a: string; end_b: string }
// subject_ids: subjects are tags (a topic can sit under several); parent_id: the broader topic this one is a narrower case of.
interface TopicCard extends Topic { subject_ids: string[]; parent_id: string | null; bills: Record<End, number>; contested: Record<End, number> }
interface TopicLink { id: string; question: string }
type Division = 'near-unanimous' | 'party-line' | 'cross-party' | ''; // '' = cannot be said (a voter's party unknown)
interface Tally { yeas: number; nays: number; contested: boolean; division: Division; by_party: Record<string, [number, number]>; date: string; history_raw: string; lis_url: string }
interface Member { id: string; body: BodyName; party: string; district: string; name: string }
interface CommitteeVote { body: BodyName; stage: string; name: string; motion: Motion; failed?: boolean; yeas: number; nays: number; contested: boolean; division: Division; by_party: Record<string, [number, number]>; date: string; history_raw: string }
// via: the narrower topic the bill was placed on, when it reaches this topic through the topic tree (end already turned to this topic's ends).
interface Bill { id: string; number: string; title: string; lis_url: string; end: End; centrality: 'main' | 'secondary'; reason: string; via: TopicLink | null; votes: Partial<Record<BodyName, Tally>>; committee: CommitteeVote[];
  outcome: string | null; outcome_chamber: string | null; outcome_place: string | null; outcome_date: string | null; outcome_raw: string | null }
// cbills: bills with no final passage vote in the chamber and a committee vote with a direction; ccells are their cells.
interface Chamber { bills: string[]; cbills: string[]; members: (Member & { cells: Cell[]; ccells: Cell[] })[] }
// A direction cuts across subjects; end_a_side says which of its sides the topic's end A is on (1 or 2).
interface Direction { id: string; name: string; side_1: string; side_2: string }
interface TopicDirection extends Direction { end_a_side: 1 | 2; basis: string }
interface TopicPage { topic: Topic; subjects: { id: string; name: string }[]; parent: TopicLink | null; children: TopicLink[]; directions: TopicDirection[]; bills: Bill[]; chambers: Record<BodyName, Chamber> }
// The member's final passage votes (Yes or No, main placements) on bills reaching the direction, by the side each moved toward.
interface MemberDirection extends Direction { side_1_bills: string[]; side_2_bills: string[] }
interface PartyCount { members: number; side_1: number; side_2: number }
interface DirectionCard extends Direction { guidance: string; wording_basis: string; topics: (Topic & { end_a_side: 1 | 2; basis: string })[];
  parties: Partial<Record<BodyName, Record<string, PartyCount>>>; vote_test?: string }
interface MemberCommitteeVote { stage: string; name?: string; motion: Motion; vote: string; toward?: 'A' | 'B'; date: string; history_raw: string }
// vote, toward and tally are the final passage vote, absent when the member voted on the bill only in committee.
interface MemberBill { number: string; lis_url: string; end: End; centrality: 'main' | 'secondary'; reason: string; vote?: string; toward?: 'A' | 'B' | null; tally?: Tally; committee?: MemberCommitteeVote[] }
interface MemberPage { member: Member; topics: (Topic & { bills: MemberBill[] })[]; directions: MemberDirection[] }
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
let showAll = true; // uncontested bills in the matrix: shown by default (the user: compare all, filter later)
let withCommittee = true; // bills decided in committee in the matrix: shown by default (the user: compare all, filter later)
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
    partySplit(t.by_party)];
}

// How each party voted, Yes-No, from the members' own votes: the exact split, no cut-off (user, 2026-12-19).
const PARTY_SAYS: Record<string, string> = { D: 'Democrats', R: 'Republicans', I: 'Independents', '?': 'party not found' };

function partySplit(p: Record<string, [number, number]> | undefined): Kid {
  const keys = Object.keys(p || {}).sort((a, b) => 'DRI?'.indexOf(a) - 'DRI?'.indexOf(b));
  if (!p || !keys.length) return null;
  return h('span', { class: 'small', title: 'Yes-No by party, counted from the named votes' },
    ' (' + keys.map(k => PARTY_SAYS[k] + ' ' + p[k][0] + '-' + p[k][1]).join(', ') + ')');
}

const CHAMBER: Record<string, string> = { H: 'House', S: 'Senate' };

function outcomeLine(b: Bill): Kid {
  if (!b.outcome) return h('div', { class: 'small' }, 'Outcome not found by us');
  const where = [b.outcome_chamber ? CHAMBER[b.outcome_chamber] : '', b.outcome_place].filter(Boolean).join(', ');
  return h('div', { class: 'small', title: (b.outcome_raw || '') + ' (' + (b.outcome_date || '') + ')' },
    'Outcome: ' + b.outcome + (where ? ' (' + where + ')' : ''));
}

function committeeVotes(b: Bill): Kid {
  if (!b.committee.length) return h('span', { class: 'small' }, 'no committee vote with names');
  return b.committee.map(c => h('div', { title: c.history_raw + ' (' + c.date + ')' },
    c.name + ': ', h('span', { class: 'data' }, c.yeas + '-' + c.nays), ', ' + c.motion + (c.failed ? ' (failed)' : ''), partySplit(c.by_party)));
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
      const mine = topics.filter(t => t.subject_ids.includes(s.id));
      return h('details', { class: 'card' }, h('summary', null, h('strong', null, s.name), ' ', h('span', { class: 'small' }, count(mine.length, 'topic'))),
        h('ul', { class: 'stack' }, mine.map(t => h('li', null,
          h('h2', null, h('a', { href: topicHref(t.id) }, t.question)),
          h('ul', null, line(t, 'A', t.end_a), line(t, 'B', t.end_b),
            t.bills.mixed ? line(t, 'mixed', 'parts move toward each end') : null)))));
    })]];
}

function matrix(topic: Topic, body: BodyName, chamber: Chamber, bills: Bill[], rerender: () => void): HTMLElement {
  const floor = chamber.bills.map((id, i) => {
    const bill = bills.find(b => b.id === id)!;
    return { bill, i, contested: bill.votes[body]!.contested, committees: '' };
  });
  const decided = !withCommittee ? [] : chamber.cbills.map((id, i) => {
    const bill = bills.find(b => b.id === id)!;
    const votes = bill.committee.filter(c => c.body === body && c.motion !== 'other');
    return { bill, i, contested: votes.some(c => c.contested), committees: [...new Set(votes.map(c => c.name))].join('; ') };
  });
  const all = [...floor, ...decided];
  const cols = all.filter(c => showAll || c.contested);
  const hidden = all.length - cols.length;
  const rows = chamber.members.filter(m => withCommittee || m.cells.some(c => c !== '')).map(m => {
    const cells = cols.map(c => (c.committees ? m.ccells : m.cells)[c.i]);
    const a = cells.filter(c => c === 'A').length, n = a + cells.filter(c => c === 'B').length;
    return { m, cells, a, n, share: n ? a / n : -1 };
  });
  if (sort !== 'name') rows.sort((x, y) => (sort === 'most' ? y.share - x.share : (x.n ? x.share : 2) - (y.n ? y.share : 2)));
  const ordered = [...rows.filter(r => pinned(r.m.id)), ...rows.filter(r => !pinned(r.m.id))];
  const toggle = h('label', null, h('input', { type: 'checkbox', checked: showAll, onchange: (e: Event) => { showAll = (e.target as HTMLInputElement).checked; rerender(); } }),
    ' Show uncontested bills' + (showAll ? '' : ' (' + hidden + ' hidden)'));
  const committeeToggle = chamber.cbills.length ? h('label', null, h('input', { type: 'checkbox', checked: withCommittee, onchange: (e: Event) => { withCommittee = (e.target as HTMLInputElement).checked; rerender(); } }),
    ' Include committee votes (' + count(chamber.cbills.length, 'bill') + ' with a committee vote and no final passage vote in the ' + body + ')') : null;
  // The 2026 counts are from data/findings/legislation.md.
  const gaps = withCommittee && h('p', { class: 'small' }, 'The public record of committee votes is incomplete: Senate subcommittee votes are not recorded, ' +
    'and of the 441 House bills left in committee in 2026, 78 have no vote with names, so a bill or a member missing here may still have acted in committee.');
  const cellText: Record<Cell, string> = { A: 'A', B: 'B', y: 'Y', n: 'N', '-': '–', '': '' };
  const cellSays: Record<Cell, string> = { A: 'voted toward end A', B: 'voted toward end B', y: 'voted yes on a mixed or side-provision bill, not counted',
    n: 'voted no on a mixed or side-provision bill, not counted', '-': 'did not vote', '': 'no vote recorded' };
  const cellClass: Partial<Record<Cell, string>> = { A: 'cell end-a', B: 'cell end-b' };
  const head = [h('h2', null, 'How ' + body + ' members voted on this topic'),
    h('p', { class: 'small' }, 'Final passage votes in the ' + body + '. A bill counts as contested when the smaller of yeas and nays is at least 10% of their sum. ' +
      'A = voted toward end A, B = voted toward end B, Y or N = vote on a bill that is mixed or touches this topic only in a side provision (not counted), – = did not vote.' +
      (withCommittee ? ' Columns marked c are bills with no final passage vote in the ' + body + ' and a committee or subcommittee vote there: a Yes on a motion to report the bill counts as a Yes on the bill, ' +
        'a Yes on a motion to kill it (pass by indefinitely, table, strike, continue to a later year) counts as a No on the bill, and each member\'s last such vote is shown. Only members who voted in that committee have a cell.' : '')),
    toggle, committeeToggle];
  const votesSaid = withCommittee ? 'final passage or committee votes' : 'final passage votes';
  if (!all.length) return h('section', { class: 'stack' }, head[0], committeeToggle,
    h('p', null, 'None of this topic\'s bills had a final passage vote' + (withCommittee ? ' or a committee vote with a direction' : '') + ' in the ' + body + '.'), gaps);
  if (!cols.length) return h('section', { class: 'stack' }, head, h('p', null, 'No contested ' + votesSaid + ' in the ' + body + ' on this topic.'), gaps);
  const sortButton = (label: string, next: Sort) => h('button', { class: 'plain', type: 'button', onclick: () => { sort = next; rerender(); } }, label);
  return h('section', { class: 'stack' }, head,
    h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': body + ' votes on this topic' },
      h('table', { class: 'matrix' },
        h('caption', null, 'Rows are members, columns are bills. The last column says each row in words.'),
        h('thead', null, h('tr', null,
          h('th', { scope: 'col', 'aria-sort': sort === 'name' ? 'ascending' : null }, sortButton('Member', 'name')),
          cols.map(c => h('th', { scope: 'col', class: 'bill' },
            h('a', { class: 'data', href: c.bill.lis_url, title: c.bill.title }, c.bill.number), h('br', null), endChip(c.bill.end), c.bill.centrality === 'secondary' ? h('span', { class: 'small', title: 'side provision: not counted' }, '*') : null,
            c.committees ? h('span', { class: 'small', title: 'Committee vote, no final passage vote in the ' + body + ': ' + c.committees }, ' c') : null)),
          h('th', { scope: 'col', 'aria-sort': sort === 'most' ? 'descending' : sort === 'least' ? 'ascending' : null },
            sortButton('Share toward end A' + (sort === 'most' ? ' (largest first)' : sort === 'least' ? ' (smallest first)' : ''), sort === 'most' ? 'least' : 'most')))),
        h('tbody', null, ordered.map(r => h('tr', { class: pinned(r.m.id) ? 'pinned' : null },
          h('th', { scope: 'row' }, memberLabel(r.m)),
          r.cells.map((c, i) => h('td', { class: cellClass[c] || 'cell none', title: r.m.name + ', ' + cols[i].bill.number + ': ' + cellSays[c] + (cols[i].committees && c ? ', read from a committee vote' : '') },
            cellText[c])),
          h('td', { class: 'summary' }, summary(topic, r.a, r.n))))))),
    gaps);
}

async function topicView(id: string): Promise<View> {
  const d = await api<TopicPage>('topic/' + encodeURIComponent(id));
  const sections = h('div', { class: 'sections' });
  const draw = () => sections.replaceChildren(...BODIES.map(body => matrix(d.topic, body, d.chambers[body], d.bills, draw)));
  draw();
  const link = (t: TopicLink) => h('a', { href: topicHref(t.id) }, t.question);
  return [d.topic.question, [
    h('p', { class: 'small' }, 'Subjects: ' + d.subjects.map(s => s.name).join(', ') + '.'),
    d.parent ? h('p', { class: 'small' }, 'A narrower case of: ', link(d.parent), '.') : null,
    d.children.length ? h('div', { class: 'small' }, 'Narrower topics, whose bills are counted here too:',
      h('ul', null, d.children.map(c => h('li', null, link(c))))) : null,
    endsLegend(d.topic),
    d.directions.length ? h('div', { class: 'small' }, h('a', { href: '#/directions' }, 'Directions'), ' this topic runs along:',
      h('ul', null, d.directions.map(x => h('li', null, x.name + ': end A ' + (x.end_a_side === 1 ? x.side_1 : x.side_2) + ', end B ' +
        (x.end_a_side === 1 ? x.side_2 : x.side_1) + ' (' + x.basis + ').')))) : null,
    h('section', { class: 'stack' }, h('h2', null, 'Bills on this topic'),
      h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': 'Bills on this topic' }, h('table', null,
        h('caption', null, 'House and Senate tallies are yeas-nays on final passage and link to the roll call on LIS. The Committee column lists each committee and subcommittee roll call with names: ' +
          'yeas-nays and the motion voted on (report the bill, kill it, or other). Bill numbers link to the bill on LIS.'),
        h('thead', null, h('tr', null, ['Bill', 'Moves toward', 'Why', 'House', 'Senate', 'Committee'].map(t => h('th', { scope: 'col' }, t)))),
        h('tbody', null, d.bills.map(b => h('tr', null,
          h('th', { scope: 'row' }, h('a', { class: 'data', href: b.lis_url }, b.number), h('div', { class: 'small' }, b.title), outcomeLine(b)),
          h('td', null, endWords(d.topic, b.end), b.centrality === 'secondary' ? h('div', { class: 'small' }, 'Side provision of this bill: listed, not counted.') : null,
            b.via ? h('div', { class: 'small' }, 'Placed on the narrower topic ', link(b.via), '.') : null),
          h('td', null, b.reason),
          h('td', null, tallyLink(b.votes.House)),
          h('td', null, tallyLink(b.votes.Senate)),
          h('td', null, committeeVotes(b)))))))),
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
  const dirs = await api<{ directions: DirectionCard[] }>('directions').catch(() => ({ directions: [] }));
  const m = d.member;
  const voteWords: Record<string, string> = { Y: 'Yes', N: 'No' };
  return [BODY_TITLE[m.body] + ' ' + m.name + (m.party ? ' (' + m.party + ')' : ''), [
    h('p', null, m.body === 'House' ? 'House of Delegates' : 'Senate of Virginia',
      m.district ? [', district ', h('span', { class: 'data' }, m.district)] : ', district not available',
      m.party ? '' : ', party not available', pinned(m.id) ? ' (' + ROLE[m.body] + ')' : ''),
    moneySection(money),
    directionsSection(m, d.directions, dirs),
    h('h2', null, 'Votes by topic'),
    d.topics.length ? null : h('p', null, 'No final passage or committee votes by this member on the listed topics.'),
    d.topics.map(t => {
      const a = t.bills.filter(b => b.toward === 'A').length, n = a + t.bills.filter(b => b.toward === 'B').length;
      const notCounted = (b: MemberBill) => (b.end === 'mixed' ? 'not counted (mixed bill)' : 'not counted (side provision of the bill)');
      // One row for the final passage vote, then one for each committee vote; the bill's own cells are on its first row.
      const billRows = (b: MemberBill) => [
        b.vote === undefined ? null : [h('td', null, 'final passage'),
          h('td', null, voteWords[b.vote] || 'did not vote'),
          h('td', null, b.toward ? endWords(t, b.toward) : !voteWords[b.vote] ? 'no position' : notCounted(b)),
          h('td', null, tallyLink(b.tally))],
        ...(b.committee || []).map(c => [h('td', null, c.stage + (c.name ? ': ' + c.name : '')),
          h('td', null, voteWords[c.vote] ? voteWords[c.vote] + (c.motion === 'other' ? ' on another motion' : ' on a motion to ' + c.motion + ' the bill') : 'did not vote'),
          h('td', null, c.toward ? endWords(t, c.toward) : !voteWords[c.vote] ? 'no position' : c.motion === 'other' ? 'not counted (motion with no direction)' : notCounted(b)),
          h('td', null, c.history_raw, h('span', { class: 'small' }, ' ' + c.date))]),
      ].filter(Boolean).map((cells, i) => h('tr', null,
        h('th', { scope: 'row' }, h('a', { class: 'data', href: b.lis_url }, b.number)),
        h('td', null, i ? null : [endWords(t, b.end), h('div', { class: 'small' }, b.reason)]),
        cells));
      return h('section', { class: 'stack' },
        h('h2', null, h('a', { href: topicHref(t.id) }, t.question)),
        endsLegend(t),
        h('p', null, 'On final passage, voted ', summary(t, a, n), '. Committee votes are listed below and are not in this count.'),
        h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': 'Votes on ' + t.question }, h('table', null,
          h('thead', null, h('tr', null, ['Bill', 'Bill moves toward', 'Stage', 'Vote', 'Vote moved toward', 'Tally'].map(x => h('th', { scope: 'col' }, x)))),
          h('tbody', null, t.bills.map(billRows)))));
    })]];
}

const PARTY_NAME: Record<string, string> = { D: 'Democrats', R: 'Republicans', I: 'Independents', '?': 'Party not known' };
const DIRECTION_NOTE = 'A direction groups topics from different subjects that move the same way, such as adding or removing rules on businesses. ' +
  'Counted: final passage votes, Yes or No, on bills placed mainly on a topic tagged with the direction. ' +
  'A vote moves toward the side of the end the bill moves toward if Yes, and toward the other side if No.';

// "86% of 14,644 votes": the share of counted votes that moved toward side 1.
const share = (k: number, n: number): Kid => [h('span', { class: 'data' }, (n ? Math.round(100 * k / n) : 0) + '%'), ' of ', h('span', { class: 'data' }, n.toLocaleString('en-US')), n === 1 ? ' vote' : ' votes'];

function partyLine(c: Record<string, PartyCount> | undefined, x: Direction): Kid {
  if (!c) return null;
  return Object.entries(c).map(([p, n]) => h('li', null, (PARTY_NAME[p] || p) + ' (' + count(n.members, 'member') + '): ',
    share(n.side_1, n.side_1 + n.side_2), ' toward ' + x.side_1 + '.'));
}

function directionsSection(m: Member, mine: MemberDirection[], all: { directions: DirectionCard[] }): HTMLElement | null {
  if (!mine.length) return null;
  const card = (id: string) => all.directions.find(x => x.id === id);
  const bills = (side: string, ns: string[]) => ns.length ? h('details', { class: 'small' }, h('summary', null, 'Bills where the vote moved toward ' + side),
    h('p', { class: 'data' }, ns.join(', '))) : null;
  return h('section', { class: 'stack' }, h('h2', null, 'Votes by direction'),
    h('p', { class: 'small' }, DIRECTION_NOTE, ' ', h('a', { href: '#/directions' }, 'About directions'), '.'),
    mine.map(x => h('div', null, h('h3', null, x.name),
      h('p', null, share(x.side_1_bills.length, x.side_1_bills.length + x.side_2_bills.length), ' toward ' + x.side_1 + ' (',
        h('span', { class: 'data' }, String(x.side_1_bills.length)), ' toward ' + x.side_1 + ', ', h('span', { class: 'data' }, String(x.side_2_bills.length)), ' toward ' + x.side_2 + ').'),
      bills(x.side_1, x.side_1_bills), bills(x.side_2, x.side_2_bills),
      card(x.id) ? h('div', { class: 'small' }, 'For comparison, all votes counted the same way in the ' + m.body + ':',
        h('ul', null, partyLine(card(x.id)!.parties[m.body], x)), card(x.id)!.vote_test ? h('p', null, card(x.id)!.vote_test!) : null) : null)));
}

async function directionsView(): Promise<View> {
  const d = await api<{ directions: DirectionCard[] }>('directions');
  return ['Directions', [
    h('p', null, DIRECTION_NOTE),
    h('p', { class: 'small' }, 'Each topic was tagged with directions by two raters (one AI model, run twice, blind to each other) who saw only the topic and its two ends; ' +
      'a tag is shown only when both gave it the same way. No person has checked the tags.'),
    d.directions.map(x => h('section', { class: 'stack' }, h('h2', null, x.name),
      h('p', null, 'Side 1: ' + x.side_1 + '. Side 2: ' + x.side_2 + '. ', h('span', { class: 'small' }, x.guidance)),
      x.vote_test ? h('p', null, x.vote_test) : null,
      BODIES.map(body => x.parties[body] ? h('div', null, h('h3', null, body === 'House' ? 'House of Delegates' : 'Senate of Virginia'),
        h('ul', null, partyLine(x.parties[body], x))) : null),
      h('h3', null, count(x.topics.length, 'topic')),
      x.topics.length ? null : h('p', null, 'No topic was given this direction by both raters.'),
      h('ul', null, x.topics.map(t => h('li', null, h('a', { href: topicHref(t.id) }, t.question), ' End A: ' + (t.end_a_side === 1 ? x.side_1 : x.side_2) + '.'))))),
  ]];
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
      : view === 'members' ? membersView() : view === 'directions' ? directionsView() : topicsView());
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
    ' bulk data files, ' + meta.session + ', retrieved ' + meta.retrieved + '. Votes shown are final passage floor votes and committee and subcommittee roll calls with names.');
});
window.addEventListener('hashchange', route);
drawPin();
route();
