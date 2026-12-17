'use strict';
// Every piece of data reaches the page through h(), which adds strings as text nodes. No innerHTML anywhere.
const app = document.getElementById('app');
const BODY_TITLE = { House: 'Del.', Senate: 'Sen.' };
const ROLE = { House: 'your delegate', Senate: 'your senator' };
let pin = readPin();
let showAll = false; // uncontested bills in the matrix
let sort = 'name'; // name | most (largest share toward end A first) | least

function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'checked') e.checked = true;
    else e.setAttribute(k, v);
  }
  for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) e.append(kid);
  return e;
}

async function api(path) {
  const r = await fetch(path);
  if (!r.ok) throw new Error(r.status === 404 ? 'Not found.' : 'The local server returned an error.');
  return r.json();
}

function readPin() {
  try {
    const p = JSON.parse(localStorage.getItem('trackva-pin'));
    const ok = m => m && typeof m.id === 'string' && typeof m.name === 'string';
    return p && ok(p.delegate) && ok(p.senator) ? p : null;
  } catch (e) { return null; }
}
const pinned = id => !!pin && (pin.delegate.id === id || pin.senator.id === id);
const pinnedFirst = members => [...members.filter(m => pinned(m.id)), ...members.filter(m => !pinned(m.id))];
const memberHref = id => '#/member/' + encodeURIComponent(id);
const topicHref = id => '#/topic/' + encodeURIComponent(id);
const short = s => (s.length <= 48 ? s : s.slice(0, 48).replace(/\s+\S*$/, '') + '…');
const count = (n, word) => n + ' ' + word + (n === 1 ? '' : 's');

function memberLabel(m) {
  return [h('a', { href: memberHref(m.id) }, m.name), m.party ? ' (' + m.party + ')' : '',
    pinned(m.id) && h('span', { class: 'small' }, ' ', ROLE[m.body])];
}

function endChip(end) {
  if (end === 'A') return h('span', { class: 'chip end-a' }, 'A');
  if (end === 'B') return h('span', { class: 'chip end-b' }, 'B');
  return h('span', { class: 'chip none' }, 'mixed');
}

function endWords(topic, end) {
  if (end === 'A') return [endChip('A'), topic.end_a];
  if (end === 'B') return [endChip('B'), topic.end_b];
  return [endChip(end), 'parts of the bill move toward each end; listed, not counted'];
}

function endsLegend(topic) {
  return h('dl', { class: 'ends' },
    h('dt', null, endChip('A')), h('dd', null, 'End A: ', topic.end_a),
    h('dt', null, endChip('B')), h('dd', null, 'End B: ', topic.end_b));
}

function tallyLink(t) {
  if (!t) return h('span', { class: 'small' }, 'no final passage vote');
  return [h('a', { class: 'data', href: t.lis_url, title: t.history_raw + ' (' + t.date + ')' }, t.yeas + '-' + t.nays),
    t.contested ? '' : h('span', { class: 'small' }, ' uncontested')];
}

function summary(topic, a, n) {
  return n ? 'toward A (' + short(topic.end_a) + '): ' + a + ' of ' + n : 'no counted votes';
}

// ---- views ----

async function topicsView() {
  const topics = await api('/api/topics');
  const line = (t, end, words) => h('li', null, endChip(end), words, ' ',
    h('span', { class: 'small' }, count(t.bills[end], 'bill') + ', ' + t.contested[end] + ' with a contested floor vote'));
  return ['Topics', [
    h('p', null, 'Each topic is a neutral question with two named ends. Pick a topic to see its bills and how each member voted on them.'),
    h('ul', { class: 'stack' }, topics.map(t => h('li', { class: 'card' },
      h('h2', null, h('a', { href: topicHref(t.id) }, t.question)),
      h('ul', null, line(t, 'A', t.end_a), line(t, 'B', t.end_b),
        t.bills.mixed ? line(t, 'mixed', 'parts move toward each end') : null))))]];
}

function matrix(topic, body, chamber, bills, rerender) {
  const all = chamber.bills.map((id, i) => ({ bill: bills.find(b => b.id === id), i }));
  const cols = all.filter(c => showAll || c.bill.votes[body].contested);
  const hidden = all.length - cols.length;
  const rows = chamber.members.map(m => {
    const cells = cols.map(c => m.cells[c.i]);
    const a = cells.filter(c => c === 'A').length, n = a + cells.filter(c => c === 'B').length;
    return { m, cells, a, n, share: n ? a / n : -1 };
  });
  if (sort !== 'name') rows.sort((x, y) => (sort === 'most' ? y.share - x.share : (x.n ? x.share : 2) - (y.n ? y.share : 2)));
  const ordered = [...rows.filter(r => pinned(r.m.id)), ...rows.filter(r => !pinned(r.m.id))];
  const toggle = h('label', null, h('input', { type: 'checkbox', checked: showAll, onchange: e => { showAll = e.target.checked; rerender(); } }),
    ' Show uncontested bills' + (showAll ? '' : ' (' + hidden + ' hidden)'));
  const cellText = { A: 'A', B: 'B', y: 'Y', n: 'N', '-': '–', '': '' };
  const cellSays = { A: 'voted toward end A', B: 'voted toward end B', y: 'voted yes on a mixed bill, not counted',
    n: 'voted no on a mixed bill, not counted', '-': 'did not vote', '': 'no vote recorded' };
  const cellClass = { A: 'cell end-a', B: 'cell end-b' };
  const head = [h('h2', null, 'How ' + body + ' members voted on this topic'),
    h('p', { class: 'small' }, 'Final passage votes in the ' + body + '. A bill counts as contested when the smaller of yeas and nays is at least 10% of their sum. ' +
      'A = voted toward end A, B = voted toward end B, Y or N = vote on a mixed bill (not counted), – = did not vote.'),
    toggle];
  if (!all.length) return h('section', { class: 'stack' }, head[0], h('p', null, 'None of this topic\'s bills had a final passage vote in the ' + body + '.'));
  if (!cols.length) return h('section', { class: 'stack' }, head, h('p', null, 'No contested final passage votes in the ' + body + ' on this topic.'));
  const sortButton = (label, next) => h('button', { class: 'plain', type: 'button', onclick: () => { sort = next; rerender(); } }, label);
  return h('section', { class: 'stack' }, head,
    h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': body + ' votes on this topic' },
      h('table', { class: 'matrix' },
        h('caption', null, 'Rows are members, columns are bills. The last column says each row in words.'),
        h('thead', null, h('tr', null,
          h('th', { scope: 'col', 'aria-sort': sort === 'name' ? 'ascending' : null }, sortButton('Member', 'name')),
          cols.map(c => h('th', { scope: 'col', class: 'bill' },
            h('a', { class: 'data', href: c.bill.lis_url, title: c.bill.title }, c.bill.number), h('br'), endChip(c.bill.end))),
          h('th', { scope: 'col', 'aria-sort': sort === 'most' ? 'descending' : sort === 'least' ? 'ascending' : null },
            sortButton('Share toward end A' + (sort === 'most' ? ' (largest first)' : sort === 'least' ? ' (smallest first)' : ''), sort === 'most' ? 'least' : 'most')))),
        h('tbody', null, ordered.map(r => h('tr', { class: pinned(r.m.id) ? 'pinned' : null },
          h('th', { scope: 'row' }, memberLabel(r.m)),
          r.cells.map((c, i) => h('td', { class: cellClass[c] || 'cell none', title: r.m.name + ', ' + cols[i].bill.number + ': ' + cellSays[c] },
            cellText[c])),
          h('td', { class: 'summary' }, summary(topic, r.a, r.n))))))));
}

async function topicView(id) {
  const d = await api('/api/topic?id=' + encodeURIComponent(id));
  const sections = h('div', { class: 'sections' });
  const draw = () => sections.replaceChildren(...['House', 'Senate'].map(body => matrix(d.topic, body, d.chambers[body], d.bills, draw)));
  draw();
  return [d.topic.question, [
    endsLegend(d.topic),
    h('section', { class: 'stack' }, h('h2', null, 'Bills on this topic'),
      h('div', { class: 'scroll', tabindex: '0', role: 'region', 'aria-label': 'Bills on this topic' }, h('table', null,
        h('caption', null, 'Tallies are yeas-nays on final passage and link to the roll call on LIS. Bill numbers link to the bill on LIS.'),
        h('thead', null, h('tr', null, ['Bill', 'Moves toward', 'Why', 'House', 'Senate'].map(t => h('th', { scope: 'col' }, t)))),
        h('tbody', null, d.bills.map(b => h('tr', null,
          h('th', { scope: 'row' }, h('a', { class: 'data', href: b.lis_url }, b.number), h('div', { class: 'small' }, b.title)),
          h('td', null, endWords(d.topic, b.end)),
          h('td', null, b.reason),
          h('td', null, tallyLink(b.votes.House)),
          h('td', null, tallyLink(b.votes.Senate)))))))),
    sections]];
}

async function memberView(id) {
  const d = await api('/api/member?id=' + encodeURIComponent(id));
  const m = d.member;
  const voteWords = { Y: 'Yes', N: 'No' };
  return [BODY_TITLE[m.body] + ' ' + m.name + (m.party ? ' (' + m.party + ')' : ''), [
    h('p', null, m.body === 'House' ? 'House of Delegates' : 'Senate of Virginia',
      m.district ? [', district ', h('span', { class: 'data' }, m.district)] : ', district not available',
      m.party ? '' : ', party not available', pinned(m.id) ? ' (' + ROLE[m.body] + ')' : ''),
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
            h('td', null, b.toward ? endWords(t, b.toward) : b.end === 'mixed' && voteWords[b.vote] ? 'not counted (mixed bill)' : 'no position'),
            h('td', null, tallyLink(b.tally))))))));
    })]];
}

async function membersView() {
  const members = await api('/api/members');
  return ['Members', ['House', 'Senate'].map(body => h('section', { class: 'stack' },
    h('h2', null, body === 'House' ? 'House of Delegates' : 'Senate of Virginia'),
    h('ul', { class: 'members' }, pinnedFirst(members.filter(m => m.body === body)).map(m =>
      h('li', { class: pinned(m.id) ? 'pinned' : null }, memberLabel(m),
        m.district ? [' ', h('span', { class: 'data' }, 'district ' + m.district)] : null)))))];
}

// ---- shell ----

async function route() {
  const [, view, arg] = location.hash.split('/').map(decodeURIComponent);
  let title, body;
  try {
    [title, body] = await (view === 'topic' ? topicView(arg) : view === 'member' ? memberView(arg)
      : view === 'members' ? membersView() : topicsView());
  } catch (e) {
    [title, body] = ['Could not show this page', [h('p', null, e.message), h('p', null, h('a', { href: '#/' }, 'Back to topics'))]];
  }
  const h1 = h('h1', { tabindex: '-1' }, title);
  app.replaceChildren(h1, ...body.flat(Infinity).filter(Boolean));
  document.title = title + ' | TrackVA';
  h1.focus();
}

function drawPin(message) {
  const kids = pin ? ['Your delegate: ', h('a', { href: memberHref(pin.delegate.id) }, pin.delegate.name),
    '. Your senator: ', h('a', { href: memberHref(pin.senator.id) }, pin.senator.name), '. ',
    h('button', { class: 'plain', type: 'button', onclick: () => { pin = null; localStorage.removeItem('trackva-pin'); drawPin(); route(); } }, 'Clear'), ' '] : [];
  document.getElementById('pin').replaceChildren(...kids, message || '');
}

document.getElementById('find').addEventListener('submit', async e => {
  e.preventDefault();
  const input = document.getElementById('address');
  drawPin('Looking up…');
  let out;
  try {
    const r = await fetch('/api/lookup', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ address: input.value }) });
    out = await r.json();
  } catch (err) {
    out = { error: 'The local server could not be reached. You can pick your members from the members list instead.' };
  }
  if (out.error) return drawPin(out.error);
  pin = { delegate: out.delegate, senator: out.senator }; // the members only: the address is never stored
  localStorage.setItem('trackva-pin', JSON.stringify(pin));
  input.value = '';
  drawPin();
  route();
});

api('/api/meta').then(meta => {
  document.getElementById('draft').replaceChildren('Draft. Topics, their ends and the assignment of bills to them are drafts: ' + meta.basis.join('; ') + '.');
  document.getElementById('footer').replaceChildren('Source: ', h('a', { href: meta.source_url }, meta.source_name),
    ' bulk data files, ' + meta.session + ', retrieved ' + meta.retrieved + '. Votes shown are final passage floor votes only.');
});
window.addEventListener('hashchange', route);
drawPin();
route();
