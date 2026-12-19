// The address lookup: a street address to the two members who represent it. One request to the U.S. Census geocoder,
// one to Virginia's Who's My Legislator. No file or server code here, so the local server (server.ts) and the Cloudflare
// Worker (worker.ts) share it.
const USER_AGENT = 'Mozilla/5.0 (compatible; node-fetch)';
const GEOCODER = 'https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?benchmark=Public_AR_Current&format=json&address=';
const WHOSMY = 'https://whosmy.vga.virginia.gov/legislators/search?';
const PICK = ' You can pick your members from the members list instead.';

export type Person = { id: string; name: string };
export type Roster = Record<string, Person>; // LIS member id to permanent id and current name
export type Reply = [status: number, body: { error: string } | { delegate: Person; senator: Person }];
type FetchJson = (url: string) => Promise<any>;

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
  // A redirect is an error: never follow to another host. 'manual' hands back the 3xx itself, which is not ok, on Node and on Workers.
  const r = await fetch(url, { headers: { 'User-Agent': USER_AGENT, Accept: 'application/json' }, redirect: 'manual', signal: AbortSignal.timeout(10_000) });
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
