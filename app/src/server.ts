// Serve the TrackVA page and its pre-built data from app/static, plus the address lookup.
// Run: npm start [-- port]     (binds to 127.0.0.1 only)
// shortcut: Node's plain http server on one machine, put a real host in front before going public.
import { createServer, IncomingMessage, ServerResponse } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, resolve, sep } from 'node:path';

const STATIC = resolve(__dirname, '..', 'static');
const TYPES: Record<string, string> = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2',
};
const USER_AGENT = 'Mozilla/5.0 (compatible; node-fetch)';
const GEOCODER = 'https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?benchmark=Public_AR_Current&format=json&address=';
const WHOSMY = 'https://whosmy.vga.virginia.gov/legislators/search?';
const PICK = ' You can pick your members from the members list instead.';

export type Person = { id: string; name: string };
export type Roster = Record<string, Person>; // LIS member id to permanent id and current name
export type Reply = [status: number, body: { error: string } | { delegate: Person; senator: Person }];
type FetchJson = (url: string) => Promise<any>;

/** The file a URL path names inside app/static, or null. Only plain names: no dot files, no climbing out. */
export function staticFile(urlPath: string): string | null {
  if (urlPath === '/') urlPath = '/index.html';
  if (!/^(\/[A-Za-z0-9_-][A-Za-z0-9_.-]*)+$/.test(urlPath) || !(extname(urlPath) in TYPES)) return null;
  const file = join(STATIC, urlPath);
  return file.startsWith(STATIC + sep) ? file : null;
}

/** The trimmed address, or null if it is not a plausible street address. */
export function checkAddress(address: unknown): string | null {
  if (typeof address !== 'string') return null;
  const a = address.split(/\s+/).filter(Boolean).join(' ');
  return a.length >= 5 && a.length <= 200 && /^[\p{L}\p{N}_ .,#'/&-]+$/u.test(a) ? a : null;
}

/** Who's My Legislator member_key to LIS member id: chamber letter, number zero-padded to four digits
 *  (H0212 stays H0212, S114 becomes S0114). Checked against Members.csv for one member of each chamber. */
export function lisId(memberKey: unknown): string {
  const m = /^([HS])(\d{1,4})$/.exec(String(memberKey));
  return m ? m[1] + m[2].padStart(4, '0') : '';
}

async function getJson(url: string): Promise<any> {
  // A redirect is an error: never follow to another host.
  const r = await fetch(url, { headers: { 'User-Agent': USER_AGENT, Accept: 'application/json' }, redirect: 'error', signal: AbortSignal.timeout(10_000) });
  if (!r.ok) throw new Error('upstream status ' + r.status);
  const text = await r.text();
  if (text.length > 1_000_000) throw new Error('upstream answer too large');
  return JSON.parse(text);
}

/** One request to each upstream. The address is never stored or logged, here or in errors. */
export async function lookup(address: unknown, roster: Roster, fetchJson: FetchJson = getJson): Promise<Reply> {
  const a = checkAddress(address);
  if (!a) return [400, { error: "Enter a Virginia street address with city and ZIP code, up to 200 characters, using letters, digits and . , # ' / & - only." }];
  let matches: any;
  try {
    matches = (await fetchJson(GEOCODER + encodeURIComponent(a))).result.addressMatches;
  } catch {
    return [502, { error: 'The U.S. Census geocoder could not be reached or gave an unreadable answer.' + PICK }];
  }
  if (!Array.isArray(matches) || !matches.length) return [404, { error: 'The U.S. Census geocoder did not recognize that address.' + PICK }];
  const state = matches[0]?.addressComponents?.state;
  const lat = Number(matches[0]?.coordinates?.y), lng = Number(matches[0]?.coordinates?.x);
  if (typeof state !== 'string' || !Number.isFinite(lat) || !Number.isFinite(lng)) return [502, { error: 'The U.S. Census geocoder gave an unreadable answer.' + PICK }];
  if (state !== 'VA') return [404, { error: 'The U.S. Census geocoder placed that address outside Virginia.' + PICK }];
  let keys: string[];
  try {
    const found = await fetchJson(WHOSMY + new URLSearchParams({ lat: lat.toFixed(5), lng: lng.toFixed(5) }));
    keys = [lisId(found.delegate.member_key), lisId(found.senator.member_key)];
  } catch {
    return [502, { error: "Virginia's Who's My Legislator service could not be reached or gave an unreadable answer." + PICK }];
  }
  const [delegate, senator] = keys.map(k => (Object.hasOwn(roster, k) ? roster[k] : undefined));
  if (!delegate || !senator) return [404, { error: "Who's My Legislator named a member who is not in the 2026 session roster." + PICK }];
  return [200, { delegate, senator }];
}

function send(res: ServerResponse, status: number, body: Buffer | object, type = TYPES['.json']): void {
  const data = Buffer.isBuffer(body) ? body : Buffer.from(JSON.stringify(body));
  res.writeHead(status, {
    'Content-Type': type, 'Content-Length': data.length, 'Content-Security-Policy': "default-src 'self'",
    'X-Content-Type-Options': 'nosniff', 'Cache-Control': 'no-store',
  });
  res.end(data);
}

async function readBody(req: IncomingMessage, limit: number): Promise<string> {
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const chunk of req) {
    if ((size += chunk.length) > limit) throw new Error('too large');
    chunks.push(chunk);
  }
  return Buffer.concat(chunks).toString('utf8');
}

async function handle(req: IncomingMessage, res: ServerResponse): Promise<void> {
  const path = (req.url ?? '').split('?')[0];
  if (req.method === 'GET') {
    const file = staticFile(path);
    const data = file && (await readFile(file).catch(() => null));
    return data ? send(res, 200, data, TYPES[extname(file!)]) : send(res, 404, { error: 'not found' });
  }
  // JSON only: a page on another site cannot send this content type without a preflight we never answer.
  if (req.method !== 'POST' || path !== '/api/lookup' || (req.headers['content-type'] ?? '').split(';')[0] !== 'application/json') {
    return send(res, 400, { error: 'bad request' });
  }
  let address: unknown;
  try {
    address = JSON.parse(await readBody(req, 2000))?.address;
  } catch {
    return send(res, 400, { error: 'bad request' });
  }
  const roster: Roster = JSON.parse(await readFile(join(STATIC, 'data', 'roster.json'), 'utf8'));
  send(res, ...(await lookup(address, roster)));
}

if (require.main === module) {
  const port = Number(process.argv[2] ?? 8000);
  createServer((req, res) => {
    // Log method, path without query, status: nothing a visitor typed.
    res.on('finish', () => console.error(req.method, (req.url ?? '').split('?')[0], res.statusCode));
    handle(req, res).catch(() => send(res, 500, { error: 'server error' }));
  }).listen(port, '127.0.0.1', () => console.log(`TrackVA on http://127.0.0.1:${port}/`));
}
