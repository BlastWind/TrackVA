# Legislation data feasibility: rows 3, 4, 6, 8 (LIS)

Retrieved 2026-12-17. Samples are under `data/samples/`; every file is listed with its URL in the `SOURCES.md` of its folder.

## Read this first

**The "recent" sample is the 2024 regular session, not 2025 or 2026.** Without an API key, 2024 is the latest session reachable on the allowed domains. The old sample is the 2016 regular session. Nothing below was verified against 2025 or 2026 data.

| Session | Where the data is | Reached? |
|---|---|---|
| 1994 to 2024 | `legacylis.virginia.gov` HTML pages | Yes (2016 and one 1994 page sampled) |
| 2023, 2024, 2024 Special I | Bulk CSV at `legacylis.virginia.gov/SiteInformation/csv/<session>/` | Yes (2024 downloaded in full) |
| 2025 onward | Bulk CSV at `lis.blob.core.windows.net/lisfiles/<session_code>/`, linked from lis.virginia.gov/data-files | No, domain not on the allowed list |
| 2025 onward | LIS API at `lis.virginia.gov` | No, returns 401 without a key |

Corrections to the plan:

- The legacy "FTP CSV" files are plain HTTPS downloads, and they do **not** cover older sessions. `Bills.csv` returned 404 for every regular session from 2014 through 2021. The `221` folder holds 363 rows that look like the 2022 special session, not the regular session. For 2015 or 2016 the only source found is HTML.
- The legacy host has a `251` folder, frozen on 2024-11-21 with 407 prefiled measures and no vote file. It is not usable for 2025.
- API scope: the Postman docs still say "authorized and validated for 2025 session data only". The live site's developer page now says "session data from 2025 forward", and still excludes sessions before 2025.
- The developer page also says of the API: "At this time, only personal use is authorized." The CSV files are explicitly approved for building "a searchable database ... through a public-facing platform". Redistribution of the original CSV files is "Not Approved", so the copies in `data/samples/` should stay out of any public repository. This wording was read from the site's JavaScript bundle, since the page itself is rendered client-side.

## Row 3: Committee and subcommittee votes

**Verdict: feasible with caveats.** Recent House and Senate committee votes carry names. Two gaps: Senate subcommittee actions are not in the record at all, and in 2016 the House killed bills by voice vote with no names.

### 2024 (every committee-stage action in the session, from History.csv joined to Vote.csv)

| Chamber, level | Actions | With named roll call | Notes |
|---|---|---|---|
| House committee | 1,853 (excluding 518 "Left in") | 1,615 (87%) | The 238 without names are all "Continued to 2025" |
| House subcommittee | 2,034 | 1,538 (76%) | The 496 without names are "recommends referring" (250), "recommends continuing" (about 180) and "recommends incorporating" (about 66) |
| Senate committee | 1,971 (excluding 24 "Left in") | 1,920 (97%) | Of the 51 without names, 47 are "Reported from Rules" |
| Senate subcommittee | 0 | 0 | 55 "Assigned ... sub:" lines exist, but no subcommittee recommendation or vote is ever recorded |

- House subcommittee votes that kill a bill all carried a tally and vote id in 2024: laying on the table 261 of 261, striking from docket 75 of 75, failed to recommend 21 of 21, passing by indefinitely 13 of 13.
- "Left in committee" is never a vote. It is how most House bills formally die (514 of 868 failed bills end this way). Of the 496 failed House bills ending "Left in", 393 had an earlier subcommittee recommendation with a named roll call, 40 were assigned to a subcommittee with no action recorded, and 63 were never assigned to one. So about one in five has no vote and no names anywhere.
- Vote.csv holds 6,473 committee and subcommittee roll calls (House subcommittee 1,861, House committee 2,576, Senate committee 2,036). Each row is a vote id followed by member id and Y, N, A or X.
- The vote id encodes the body: `H14V0011` is House committee 14, `H0201V0005` is committee 02 subcommittee 01, `HV0202` is a floor vote.

### 2016 (66 sampled bills, 123 committee-stage actions, from HTML)

| Chamber, level | Actions | Named roll call | Voice vote, no names |
|---|---|---|---|
| House committee | 37 | 32 (all "Reported") | 5 (2 "Tabled", 3 "Continued") |
| House subcommittee | 40 | 26 (25 "recommends reporting", 1 "continuing") | 14 (13 "recommends laying on the table", 1 "continuing") |
| Senate committee | 46 | 46 | 0 |
| Senate subcommittee | 0 | 0 | 0 |

- In the 2016 sample, every House action that killed a bill was a voice vote: 13 of 13 subcommittee tablings and 2 of 2 committee tablings. Example: HB 5, "Subcommittee recommends laying on the table by voice vote", then "Left in Courts of Justice".
- Votes to advance a bill were named in both chambers. Senate committee kills were named (2 "Passed by indefinitely", 4 "Failed to report").
- The sample is small. It shows the pattern but not the exact rate, and it does not show which year the House changed practice.

### What this means for "where bills die"

- 2024: can name who voted in most cases, at House subcommittee or Senate committee level.
- 2016: can say where a House bill died, but not who voted to kill it.
- Senate subcommittees: invisible in both years.

Samples: `data/samples/03_committee_votes/` (`2024_committee_stage_actions.csv`, `2024_committee_and_subcommittee_roll_calls.csv`, `2024_analysis_output.txt`, `2016_history_66_sampled_bills.csv`, `2016_vote_pages_html/`).

## Row 4: Bill history and referrals

**Verdict: feasible with caveats.** Structured fields give the committee and a yes/no "failed" flag. How the bill died and which subcommittee handled it need parsing of the history text. The text is regular enough that a short list of patterns covers it.

### What is structured (2024 Bills.csv)

- `Failed`, `Carried_over`, `Passed` flags (Y/N). 868 of 2,284 House and Senate bills are `Failed=Y`; 405 measures of all types are `Carried_over=Y`.
- `Last_house_committee_id`, `Last_senate_committee_id`: the committee, for example `H14`.
- `Last_actid`: committee id plus a two-digit action code, for example `H1494`. Codes seen across all measures: 94 "Left in" (542), 90 "Passed by indefinitely" (85), 92 "Failed to report" (28), 93 "Stricken from docket" (44), 81 "Stricken at request of patron" (26), 40 to 42 "Continued" (about 400), 25 "Failed to pass" on the floor (20).
- The codes are not fully reliable. Code 98 covers "Tabled" (24) and also "Signed" (548). Code 99 covers "Incorporated" (109) and "VOTE: Defeated" (9). No code table was found in the public docs.

### What needs text parsing

- The manner of death, to be safe, given the two overloaded codes.
- The subcommittee. It appears only in history text such as "H Assigned L & C sub: Subcommittee #4", with abbreviated committee names, or in the vote id (`H1404V0002` is committee 14, subcommittee 04). The 2024 CSV set has no file of subcommittee names.
- A bill whose last line is "Left in <committee>" needs a look back through its history to find the subcommittee recommendation that actually stopped it.
- History.csv has four columns only: bill, date, description, vote/action id. There is no action-type column.

How the 868 failed bills ended in 2024 (final history line): Left in committee 514, Incorporated into another bill 106, Passed by indefinitely 87, Stricken 64, Failed to report 27, Tabled 24, and 46 others, mostly floor defeats. A handful end on an impact statement, so the last line is not always the dispositive one. Among carried-over bills, 362 end with "Continued to 2025".

### Example records (2024, non-procedural lines only; date | description | id)

```
HB3    Failed=Y  Last_house_committee_id=H14  Last_actid=H1494
  01/16/24 | H Assigned L & C sub: Subcommittee #4 |
  02/08/24 | H Subcommittee recommends laying on the table (3-Y 2-N) | H1404V0002
  02/13/24 | H Left in Labor and Commerce | H14V0129
HB16   Failed=Y  Last_house_committee_id=H15  Last_actid=H1590
  01/19/24 | H Passed by indefinitely in Public Safety (12-Y 9-N) | H15V0013
HB11   Failed=Y  Last_house_committee_id=H15  Last_actid=H1598
  01/19/24 | H Tabled in Public Safety (12-Y 9-N) | H15V0012
HB176  Failed=Y  Last_house_committee_id=H18  Last_actid=H1892
  01/29/24 | H Subcommittee recommends reporting with substitute (5-Y 3-N) | H1801V0017
  02/09/24 | H Failed to report (defeated) in Privileges and Elections (9-Y 13-N) | H18V0080
HB9    Carried_over=Y  Last_house_committee_id=H01  Last_actid=H0140
  01/31/24 | H Subcommittee recommends continuing to 2025 | H0101V0020
  02/07/24 | H Continued to 2025 in Agriculture, Chesapeake and Natural Resources | H01V0041
HB10   Failed=Y  Last_house_committee_id=H09  Last_actid=H0993
  01/23/24 | H Subcommittee recommends laying on the table (8-Y 0-N) | H0901V0008
  01/24/24 | H Stricken from docket by Education (21-Y 0-N) | H09V0020
HB12   Failed=Y  Last_house_committee_id=H15  Last_actid=H1599
  01/25/24 | H Subcommittee recommends incorporating (HB158-McClure) | H1501V0020
  01/26/24 | H Incorporated by Public Safety (HB158-McClure) | H15V0032
HB52   Failed=Y  Last_senate_committee_id=S12  Last_actid=S9520
  02/14/24 | S Reported from General Laws and Technology (8-Y 7-N) | S12V0138
  02/19/24 | S Defeated by Senate (6-Y 32-N) | SV0459
SB86   Failed=Y  Last_senate_committee_id=S13  Last_actid=S1381
  02/12/24 | S Stricken at request of Patron in Courts of Justice (15-Y 0-N) | S13V0141
```

An id in the last column does not guarantee a roll call: `H14V0129` and `H01V0041` above have no row in Vote.csv.

2016 examples (HTML only, no structured fields at all):

```
HB5   02/04/16 House: Assigned Courts sub: Constitutional Law
      02/08/16 House: Subcommittee recommends laying on the table by voice vote
      02/16/16 House: Left in Courts of Justice
HB55  01/14/16 House: Tabled in Commerce and Labor by voice vote
SB15  01/19/16 Senate: Rereferred from Local Government (13-Y 0-N)
      01/26/16 Senate: Continued to 2017 in Finance (15-Y 0-N)
```

In the 2016 HTML, referral and assignment lines link to the committee or subcommittee page (`161+sub+H08007`), so the subcommittee id can be read from the link without parsing the abbreviated name.

Samples: `data/samples/04_bill_history/` (`2024_Bills.csv`, `2024_History.csv`, `2024_dead_bills_structured_vs_history.csv`, `2024_history_sample_40_dead_bills.csv`, `2024_dead_bill_examples.txt`, `2016_bill_pages_html/`).

## Row 6: Bill text and summaries

**Verdict: feasible with caveats.** Summaries and Code sections are available in bulk for 2024. Before 2023 it is HTML only, one page per bill.

**A full session of summaries is saved for the labelling test: `data/samples/06_bill_text/2024_csv/Summaries.csv`** (2024 regular session, all 3,597 measures, 3.3 MB, no key). Titles are in `data/samples/04_bill_history/2024_Bills.csv`. Bill numbers are zero-padded in Summaries (`HB0001`) and not in Bills (`HB1`). Summary text contains HTML tags. Up to four versions per bill (Introduced, Passed House of Origin, Passed Both Chambers, Enacted).

- **Code sections as a field: yes for 2024.** `Section.csv` has `Bill_Number`, `CodeSection`, `Subjects`. `CodeSection` is one comma-joined string, for example `§ 15.2-915.5,§ 18.2-287.4:1`, so it needs splitting. 2,115 of 3,595 measures have at least one section. The field does not say whether a section is amended, added or repealed; that is only in the bill title.
- **Code sections in 2016: no field.** They appear in the title sentence of the full text page ("A BILL to repeal §§ 20-45.2 and 20-45.3 of the Code of Virginia ..."), which needs parsing.
- **Full text:** Bills.csv gives up to six text document ids and dates per bill; the text itself is fetched per document as HTML or PDF from the legacy site. No bulk text file was found.
- **Subjects:** `CiBillSubjects.csv` maps each bill to LIS subject-index terms (8,925 rows in 2024), with a parent-child file. This may help topic clustering.

Sessions reachable, by form:

| Form | Sessions | Checked |
|---|---|---|
| HTML bill pages (summary, history, text, votes) | 1994 to 2024, including special sessions | 2016 sampled; one 1994 page fetched |
| Bulk CSV, legacy host | 2023, 2024, 2024 Special I | 2024 downloaded; 2023 confirmed by file headers for Bills.csv and Vote.csv only |
| Bulk CSV, blob storage host | 2025, 2026 according to the LIS data-files page | Not fetched |
| API | 2025 forward, by the stated policy | Not reachable without a key |

The legacy CSV set for 2024 has 17 files: Amendments, Bills, CiBillSubjects, CiParentChildSubjects, CommitteeMembers, Committees, Docket (empty), Fiscalimpactstatements, History, Members, Section, Sponsors, SubCommitteeMembers, Subdocket (empty), Summaries, Vote, VoteStatements. Column lists are in the file headers; Vote.csv has no header. The current site lists one more, SubCommittees.csv.

Samples: `data/samples/06_bill_text/`.

## Row 8: Committee rosters

**Verdict: feasible with caveats.** Past rosters exist. Member IDs are stable within a chamber but change when a member moves between chambers.

- **Past memberships: yes.** 2016 committee and subcommittee pages on the legacy site list members and mark the chair. 2024 has `CommitteeMembers.csv` (469 rows) and `SubCommitteeMembers.csv` (613 rows).
- **Caveats on the 2024 CSVs:** one snapshot per session, with no dates, no chair or role field, and no subcommittee names. Mid-session changes are not visible. Chairs and subcommittee names would come from the HTML pages or the API.
- **Stable ID within a chamber: yes.** 49 member ids appear in both the 2016 member list and 2024 `Members.csv`. All 49 belong to the same person (for example H56, H73, H108). No id was reused for a different person.
- **Not stable across chambers.** Five people in both lists changed chamber and got a new id: H273 to S114, H276 to S106, H237 to S122, H270 to S111, S87 to H362. The tool needs its own person id with a crosswalk.
- Id formats differ by file: `H264` in HTML links and `MBR_MBRID`, `H0264` in `MBR_MBRNO`, votes and rosters. The API uses a separate integer `memberID`; whether it maps to these was not checked.
- **Committee ids are not all stable.** House Courts of Justice is `H08` and Senate Education and Health is `S04` in both years, but Senate Courts of Justice is `S03` in 2016 and `S13` in 2024. Committees need a crosswalk too. Only these three were compared.

Samples: `data/samples/08_rosters/` (`2024_csv/`, `2016_html/`).

## What the API key would unlock

Without a key every data endpoint tested returned 401 (Session, Legislation, Vote, Committee, Member lists; five endpoints tried). Only the heartbeat endpoint answered. The Postman collection marks most requests "noauth", but that is not how the server behaves.

Endpoints that would answer each row (from the public docs, not tested):

| Row | Endpoints |
|---|---|
| 3 | `Vote/api/getvotebyidasync`, `Vote/api/getshallowvoteasync` (has `voteClassificationID`, `chamberCode`, `memberID`), `MemberVoteSearch/api/getmembervotelistasync` |
| 4 | `LegislationEvent/api/getlegislationeventbylegislationidasync`, `LegislationEvent/api/getlegislationeventtypereferencesasync`, `CommitteeLegislationReferral/api/getcommitteeactionreferencesasync`, `Statistics/api/getcommitteestatisticsasync` |
| 6 | `LegislationSummary/api/getlegislationsummarylistasync`, `LegislationText/api/getlegislationtextlistasync`, `LegislationText/api/getlegislationhtmlcontentasync`, `Legislation/api/getlegislationlistasync`, `LegislationSubject/api/getsubjectreferencesasync` |
| 8 | `Committee/api/getcommitteelistasync` (with `includeSubCommittees`), `MembersByCommittee/api/getcommitteememberslistasync`, `MembersByCommittee/api/getcommitteerolesasync`, `Member/api/getcommitteeslistasync` (takes an `effectiveDate`) |

What a key would settle that could not be checked here:

- Whether history events carry a typed event id and committee id, which would remove the text parsing in row 4.
- Whether Senate subcommittee actions exist in the new system.
- Whether rosters carry roles and effective dates.
- Whether the API returns Code sections per bill.
- 2025 and 2026 data in general.

Limits that a key does not remove: the stated scope is 2025 forward, and the stated licence is personal use only. For a public tool the CSV files are the approved route.

The public LIS website calls the same API with a key embedded in its JavaScript. It was not used.

## Third-party sources

Neither site's documentation could be read, so this section is from web search result summaries only and is unverified.

- **LegiScan** (`legiscan.com` returned 403 to the fetch tool). Search summaries say: weekly bulk datasets per session containing bill, roll call and person records, in JSON and CSV; Virginia sessions listed include 2025, 2026 and 2027 regular sessions; data licensed CC BY 4.0; a free registered API key is needed for the API, with the monthly limit stated as 30,000 on some pages and 10,000 on others; scraping the site is prohibited. Not established: the earliest Virginia session, whether downloads need a login, and whether committee and subcommittee votes are included.
- **Open States** (`openstates.org` redirects to `pluralpolicy.com` and `open.pluralpolicy.com`, not on the allowed list). Search summaries say: bulk session CSV and JSON plus a monthly PostgreSQL dump, public domain with attribution appreciated; CSV types include Bills, Actions, Votes and VotePeople. Not established: which Virginia sessions are covered and whether committee votes are included.

## Domains wanted but not fetched

| Domain | Why |
|---|---|
| `lis.blob.core.windows.net` | Holds the 2025 and 2026 bulk CSVs (`/lisfiles/20251/...`, `/lisfiles/20261/...`). This is the one that matters: it would give a keyless 2025 or 2026 sample for every row |
| `help.lis.virginia.gov` | A search result shows a data page at `/data/index.asp`; the old `lis.virginia.gov/SiteInformation/` URLs redirect here |
| `pluralpolicy.com`, `open.pluralpolicy.com` | Where Open States documentation and bulk data now live |
| `api.legiscan.com` | Hosts the LegiScan API user manual PDF |

## Scripts

In `scripts/`, standard library only, run with `python3 -I`: `lis_csv_analysis.py` (rows 3 and 4 counts for a session's CSV folder), `legacy_bill_html_to_history.py` (parses legacy bill pages), `member_id_stability.py`, `dead_bill_examples.py`, `history_shapes.py`, `postman_outline.py`.

## Update: 2025/2026 session (lis.blob.core.windows.net)

Retrieved 2026-12-17. The 2026 regular session bulk CSVs were downloaded in full from `https://lis.blob.core.windows.net/lisfiles/20261/`, with no key. 2026 was complete, so 2025 was not downloaded; HEAD requests confirm `20251/BILLS.CSV`, `Summaries.csv` and `HISTORY.CSV` exist. The same host also has `20262` (2026 special session) and `20271` (2027 prefiles).

**Full 2026 session for the labelling step (all 3,646 measures):**

- **Titles: `data/samples/06_bill_text/2026_csv/Bills.csv`** (column `Bill_description`)
- **Summaries: `data/samples/06_bill_text/2026_csv/Summaries.csv`** (5,776 rows, 3,637 measures; only HR2001 to HR2009 lack one)
- Join on bill number after stripping zero padding (`HB0001` in Summaries, `HB1` in Bills). Summary text contains HTML tags. Use the `SUMMARY AS INTRODUCED` row for one summary per measure.
- Scorecard check: all 19 bill numbers in `vea_2026.csv` and 39 of 41 in `valcv_2026.csv` are in the 2026 file, and every LIS title matches the scorecard's subject (side by side in `data/samples/06_bill_text/2026_checks_output.txt`). The two misses are "HB30 (Governor's Amendment #10)" and "(#2)": HB30, the budget bill, is present, but budget amendments are not in these files.

### What changed versus 2024, in one table

| Question | 2024 | 2026 | Verdict changes? |
|---|---|---|---|
| House committee actions with named roll call (excluding "Left in") | 1,615 of 1,853 (87%) | 1,704 of 1,922 (89%) | No |
| House subcommittee actions with named roll call | 1,538 of 2,034 (76%) | 1,637 of 1,869 (88%) | No, slightly better |
| Senate committee actions with named roll call (excluding "Left in") | 1,920 of 1,971 (97%) | 2,308 of 2,309 | No |
| Senate subcommittee recommendations or votes | none | none (347 "Assigned ... sub:" lines, 0 recommendations) | No, still invisible |
| House subcommittee kills carry tally and names | all | all but one (see below) | No |
| Failed bills that end "Left in committee" | 514 of 868 | 458 of 780 | No |
| Structured field for where a bill died | committee only | committee, and subcommittee number on House assignment lines | Improves |
| Code sections amended as a field | yes (`Section.csv`) | **no: `Section.csv` is missing** | **Yes, for the worse** |
| Rosters have roles or dates | no | no | No |
| Subcommittee names | not in CSVs | yes (`SubCommittees.csv`) | Improves |
| Member and committee ids match 2024 | n/a | yes | No |

### Row 3: Committee and subcommittee votes

**Verdict unchanged: feasible with caveats.**

- House committee: the 218 actions without names are 216 "Continued to next session ... (Voice Vote)" and 2 "Reported" lines with no id. 465 "Left in" lines are not votes.
- House subcommittee: the 232 without names are "recommends continuing" (181), "recommends incorporating" (45), "recommends referring" (3), "recommends reporting" with no id (2) and one "recommends striking from the docket". These now say "(Voice Vote)" in the text.
- House subcommittee kills with a tally and named roll call: laying on the table 281 of 281, striking from the docket 65 of 66 (one voice vote), passing by indefinitely 15 of 15, failed to recommend 14 of 14.
- Senate committee: one action without names ("Failed to report ... with substitute", no id). 17 "Left in" lines.
- Senate subcommittees now have names and members (18 subcommittees, 86 membership rows) and 347 assignment lines, but still no recommendation or vote line. `Subdocket.csv` lists which bills were on a Senate subcommittee's docket and when.
- "Left in committee" among the 780 failed bills that were not carried over: 441 House, 17 Senate. Of the 441 House bills, 363 had an earlier subcommittee recommendation with a named roll call, 6 a recommendation without names, 24 were assigned to a subcommittee with no action recorded, and 48 were never assigned. So 78 (18%) have no named vote anywhere; it was about one in five in 2024. None of the 17 Senate bills has a vote.
- Vote.csv: 11,175 rows. By id: House subcommittee 1,904, House committee 2,087, Senate committee 2,537; the rest are floor and conference votes. 2,046 rows are a vote id with no member votes after it (1,341 start `VSV`; 630 are House committee or subcommittee ids). Of the vote ids that History.csv refers to, 15 lack names.

### Row 4: Bill history and referrals

**Verdict unchanged (feasible with caveats), with less text parsing needed.**

- `History_refid` is no longer only a vote id. "Referred to Committee" lines carry the committee id (`H14`; 3,868 of 4,216 lines), "Left in" lines carry it too (all 482), and House "Assigned ... sub:" lines carry the subcommittee number (`003`; 1,938 lines). Senate assignment lines have it blank. Other lines carry document ids (`26101997D`) or agenda ids (`5141`), so the column now mixes several kinds of id and must be read together with the description.
- Subcommittee vote ids give committee and subcommittee: `H14003V2610048` is House committee 14, subcommittee 003. `SubCommittees.csv` gives the name.
- There is still no action-type column. The manner of death still comes from the description text or from `Last_actid`.
- `Last_actid` codes are not the same as in 2024. "Failed to report" was 92 and is now 05. 94 is still "Left in" (922), 90 "Passed by indefinitely", 93 "Stricken from docket", 81 "Stricken at request of patron", 99 "Incorporated". 98 is still overloaded (House "Tabled" and governor actions). No code table was found.
- **`Failed` now overlaps `Carried_over`.** HB and SB counts: Passed 1,153; Failed only 780; Failed and Carried_over 429; three others. The 429 were continued in early 2026 and then show a last action "Left in Committee ..." dated 2026-11-17 in Bills.csv. In the 2024 file the two flags never overlapped. A tool should treat `Carried_over=Y` as "continued, then left in committee" and not as a second death.
- **History.csv is older than Bills.csv.** The History blob was last modified 2026-07-29 and its last action is dated 2026-06-29, so the 2026-11-17 "Left in Committee" lines are in Bills.csv only. The other files were modified 2026-12-17.
- Final history line of the 780 failed bills: Left in committee 458, Incorporated 83, Passed by indefinitely 81, Stricken 63, Tabled 30, Failed to report 17, Failed to pass from conference 17, about 31 others (floor defeats, or a trailing fiscal impact or "committee offered" line). As in 2024, the last line is not always the dispositive one.

Example (2026, non-procedural lines; date | description | id):

```
HB10  Failed=Y  Last_house_committee_id=H10  Last_actid=H1094
  12/19/2025 | H Referred to Committee on Finance | H10
  1/16/2026  | H Assigned HFIN sub: Subcommittee #2 | 002
  1/20/2026  | H Subcommittee recommends laying on the table (10-Y 0-N) | H10002V2610057
  2/18/2026  | H Left in Finance | H10
```

### Row 6: Bill text and summaries

**Verdict changes for Code sections; unchanged for summaries.**

- Summaries: available in bulk for 2026, as above.
- **Code sections: not a field in 2025 or 2026.** `SECTION.csv` returns 404 for both sessions under every spelling tried, although the site's file list still names it. No other 2026 CSV has Code sections. They would have to be parsed from bill titles or full text, or come from the API (not tested). Whether the file is gone for good or only missing could not be determined.
- Subjects: `CiBillSubjects.csv` has 110 rows covering 45 measures (8,925 rows in 2024). It cannot be used for topic clustering for 2026.
- Full text: still document ids in Bills.csv only. No bulk text file.

### Row 8: Committee rosters

**Verdict unchanged: feasible with caveats.**

- Still one snapshot, no chair or role field, no dates, in both `CommitteeMembers.csv` (464 rows) and `SubCommitteeMembers.csv` (577 rows).
- New: `SubCommittees.csv` gives subcommittee names (71 rows).
- Member ids: 120 ids appear in both the 2024 and 2026 `Members.csv`, and each belongs to the same person (H0350 has a different surname with the same first name and initial; assumed to be a name change, not confirmed). Three members who moved from House to Senate got new ids: H0381 to S0133, H0368 to S0134, H0334 to S0135. This matches the 2024 finding: stable within a chamber, new id on changing chamber.
- Committee ids: all 25 ids and names are identical to 2024.

### Format differences, 2024 legacy files versus 2026 blob files

- Blob names are case-sensitive and inconsistent: `BILLS.CSV`, `HISTORY.CSV`, `VOTE.CSV`, `DOCKET.CSV`, `SUBDOCKET.CSV`, `CIBillSubjects.csv`, `CIParentChildSubjects.csv`; the rest are mixed case as on the site's list (`Summaries.csv`, `Members.csv` and so on).
- Vote ids: House `H14V0011` became `H14V2610034`; House subcommittee `H1404V0002` became `H14003V2610048` (three-digit subcommittee); Senate committee `S12V0138` became `S2V1869` (committee number not zero-padded, while `Committees.csv` uses `S02`); House floor `HV0202` became a bare number (`2619969`); Senate floor is `SV1229`.
- Dates: `01/16/24` became `1/16/2026`.
- History.csv: header is unquoted; "Continued to 2025" became "Continued to next session"; voice votes are marked "(Voice Vote)"; new line types ("Placed on ... Agenda", "House subcommittee offered").
- Bills.csv: same 41 columns. `Patron_id` is zero-padded (`H0173`, was `H173`).
- Summaries.csv: `SUMMARY_TYPE` values are renamed ("Introduced" became "SUMMARY AS INTRODUCED") and there are now five types.
- Members.csv: `MBR_MBRID` column dropped; names are "First Last" (were "Last, First").
- Sponsors.csv: bill numbers not zero-padded; `PATRON_TYPE` is a running number per bill.
- Docket.csv and Subdocket.csv are populated (empty in 2024). SubCommittees.csv is new. Section.csv is missing.
- `scripts/lis_csv_analysis.py` needed three regular expressions widened for the new vote ids. Any parser written for 2024 needs the same care.

### Update frequency and licence

From https://help.lis.virginia.gov/data/index.asp:

- "All of these files are updated once an hour during Session. There is also a History.csv file that is updated once a day, overnight." Observed out of session: most blobs were modified at 00:00 GMT on the retrieval date, History on 2026-07-29.
- "Approved use: Download and retain copies of the official CSV data is approved in your own infrastructure for historical research, indexing, and updates."
- "Approved use: Transform CSV data into a searchable database displaying factual legislative information, such as bill numbers, sponsors, actions, voting records, etc, through a public-facing platform."
- "Request: Attribution is requested and to provide direct links to lis.virginia.gov (for bills, etc.)." "Request: Limit CSV download frequency accordingly."
- "Not Approved: Redistribute the original CSV files; instead please refer to the original source files at lis.virginia.gov/data-files."
- "you may consume the CSV files for commercial use". For the API: "At this time, only personal use is authorized."

No licence name (such as a Creative Commons licence) is given. The page footer says "Copyright Commonwealth of Virginia, 2024".

### Not verified

- 2025 was not downloaded or analysed.
- Why 429 carried-over bills are also marked failed. The 2026-11-17 date suggests an end-of-interim cutoff, but no LIS document was read that says so.
- Whether `Section.csv` will return.
- Whether the 2,046 Vote.csv rows with no member votes are voice votes or missing data.
- The API was not used. The public site's JavaScript was read only to get the exact CSV file names.

Samples: original 2026 files in `data/samples/06_bill_text/2026_csv/` and `data/samples/08_rosters/2026_csv/` (git-ignored); derived files named `2026_*` in `03_committee_votes/`, `04_bill_history/` and `06_bill_text/`. New script: `scripts/lis_2026_checks.py`.
