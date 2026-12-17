# Phase 0 Part A: rows 7, 9, 10

Retrieved 2026-12-17. Samples are under `data/samples/`; each folder has a `SOURCES.md` with per-file URLs. Scripts used are in `scripts/`.

Fetching was limited to: ethics.dls.virginia.gov, budget.lis.virginia.gov, lis.virginia.gov, whosmy.virginiageneralassembly.gov, vgin.vdem.virginia.gov, census.gov. Hosts outside that list were not fetched and are listed at the end.

---

## Row 7: Lobbying disclosures

**Verdict: blocked for now (the filings themselves sit on a host I was not permitted to fetch). From the forms alone, the likely answer to the check question is "free-text subject matter, no bill field".**

### Where filings are published
- The source in the plan is right: the Virginia Conflict of Interest and Ethics Advisory Council, `ethics.dls.virginia.gov`.
- That site only holds guidance and forms. Its "Public Information" page says lobbyist registrations and disclosures are in a "Searchable Database" and links to `http://ethicssearch.dls.virginia.gov/#tabs1-conflict`. That host is not on the permitted list, so **no actual filing was sampled**.
- Lobbyists file through `https://lobbying.dls.virginia.gov/` (login; not fetched).
- An older page still on the server (`filing-resources.asp`, not in the current menu) has a link labelled "Registered Lobbyist Database" to `https://solutions.virginia.gov/Lobbyist/Reports/Database`. Not fetched; unknown whether it still works.

### Do filings name specific bills, or only broad subjects?
Not verified against real filings. What the forms ask for:
- Registration form, Part II item 3: "Identify the subject matter (with as much specificity as possible) for which you expect to lobby. SUBJECT MATTER: ____" (`2017_Lobbyist_Registration_form.pdf`).
- Disclosure statement, Part I item 2: "Identify the matters for which you lobbied, including executive and legislative actions and procurement transactions. Please use as much specificity as possible." (`LDS_Guide.pdf`, page 3).
- Both are a single free-text box. Neither form has a bill-number field. A filer may type bill numbers, but nothing requires it, so any bill link would have to be parsed out of free text. How often filers do name bills is unknown until real filings are read.
- The rest of the disclosure is money and gifts: compensation (Part II), expenditure totals (Part III), Schedule A events over $50 with names of officials attending, Schedule B gifts over $50 by recipient, Schedule C other expenses.
- One filing per lobbyist per principal per lobbying year (May 1 to April 30), due July 1. So it is annual, not per session or per bill.

### Bulk or structured download?
Not verified. Nothing on `ethics.dls.virginia.gov` mentions a bulk file, CSV or API. The search host would need to be inspected.

### How far back?
- The guide states: "Your filing is retained for five years" (`LDS_Guide.pdf`, page 2). If the public database follows that, a 2015 or 2016 sample does not exist there. Not confirmed on the database itself.
- The Council took over filing from the Secretary of the Commonwealth around 2016 (the user guide says electronic filing with the Council is required from July 1, 2016). Earlier filings, if public anywhere, would be with the Secretary of the Commonwealth.
- No recent-year and no ten-year-old sample could be pulled.

### Samples
`data/samples/07_lobbying/`: `ethics_home.html`, `ethics_lobbyists.html`, `ethics_public-information.html`, `ethics_filing-resources.html`, `LDS_Guide.pdf`, `2017_Lobbyist_Registrations_and_Disclosures_user_guide.pdf`, `2017_Lobbyist_Registration_form.pdf`.

### To unblock
Permit `ethicssearch.dls.virginia.gov`, then pull a handful of 2025-26 registrations and disclosures and check: what filers actually write in the "matters" box, whether results export, and the earliest year available.

---

## Row 9: Budget amendments

**Verdict: feasible with caveats. Member, item, amount and stage are all public and consistent from 2016 to 2026, but they must be scraped from HTML. The developer API does not return amendments, and the spreadsheet export failed.**

### Does the developer API return member, item, amount and stage?
No, not in practice.
- The API exists at `https://budget.lis.virginia.gov/BudgetPortalWebService/help`. No key, no login; plain GET; XML by default.
- It documents three amendment operations. The documented schema for `Budget.Amendments.2.ListOfAllItems/{SessionYear}/{SessionType}/{BillNumber}/{BillType}/{BillStatusAbbreviation}/` has exactly the fields wanted: `ChiefPatron`, `ExpenseItemNumber`, `AmendmentItemNumber`, `Description`, `GeneralFundYear1Change`, `GeneralFundYear2Change`, `NonGeneralFundYear1Change`, `NonGeneralFundYear2Change`, `Status` (`api_help_op_amend2.html`).
- But the live calls came back empty:
  - `Budget.Amendments.1.ListOfYearSessionAmendment/` returned `<YearsSessionsBillAmendments/>` (empty list). Saved as `api_amendments_1_list_EMPTY.xml`.
  - `Budget.Amendments.2.ListOfAllItems/2026/1/SB30/Introduced/MR/` returned one part with `PartNumber` 0 and nil lists. Same for `2026/1/HB30/Introduced/CA/`, `2025/1/HB1600/Introduced/MR/` and `2016/1/HB30/Introduced/MR/`. I tried two other parameter spellings with the same result. It is possible a parameter format I did not guess would work; the help page gives no example values.
  - `Budget.Amendments.3...` returned the budget bill item (agency, programme, FY amounts, fund sources), identical to `Budget.Bills.5`. It has an `Amendments` Yes/No flag but no patron and no amendment rows.
- The bill side of the API does work: `Budget.Bills.1.ListOfYearSessionBill/` lists 171 bill versions from 1996 on, and `Budget.Bills.5` returns item detail for both 2026 and 2016 (`api_bills_1_list.xml`, `api_bills5_*.xml`). Useful for item names and base amounts, not for amendments.

### What the pages give (scrape targets)
URL patterns, same in 2016 and 2026:
- Member list: `/mbramendments/{year}/{session}/`
- One member's requests: `/mbramendment/{year}/{session}/{memberCode}` (for example `S131`, `H104`)
- One stage, all amendments: `/amendments/{year}/{session}/{bill}/{version}/{stage}/`
- One amendment: `/amendment/{year}/{session}/{bill}/{version}/{stage}/{item}/{number}/`

Stage codes seen: `MR` member request, `CA` committee approved, `FR` floor request, `FA` floor approved, `CR` conference report, `GR` governor's recommendations (2026), `GE`, `GV`, `KR` (2016: governor's recommendations, veto explanation, Keeper of the Rolls), `SF` (Senate committee approved on the House bill).

Example record, member request detail page (`amendment_2026_1_SB30_MR_28_1s.html`):
> Chief Patron: Mulchi. Trauma Informed Legal Education. Item 28 #1s. Judicial Department, Supreme Court. FY2027 $50,000, FY2028 $50,000, GF. Language: Page 30, line 3, strike "$18,546,944" and insert "$18,596,944". Explanation: (...)

2016 equivalent (`amendment_2016_1_SB30_MR_40_5s.html`):
> Chief Patron: Alexander. Norfolk Drug Court. Item 40 #5s. Judicial Department, Supreme Court. FY2017 $500,000, FY2018 $500,000, GF.

### Caveats that matter for "what survived"
1. **Only member requests carry a patron.** The Committee Approved and Conference Report pages are grouped by agency and show no member (`stage_2026_1_SB30_CA.html`, `amendment_2026_1_SB30_CA_1_4s.html`, `stage_2026_2_HB30_CR.html`).
2. **Amendment numbers restart at each stage.** "28 #1s" as a member request is not "28 #1s" at committee stage; in this sample the committee list has no item 28 at all. So there is no ID linking a member's request to the committee or conference amendment that funded it. "What survived" would need matching on item number plus title and amount, which is approximate. Titles often cite a bill (for example "(SB 447)"), which helps.
3. **Stages are split across sessions.** For the 2026-2028 budget, `MR/CA/FR/FA` are under `/amendments/2026/1/` and the conference report and governor's recommendations are under `/amendments/2026/2/` (Special Session I). In 2016 all stages were under session 1.
4. Stage pages are large (the Senate member-request page is about 600 KB for 953 amendments) but one request per chamber per stage is enough.
5. Member codes (`S131`, `S89`) look like LIS member IDs. I did not check that one legislator keeps the same code across sessions.

### Spreadsheet export
- The feature exists as a "Spreadsheet" button on the index, stage and member pages. The field picker offers: Amendment #, Department, Agency, Description, Dollars, Positions, Language, Explanation. The member-page variant has a hidden "ShowPatronInfo" setting, so a patron column probably exists there. These are the picker's labels; **I never obtained an actual file, so the real column headers are unverified.**
- Every attempt failed on the server: `/mbramendmentspreadsheet/...` returned HTTP 500 with a compile error page, and `/amendmentspreadsheet/2026/1/SB30/Introduced/MR/{ids}/` returned HTTP 500 "Input string was not in a correct format". I stopped after a few tries. It may work from a real browser; worth one manual click by the user.
- PDFs per stage ("Patron Order", "Item Order") are also linked from the index.

### Does the older session have the same structure?
Yes. 2016 has the same index layout, member list, member pages, stage pages and detail pages with the same fields. The session dropdown and the API bill list both go back to 1996; I did not sample anything older than 2016.

### Samples
`data/samples/09_budget/` (see its `SOURCES.md`). Key files: `mbramendment_2026_1_S131.html`, `mbramendment_2016_1_S89.html`, `stage_2026_1_SB30_MR.html`, `stage_2026_1_SB30_CA.html`, `stage_2026_2_HB30_CR.html`, `api_help.html`, `api_help_op_amend2.html`, `api_amendments_1_list_EMPTY.xml`.

---

## Row 10: Address to district

**Verdict: feasible. The Census geocoder returns both state legislative districts for an address in one keyless call, and current boundary files are downloadable. Who's My Legislator could not be reached, so it is unverified.**

### Census geocoder (works)
- Endpoint: `https://geocoding.geo.census.gov/geocoder/geographies/address?street=...&city=...&state=VA&zip=...&benchmark=Public_AR_Current&vintage=Current_Current&layers=all&format=json`
- No key. JSON.
- Test with the State Capitol, 1000 Bank St, Richmond, VA 23219 (`census_geocoder_capitol.json`):
  - matched address `1000 BANK ST, RICHMOND, VA, 23219`, coordinates x -77.43532, y 37.53850
  - `2026 State Legislative Districts - Lower`: State House District 78, GEOID 51078
  - `2026 State Legislative Districts - Upper`: State Senate District 14, GEOID 51014
  - also `120th Congressional Districts`: Congressional District 4
- It returns district numbers only, not legislators. Joining a district to its current member needs the LIS member roster (row 8).
- Caveats: it is a federal service with no stated uptime guarantee; address matching can fail on new or rural addresses; the user's address is sent to a third party, which the product should disclose or avoid by doing the lookup locally (next item).

### Boundary files, Census TIGER/Line (works)
- `https://www2.census.gov/geo/tiger/TIGER2026/SLDL/tl_2026_51_sldl.zip` (5.0 MB, dated 2026-10-06): 100 records, House districts.
- `https://www2.census.gov/geo/tiger/TIGER2026/SLDU/tl_2026_51_sldu.zip` (3.2 MB, dated 2026-10-06): 40 records, Senate districts.
- Fields: `STATEFP, SLDLST/SLDUST, GEOID, GEOIDFQ, NAMELSAD, LSAD, LSY, MTFCC, FUNCSTAT, ALAND, AWATER, INTPTLAT, INTPTLON`. `LSY` is 2026. Summaries in `tl_2026_51_sldl_summary.txt` and `tl_2026_51_sldu_summary.txt`.
- With these, point-in-polygon can run locally once an address has coordinates, so only geocoding needs an outside service.
- Record counts match 100 delegates and 40 senators. I did not compare the shapes against Virginia's own official district files.

### Virginia GIS (VGIN)
- `vgin.vdem.virginia.gov` is an ArcGIS Hub catalogue. Its search API is callable without a key: `https://vgin.vdem.virginia.gov/api/search/v1/collections/all/items?q=...`.
- It lists statewide feature services "VirginiaHouseofDelegates" and "VirginiaSenateDistricts", but they are hosted on `services7.arcgis.com` under an individual user account, not clearly an official VGIN layer. Not fetched.
- It also lists a "VGIN Composite Geocoding Service" on `vginmaps.vdem.virginia.gov` (a state-run geocoder, a possible alternative to the Census one). Not fetched, outside the permitted list.
- I found no VGIN-owned statewide legislative district layer in the catalogue searches I ran (`vgin_search_*.json`).

### Who's My Legislator (not verified)
- `whosmy.virginiageneralassembly.gov` did not answer: HTTPS failed in the TLS handshake (curl: "tlsv1 alert protocol version"; Python: handshake timeout), plain HTTP timed out, and a separate fetch tool got no data in 30 seconds. Five attempts, then stopped.
- Web search shows the same tool also at `whosmy.vga.virginia.gov`, which may be its current home. Not on the permitted list, so not fetched.
- Web search found no documented API for it. Whether the page calls an endpoint that could be reused is unknown.

### Samples
`data/samples/10_address_to_district/` (see its `SOURCES.md`).

---

## Hosts wanted but not fetched

| Host | Why it is needed |
|---|---|
| `ethicssearch.dls.virginia.gov` | The public database of lobbyist registrations and disclosures. Row 7 cannot be answered without it. |
| `solutions.virginia.gov` (`/Lobbyist/Reports/Database`) | Older "Registered Lobbyist Database" link; possibly pre-2016 filings from the Secretary of the Commonwealth. |
| `whosmy.vga.virginia.gov` | Apparent current address of Who's My Legislator, since the old host did not respond. |
| `vginmaps.vdem.virginia.gov` | VGIN Composite Geocoding Service (state geocoder) and its PDF instructions. |
| `services7.arcgis.com` | Statewide House and Senate district feature services listed in the VGIN catalogue. |
| `law.lis.virginia.gov` | Va. Code 2.2-426 (what a lobbyist disclosure must contain), to confirm the form wording against statute. Subdomain of a permitted host, but I left it alone to stay strictly inside the list. |

---

## Update: filing database and Who's My Legislator

Retrieved 2026-12-17. Hosts permitted for this update: ethicssearch.dls.virginia.gov, ethics.dls.virginia.gov, solutions.virginia.gov, whosmy.vga.virginia.gov, whosmy.virginiageneralassembly.gov.

### Row 7: Lobbying disclosures

**Verdict: blocked. The public filing database is behind a CAPTCHA, and the older database link is dead. No filing was read, so the check question is still unanswered.**

- `https://ethicssearch.dls.virginia.gov/` answers (HTTP 200, IIS / ASP.NET) but serves only a text CAPTCHA: "Please enter the text below to continue to the Ethics Search page". Under the rules for this check I stopped there. I did not fetch the page's script, try deep links, or try any other way past it.
- `https://solutions.virginia.gov/Lobbyist/Reports/Database` returns HTTP 301 to a generic "Virginia Applications" landing page that lists 14 Secretary of the Commonwealth apps (notary, authentications, clemency and so on). None is a lobbyist database. The old "Registered Lobbyist Database" appears to be gone from that address.
- Web search found no other official location for filings, and no bulk file, CSV or API on a virginia.gov host.

Answers to the check questions:

| Question | Answer |
|---|---|
| Filings sampled | 0 of the 20 intended |
| "Matters lobbied": bill numbers / broad subjects / blank or boilerplate | 0 / 0 / 0. Not measured. The only evidence is still the form wording in the section above (one free-text box, no bill-number field). |
| Structured data, export, API, bulk download | Not verified. The search page could not be seen. |
| How far back; 2015 or 2016 filings | Not verified. No 2015 or 2016 filing found on either host. The old Secretary of the Commonwealth database address no longer serves one. |
| Stable ID for principal and lobbyist | Not verified. |
| Principal names matchable to campaign finance donor names | Not verified. No principal names were obtained to compare with `05_funder_news/pacs.csv` or `02_donor_tags/donor_industry_tags.csv`. |
| Dollar figures carried | Not verified on real filings. Per the form guide (section above): compensation, expenditure totals, Schedule A events over $50 naming officials attending, Schedule B gifts over $50 by recipient, Schedule C other expenses. |

`data/samples/07_lobbying/disclosure_sample.csv` exists with a header row and no data rows.

Ways to unblock, all needing the user's decision:
1. The user solves the CAPTCHA once in a browser and saves about 20 filings (or the search result pages) into `data/samples/07_lobbying/raw/`; the classification can then be done offline.
2. Ask the Council (the contact address is on ethics.dls.virginia.gov) whether a bulk file or records request is available. I sent nothing.
3. Web search shows the Virginia Public Access Project republishes this data, including a page relating lobbying to bills. It was off limits for this check and was not fetched.

### Row 10: Who's My Legislator

**Verdict unchanged (feasible), now with a second source that returns member names.**

- `https://whosmy.vga.virginia.gov/` responds (HTTP 200; the app calls itself "Whos My Legislator 2026"). The old host `whosmy.virginiageneralassembly.gov` still times out.
- The page calls a keyless JSON endpoint: `GET https://whosmy.vga.virginia.gov/legislators/search?lat={lat}&lng={lng}`. No login, no token needed for the GET; `robots.txt` has no rules. A second endpoint, `/legislators/get_district_coordinates?shape_id={id}`, returns a district boundary (seen in the script, not called).
- It takes coordinates only, not an address. The page turns the typed address into coordinates in the browser with Google Maps under the site's own key, which is not ours to use. So an address still needs a geocoder first (the Census one from the section above works).
- Test with the Census coordinates for the State Capitol (lat 37.53850, lng -77.43532): **House District 78 and Senate District 14, the same as the Census geocoder**, plus Congressional District 4.
- **It returns member names.** For each of delegate and senator: first, middle and last name, suffix, district, party, `member_key` (`H0212`, `S114`), Capitol and district phone, office email, and a `future_*` set of the same fields for pending changes in representation. Also the U.S. representative and both U.S. senators. Each carries `district_geo_details` (plan name, plan start date 1/1/2024, shape ID, and a `shapeproximity` flag for addresses close to a boundary).
- Caveats: the endpoint is undocumented and has no stated terms for reuse, so it can change without notice; one call only, so rate limits are unknown; the help page says newly elected members appear around their swearing-in date. `member_key` looks like an LIS member code but I did not check it against the LIS roster.

### Hosts wanted but not fetched (this update)

| Host | Why |
|---|---|
| `lobbying.dls.virginia.gov` | Filing system; login only. Not fetched. |
| `www.commonwealth.virginia.gov` (`/va-government/lobbyists/`) | Secretary of the Commonwealth's lobbyist page; might say where pre-2016 filings went. |
| `law.lis.virginia.gov` | Va. Code 2.2-426 and 2.2-428 (disclosure contents and the public database requirement). |
| `vpap.org` | Republishes lobbyist filings. Explicitly off limits; not fetched. |

One fetch outside the permitted list happened by mistake: curl followed the 301 from solutions.virginia.gov to `brave-bay-0d674cb0f.5.azurestaticapps.net` (one GET of its landing page). Nothing else was fetched there.
