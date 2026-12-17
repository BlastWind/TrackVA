# Sources: row 5, news on funders

Retrieved 2026-12-17. All requests were sequential, at most one per second.

## Files here

| File | What it is |
|---|---|
| `pacs.csv` | The ten PACs, how each was chosen, and the counts |
| `articles.csv` | The 60 usable articles from approved outlets: outlet, title, URL, date, strength, one-sentence note |
| `pac_listing_all.csv` | All 1,214 committees of type "Political Action Committee" in the Dept. of Elections listing |
| `raw/candidate_receipts.csv` | Receipts per calendar year for the 27 committees whose pages were checked |
| `raw/committee_*.html` | Saved committee pages those receipts were read from |
| `raw/candidate_article_urls.tsv` | Every approved-outlet URL that was fetched and checked (108 rows), with the name pattern searched for |
| `raw/article_judgments.tsv` | Hand judgment (substantive or thin) and note for each usable article, keyed by row number in the URL list |

Article pages themselves are not saved, only metadata and notes.

## Dept. of Elections

- PAC listing, 122 pages: `https://cfreports.elections.virginia.gov/?CommitteeType=Political+Action+Committee&page=N` (N = 1 to 122)
- Committee pages: `https://cfreports.elections.virginia.gov/Committee/Index/<id>`; the URL for each chosen PAC is in `pacs.csv`
- "Receipts" is the sum of the "Contributions Received" column on the committee page for reporting periods ending in that calendar year, taking the newest filing where a period was amended. It measures money in, not money given to candidates.

## News outlets fetched

| Outlet | Domain | Result |
|---|---|---|
| Virginia Mercury | virginiamercury.com | Fetched without a paywall |
| Cardinal News | cardinalnews.org | Fetched without a paywall |
| VPM News | vpm.org | Fetched without a paywall |
| Virginia Business | virginiabusiness.com | Fetched without a paywall; one URL returned 404 |
| Richmond Times-Dispatch | richmond.com | Not searched or fetched: the search tool reports the domain is not accessible to its user agent |
| The Virginian-Pilot | pilotonline.com | Not searched or fetched: same reason |

The `robots.txt` files of virginiamercury.com, vpm.org and virginiabusiness.com disallow AI model-training crawlers (for example `ClaudeBot`, `GPTBot`). virginiabusiness.com explicitly allows retrieval agents acting for a user. virginiamercury.com also carries `Content-Signal: search=yes,ai-train=no,use=reference`.

## Web searches

Two kinds of query were run per PAC with the built-in web search tool, which returns about ten results per query:

1. Approved outlets only (virginiamercury.com, cardinalnews.org, vpm.org, virginiabusiness.com): `"<organization name>" General Assembly bill`. A second approved-outlet query with different wording was run for the five weakest PACs (Beer Wholesalers, Dental, Fire Fighters, Middle Resolution, AFL-CIO).
2. All other domains (approved outlets and vpap.org excluded): `"<organization name>" General Assembly bill supports opposes`. These results were judged from title and snippet only and never fetched.

The name searched was the sponsoring organization's name, listed in `pacs.csv`, because the outlets almost never use the PAC's registered name.

## Scripts

`scripts/pac_listing.py`, `scripts/pac_receipts.py`, `scripts/article_mentions.py`, `scripts/build_articles_csv.py`. Standard library only; run with `python3 -I`.
