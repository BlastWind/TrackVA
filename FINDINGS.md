# Phase 0 findings

Retrieved 2026-12-17. This summary is followed by the four agents' findings files, unedited, each with its follow-up "Update" section. Paths are relative to the repo root. Every sample folder has a `SOURCES.md` with source URLs and the retrieval date.

## Verdict per dataset

| # | Dataset | Verdict | Deciding fact |
|---|---|---|---|
| 1 | Campaign contributions | Feasible with caveats, 2012 onward | No donor ID; 22 to 41% of repeat donors have two or more spellings; no itemized candidate contributions in the bulk files before 2012 |
| 2 | Donor industry tags | Feasible with caveats | 123 of the top 200 donors tagged with high self-assessed confidence (unchecked); about two thirds of top-donor dollars come from party and candidate committees with no industry |
| 3 | Committee and subcommittee votes | Feasible with caveats | 2026: named roll calls on 88 to 100% of committee and House subcommittee actions; Senate subcommittee votes never recorded; 2016 House kills were unnamed voice votes |
| 4 | Bill history and referrals | Feasible with caveats | Committee and a failed flag are structured; how a bill died needs the description text; action codes shift between years |
| 5 | News on funders | Feasible with caveats | 60 usable articles over ten PACs, 0 to 10 each, median 8; outlets name the sponsor, not the PAC |
| 6 | Bill text and summaries | Feasible with caveats | Full-session titles and summaries with no key for 2023 to 2026; the Code-sections file exists for 2024 but is missing for 2025 and 2026; HTML only before 2023 |
| 7 | Lobbying disclosures | Blocked | The filing database is behind a CAPTCHA; the older database is gone; no filing was read |
| 8 | Committee rosters | Feasible with caveats | Member ID is stable except on a chamber move; rosters have no roles or dates |
| 9 | Budget amendments | Feasible with caveats | Pages carry all fields; the keyless API returned no amendments; only member requests name a member |
| 10 | Address to district | Feasible | Census geocoder gives districts; Who's My Legislator returns the members for a coordinate, with no key (undocumented endpoint) |

## Verdict per feature

| Feature | Verdict | Why |
|---|---|---|
| Legislator votes and position scorecards | Feasible with caveats | Roll calls are there; labelling agreed with scorecards 32 of 34 times, but the test could not check pro versus anti within a topic (Part B) |
| Funding network | Feasible with caveats | 2012 onward; needs donor de-duplication, amendment de-duplication and a hand-built committee-to-legislator crosswalk |
| Where bills die | Feasible with caveats | Names who killed a bill in recent sessions; not for Senate subcommittees, bills left in committee with no vote (78 of 441 House cases in 2026), or 2016 House kills |
| Contested votes only | Feasible | Needs only roll calls |
| How campaign committees spend money | Feasible with caveats | Every payment is itemized with payee, date, amount and purpose; purpose is free text, so categories are our own labelling; no payee ID |
| Trace money through party and leadership committees | Feasible with caveats | About a third of House and Senate candidate dollars goes to other political committees; 86 to 89% of checkable transfers appear in the receiver's filings; links are name matches, never a committee code |
| Committee-donor overlap | Feasible with caveats | Most top-donor money has no industry without a second hop through party and leadership committees |
| Budget amendments | Feasible with caveats | Scrape; matching a request to what survived is approximate |
| Zombie bills | Feasible with caveats | Code sections amended are not available as a field for 2025 or 2026, so candidates must come from titles, text similarity, and companion and carry-over links |
| Funder agenda from news | Feasible with caveats | Works for well-covered groups; some trade PACs have no coverage; needs a reviewed PAC-to-sponsor mapping |
| Funder stake in a bill via lobbying filings | Blocked | Row 7 |
| Address front door | Feasible | Row 10 |
| Ten-year history | Feasible with caveats | Money from 2012; votes named reliably only in recent sessions; LIS bulk files from 2023, HTML before; LIS API is 2025 forward and personal use only |

## Part B: AI bill labelling

**Result: 32 of 34 scorecard judgments agreed (94%), and all 90 random control bills were labelled unrelated. The test is weak evidence, for the reasons below.**

Method. One proposition was written per scorecard. A separate model session per topic labelled about 300 bills pro, anti or unrelated from the LIS title and introduced summary alone, without access to any scorecard. Scorecard items outside the proposition, items scoring amendments, and two items with inconsistent marks were excluded before labelling. Companion bills sharing one scorecard row count once.

| Topic | Scorecard | Sessions | Scored judgments | Expected pro / anti | Agreement |
|---|---|---|---|---|---|
| Strengthen environmental protection | Virginia League of Conservation Voters | 2026 | 20 | 20 / 0 | 18 of 20 (90%) |
| Expand public employees' workplace rights and pay | Virginia Education Association | 2026 | 7 | 7 / 0 | 7 of 7 |
| Limit protections for and access to abortion and contraception | The Family Foundation | 2024, 2025 | 7 | 0 / 7 | 7 of 7 |

Full proposition and scope texts: `data/partB/blind/*_proposition.txt`. Score output: `data/partB/score_output.txt`.

The two disagreements:
- HB1439 / SB823 (2026), contract rules for residential solar sales. The group supports it; the model called it unrelated, as a consumer protection rule that neither expands nor restricts solar. Flagged as borderline when the key was written.
- HB153 / SB94 (2026), data centre siting. The model labelled HB153 pro and SB94 unrelated, because the two companions' introduced summaries describe different bills.

Kinds of bills the model gets wrong or cannot settle:
- **Bills that changed after introduction.** The model saw the introduced summary; the groups scored the bill as voted. Introduced summaries differ between companions in 12 of 23 scored pairs.
- **Bills whose effect on the topic is indirect.** Consumer rules for an industry, studies, general conscience acts, general labor law that may or may not reach public employers.
- **Summaries silent on the deciding fact.** For example a "health care facility" access bill whose summary does not say which facilities.
- **Scope rulings that move many bills at once.** One reading (general labor bills do not cover public employers unless they say so) decided about 20 labels in the public employees topic.

Why this is weak evidence:
- **Every topic's expected labels point one way.** Labelling every in-topic bill "pro" would score 100% on two topics. The test shows the model separates in-topic from unrelated and gets the direction right on highlighted bills; it does not show it can tell pro from anti within a topic.
- **Small samples.** Two topics have 7 scored judgments each.
- **Scope notes were written after reading the scorecards.**
- **Only two parts of the spectrum have bill-level scorecards from the same session**, and the Virginia Chamber publishes grades with no bill list.
- **The labeller is a model that may have seen these scorecards in training.**
- **The environment labeller called 152 of 319 bills pro**, 120 of them not on the scorecard. Nobody has checked those.

For the user: `data/partB/handcheck_50.csv` holds 50 labels with an empty column for your judgment (all disagreement rows, then a mix of agreements, non-scorecard pro and anti labels, and controls, in shuffled order). The file `handcheck_50.csv.strata.csv` says which is which; open it afterwards.

## Changes to the plan's assumptions

- **Money history starts in 2012, not 1999.** The 1999 to 2011 bulk folders have no itemized cash contributions to candidates and use a different format.
- **LIS bulk files are on `lis.blob.core.windows.net`, by HTTPS, not FTP**, updated hourly in session (history nightly). The 2026 history file was stale on the retrieval date.
- **LIS API:** session data from 2025 forward; "only personal use is authorized". Not used; no key.
- **Lobbying source confirmed** (Ethics Council) but unreachable by program.
- **Funder is better modelled as the real-world organization**, with PACs and spellings as aliases, plus a "controlled by" link from leadership PACs to legislators.

## Licence and privacy points

- LIS bulk CSVs: keeping copies, building a public searchable database and commercial use are approved; redistributing the original files is not. Original files are git-ignored here. `data/partB/blind/` holds LIS titles and summaries for about 900 bills as a derived test set.
- Campaign finance files contain donors' street addresses and filers' phones and emails. Raw files are git-ignored; saved samples drop those columns.
- Virginia Mercury, VPM and Virginia Business disallow AI training crawlers in robots.txt. A production news pipeline needs the user's decision.
- Three fetches left the approved site list by following redirects: one landing page on an Azure static site (from solutions.virginia.gov), the Family Foundation PDF on static1.squarespace.com, and a short URL created on the budget portal by its own spreadsheet button.

## Open items for the user

- Hand-check the 50 labels.
- Row 7: save about 20 lobbying filings by hand past the CAPTCHA, or ask the Ethics Council or VPAP for the data.
- Register an LIS API key if typed history events, roster roles or Code sections per bill are wanted; confirm whether personal-use terms fit the project.
- Decide whether the news pipeline is acceptable to the outlets.
- Hand-check the donor industry tags in `data/samples/02_donor_tags/donor_industry_tags.csv`.

---

# Phase 0, Part A - money side (rows 1 and 2)

Retrieved 2026-12-17. Hosts fetched: www.elections.virginia.gov, cfreports.elections.virginia.gov. Nothing else.

## Read this first: the bulk CSV itself was not sampled

The plan's source for row 1 is the "Dept. of Elections bulk CSV". It exists, but at
**https://apps.elections.virginia.gov/SBE_CSV/CF/** (the official reporting page links it as "Download Campaign Finance
Data - 1999 through present (CSV)"). That host was not on the allowed fetch list for this check, so it was not fetched.

What was sampled instead: the per-report XML the Department publishes for the same filings at
`https://cfreports.elections.virginia.gov/Report/ReportXML/{report_id}` (2012 to present). The filings are the same;
the file layout is not. So the answers on donor spelling, employer/occupation and recipient matching below are about
the underlying data and should carry over; the bulk CSV's **layout, size, column names, and 1999-2011 contents are
unverified**. One fetch of the SBE_CSV directory listing plus two monthly files would close that gap.

Other facts from the official page (https://www.elections.virginia.gov/candidatepac-info/reporting/):
- Reports viewable 2012 to present on cfreports; bulk CSV says 1999 to present. In the sample, the earliest report year
  on any of 200 committee pages was 2012, consistent with that.
- "Submitted reports and data feeds are updated daily starting at 5:15 p.m. and again at 12:05 a.m."
- No API is mentioned. The plan to replace the system is published
  (/media/formswarehouse/campaign-finance/comet/Report-on-the-Plan-to-Replace-CF-systems-FINAL.pdf; not read).
- Independent expenditure reports are a separate feed, July 1, 2025 onward (cfreports.elections.virginia.gov/IE).

## Row 1 - Campaign contributions

**Verdict: feasible with caveats.**

### Sample
- 11,398 itemized contribution lines from 362 reports of 61 General Assembly candidate committees.
- 2025: 5,627 lines, 170 reports, 33 committees, $13.76M. 2015: 5,771 lines, 192 reports, 28 committees, $4.09M.
- Not random: committees named "... for Delegate" / "... for Senate", alphabetical; 2015 capped at 200 of 297 reports.
  Includes losing candidates. Details in the sample folder's SOURCES.md.
- Files: `data/samples/01_contributions/contributions_2025_house_senate_sample.csv`,
  `contributions_2015_house_senate_sample.csv`, `example_report_2025.xml`, `example_report_2015.xml`,
  `ContributionReport.xsd`, `committees_sampled.csv`.

### Is the same donor spelled consistently? No.
There is **no donor ID** anywhere in the report XML (the schema has none). Each committee types the donor name itself.
- After a crude normalizer (lowercase, strip punctuation and words like Inc/LLC/PAC/Virginia), among donors appearing
  2+ times, 22% (228 of 1,029) in 2015 and 16% (163 of 1,008) in 2025 still had two or more raw spellings. This
  undercounts: it only sees variants the normalizer already managed to merge.
- Examples (2025): "Dominion Energy Inc. PAC Virginia" / "Dominion Energy Inc. Political Action Committee" /
  "Dominion Energy Inc. PAC - Virginia" / "Dominion Energy" / "Dominion Energy Political Action Committee";
  six spellings of "Elevance Health, Inc."; "Virginia Sheriffs' Association PAC" with straight, curly and no apostrophe.
- Examples (2015): "Dominion PAC" / "Dominion Political Action Committee - VA" / "Dominion PAC of Virginia";
  "Hunton & Williams" / "Hunton & WIlliams" / "Hunton and Williams" / "Hunton Williams".
- Variants the normalizer did NOT merge, visible inside the top-200 list: at least 16 pairs, e.g. "Emily's List" vs
  "Emilys List"; "Dominion PAC" vs "Dominion Energy Inc. Political Action Committee"; "WinVA" vs "Win Virginia PAC";
  "Virginia Beer Wholesalers Association PAC" vs "Virginia Beer Wholesalers Assoc."; "Hunton & Williams" (2015) vs
  "Hunton Andrews Kurth LLP" (2025, firm renamed); "House Republcian Campaign Committee" (typo).
- Near-collisions that must NOT be merged: "Dominion PAC" (utility) vs "Dominion Leadership Trust PAC" (a leadership
  PAC by name).
- The individual/organization flag is sometimes wrong: "SEIU COPE" appears both as an organization and as an
  individual with employer "SEIU". Joint donors appear as one person ("Dan & Judy" Johnson).
- Same story in both periods; 2025 is slightly cleaner, not different in kind.

Consequence: Funder as a noun needs an entity-resolution step and a maintained alias table. This is the largest piece
of work on the money side, and it is what VPAP's cleaning provides.

### Are employer and occupation filled in?
Filled, yes. Informative, about half the time. ("Informative" = not blank and not one of: n/a, none, not employed,
retired, self, self-employed, homemaker, student, unknown. Those are legitimate answers but carry no industry.)

| | 2015 | 2025 |
|---|---|---|
| Individuals: employer non-blank | 99.0% | 100.0% |
| Individuals: employer informative | 51.0% | 44.1% |
| Individuals: occupation non-blank | 99.5% | 100.0% |
| Individuals: occupation informative | 61.4% | 49.1% |
| Organizations: "type of business" non-blank | 99.9% | 99.8% |
| Organizations: type of business is only a generic word ("PAC", "Political Action Committee", "Campaign Committee"...) | 40.5% | 32.4% |
| Share of itemized dollars coming from organizations | 65.5% | 86.8% |

- Individuals have both `NameOfEmployer` and `OccupationOrTypeOfBusiness`; organizations have only the latter.
- The business text for one donor varies by who typed it. Altria Client Services in 2025: "Tobacco Manufacturing",
  "Financial Services", "Consumer products", "PAC", "Finance". Comcast: "TV Cable", "Entertainment", "Utilities",
  "Telecommunications". So the field is a hint, not a code.
- Most of the money in this sample comes from organizations, where employer does not apply, so the weak individual
  employer data matters less for dollars than for donor counts.

### Can recipients be matched to legislators? Yes, with a hand-built crosswalk.
- Every report header carries a stable `CommitteeCode` (e.g. CC-13-00114; the middle digits are the registration
  year), `CommitteeName`, `OfficeSought`, `District` and `ElectionCycle`. The cfreports committee list also shows the
  candidate's name next to each committee. All 200 committees examined had a code and a candidate name; no report in
  the sample had a blank district.
- There is **no legislator ID** shared with LIS. The link has to be made on candidate name + chamber + district.
- `OfficeSought` and `District` are free text on some reports. 2025 spellings of the House: "Member, House Of
  Delegates", "House of Delegates", "Delegate", "House of Delegate", "House of Delegtes". Districts are mostly
  "House Of Delegates - 59th District" but also "89", "002", "02", "86 HD". Eight 2015 reports have "0.00" as the office.
- District numbers changed with the 2021 redistricting, so a 2015 district number is not the same seat as 2025.
- A committee code follows the committee, not the person: a legislator who moves from House to Senate may open a new
  committee or rename the old one (not measured here).
- Committee type is available as a search filter (Candidate Campaign Committee, PAC, Political Party Committee,
  Out of State Political Committee, Referendum, Inaugural), which helps classify recipients and donors.
- With 140 seats, a one-time manual crosswalk from committee code to legislator is small. Not checked: whether the
  bulk CSV has a committee/candidate lookup file that already does this.

### File layout, size, history, format drift
- XML per report, one schema (`ContributionReport.xsd`) for both periods; the 2015 and 2025 files parse with the same
  code. Schedules: A cash contributions, B in-kind, C other receipts, D expenditures, E/F loans and debts, G/H totals.
- Size: 362 report XMLs were 24 MB including cached pages; a busy committee's quarterly report is 50 KB to 1 MB.
- cfreports lists about 11,200 committees (1,121 result pages of 10). Fetching per report at 1 request/second is fine
  for a sample and slow for everything; the bulk CSV is the right source for the full build.
- Amendments: about 23% of sampled lines sit in amended reports. An amended report replaces the original for the same
  period, so a loader must keep only the latest version per committee and period. (Done here; no line appeared in two
  reports. 71 exact duplicate lines remain inside single reports, which may be genuine repeat gifts.)
- Only itemized donors (over $100 aggregate) have lines; smaller gifts appear as a count and total per report.
- Earliest data on cfreports is 2012. 1999-2011 exists only in the bulk CSV (unverified).

## Row 2 - Donor industry tags

**Verdict: feasible with caveats.** A model can tag most of the money; the hard cases need a human-reviewed table.

### What was tagged
Top 200 donors by total itemized amount across both sample years combined (61 committees, 2015 + 2025). These 200
account for $14.0M of the $17.8M in the sample. This is the top 200 *of this sample*, not of all General Assembly
giving. Tagged by the model from name + employer + occupation/business text only; no lookups.

Files: `data/samples/02_donor_tags/donor_industry_tags.csv` (has an empty `hand_check` column),
`tags_by_rank.txt`, `top200_donors_untagged.csv`.

Industry list (22): Party & caucus committees; Candidate & leadership committees; Ideological & single-issue groups;
Energy, utilities & mining; Health care; Finance, insurance & banking; Real estate & construction; Lawyers & law
firms; Labor unions; Alcohol & beverages; Tobacco; Gambling & casinos; Technology & telecom; Transportation & auto;
Agriculture, food & fishing; Retail, hospitality & consumer services; Manufacturing & defense; Public sector &
government employees; General business & consulting; No industry (retired / not employed); Other; Unknown.

### Result (self-assessed, no ground truth)
| Confidence | Donors | Dollars |
|---|---|---|
| High | 123 (61.5%) | $11.79M (84%) |
| Medium (ambiguous, defensible either way or relies on recall) | 49 (24.5%) | $1.49M (11%) |
| Low (cannot tell from the record) | 28 (14%) | $0.73M (5%) |

**These are the tagger's own confidence labels, not an accuracy rate.** Nobody has checked them. "High" means the
name or business text states the industry; it does not mean verified. The honest number comes from the user
hand-checking the CSV; a random 50 would be enough to estimate it.

### The bigger finding: most top-donor money is not from an industry at all
| Kind | Donors | Dollars |
|---|---|---|
| Party & caucus committees | 12 | $6.73M |
| Candidate & leadership committees (one politician's committee giving to another) | 28 | $2.67M |
| Ideological & single-issue groups | 24 | $0.83M |
| Everything with an economic industry | 114 | $3.10M |
| No industry / unknown (individuals and generic PACs) | 22 | $0.67M |

About two thirds of the top-200 dollars are transfers from party, caucus, candidate and leadership committees. These
are easy to label as a type, but they say nothing about industry. To show "who funds them" honestly, the tool would
have to trace those committees' own donors (a second hop), or present them as pass-throughs. The committee-donor
overlap feature only works on the remaining economic-industry slice.

### Which donors are hard
- **Individuals with no informative employer** (20 of 44 individuals are low confidence): "Not Employed", "Retired",
  "Self". No industry can be inferred from the record. They are 15 of the top 200 by count but only $0.27M.
- **Generic-named PACs** (8 organizations low): "Moving Mountains PAC", "Secure Progress", "Liberty Now",
  "Strong Start PAC". Business field says "PAC". Needs the PAC's own statement of organization or its donor list.
- **Leadership PACs**: identifiable as a type when "Leadership" or "Majority Leader" is in the name, but the sponsor
  is not in the record, and names mislead ("Dominion Leadership Trust PAC" is not the utility).
- **Acronyms**: "VADPAC", "VCDL PAC", "Virginia CUPAC", "RSLC PAC", employer "SAS", employer "RPV". Tagged from
  recall, marked medium or low.
- **Two-category businesses**: Amazon (retail or tech), Comstock Hospitality (hospitality or real estate), road
  builders (construction or transportation), law firms that also lobby. The fix is a rule, not better data.
- **Party committees**: easy.
- Individuals who are themselves officeholders or party staff (occupation "Delegate", employer "RPV") need a rule.
- Candidates' own money is not flagged in the record and was not separated here.

### What would make this solid
1. An alias table (row 1) first; tags attach to the resolved entity, not the raw string.
2. Tag the top few hundred organizations once and have a person review them; they carry most of the dollars.
3. For generic PACs and leadership PACs, use their own filings on cfreports (statement of organization, their donors).
4. VPAP's industry coding would replace steps 1-3. That is a question for the user to put to VPAP; nothing from
   vpap.org was fetched.

## Not verified
- The bulk CSV at apps.elections.virginia.gov/SBE_CSV/CF/: layout, columns, size, whether it has donor or candidate
  IDs, 1999-2011 coverage, format changes over time.
- Whether the sample is representative of all 140 seats (61 committees, name-pattern selected, mostly House).
- Tag accuracy (self-assessed only).
- The contents of the system-replacement plan PDF, and when formats will change.
- Any 2016 or 2026 data; the two periods used were 2015 and 2025.

## Update: bulk CSV (apps.elections.virginia.gov)

Retrieved 2026-12-17. Host fetched: apps.elections.virginia.gov only (192 listing pages, 11 data files, 172 MB).
Scripts: `scripts/sbe_listing.py`, `scripts/flatten_bulk_cf.py`, `scripts/bulk_cf_extra.py`, and the existing
`scripts/analyze_contributions.py` run unchanged on the flattened output. Sources in the sample folder's SOURCES.md.

**Row 1 verdict: unchanged, feasible with caveats, for 2012 to present. One new limit: the bulk directory does not
contain itemized cash contributions to candidates before 2012.** "1999 through present" is true only for PACs and
party committees, and for candidates' in-kind gifts and totals.

### 1. Directory layout
- https://apps.elections.virginia.gov/SBE_CSV/CF/ is a plain file listing. 191 folders, 2,001 files, 2.47 GB. No readme,
  schema or data dictionary anywhere (root has folders only; `readme.txt` is 404). Full listing saved as
  `bulk_directory_listing.csv`.
- **1999 to 2011: one folder per year** (`1999/` ... `2011/`), 17 files each, last written October 2018 (a frozen
  export of the old system). Files: `ScheduleB.csv` ... `ScheduleI.csv` for candidates and `ScheduleA_PAC.csv` ...
  `ScheduleI_PAC.csv` for everyone else. **There is no candidate `ScheduleA.csv` in any of the 13 folders** (confirmed
  404 for 2005 and 2011) and no report header file. 2000 names one file `Schedule B.csv` with a space.
  Year folders are 1.5 MB (2000) to 101 MB (2004); 485 MB in total.
- **March 2012 to December 2026: one folder per month** (`2012_03/` ... `2026_12/`, 178 folders, none missing), 10 files
  each: `Report.csv` (one row per report version) and `ScheduleA.csv` ... `ScheduleI.csv`. Candidates, PACs and parties
  share the same files. January and February 2012 do not exist.
- A monthly folder holds reports by **SubmittedDate** month, not by the period covered. 2025_10 contains a 2023
  report amended in October 2025.
- Typical sizes, monthly: `ScheduleA.csv` median 1.5 MB, mean 7.3 MB, largest 80 MB (2022_03; 2025_10 is 79 MB).
  `Report.csv` median 0.5 MB, largest 6.3 MB. Whole folder median 4.1 MB, largest 94 MB. Nothing is over 150 MB.
- Every 2012+ file shows today's date as last modified, so all 1,780 monthly files are rewritten daily. File dates
  cannot be used to find what changed.

### 2. What was downloaded
2025_07 and 2025_10, 2015_07 and 2015_10 (`Report.csv` + `ScheduleA.csv` each), and 2005 (`ScheduleA_PAC.csv`,
`ScheduleB.csv`, `ScheduleH.csv`). Two months per year were taken instead of one so that amendments could be seen
across folders.

| | 2015 (2 folders) | 2025 (2 folders) |
|---|---|---|
| Report versions | 6,229 | 10,292 |
| Logical reports after keeping the latest version | 5,831 | 9,585 |
| Schedule A lines read | 74,047 | 393,711 |
| Lines kept (latest versions) | 67,719 | 353,491 |
| of which House/Senate candidate committees | 20,848 lines, 240 committees, $22.7M | 25,175 lines, 234 committees, $56.5M |

The 2025 total is dominated by three filers: ActBlue Virginia (109,234 lines) and two candidates for Governor (104,183
and 78,027 lines).

### 3. Answers for the bulk files

**Columns, 2012+**
- `Report.csv` (39): ReportId, CommitteeCode, CommitteeName, CommitteeType, CandidateName, IsStateWide,
  IsGeneralAssembly, IsLocal, Party, FecNumber, ReportYear, FilingDate, StartDate, EndDate, AddressLine1-3, City,
  StateCode, ZipCode, FilingType, IsFinalReport, IsAmendment, AmendmentCount, SubmitterPhone, SubmitterEmail,
  ElectionCycle, ElectionCycleStartDate, ElectionCycleEndDate, OfficeSought, District, NoActivity,
  BalanceLastReportingPeriod, DateOfReferendum, SubmittedDate, AccountId, DueDate, IsXmlUpload, ReportUID.
- `ScheduleA.csv` (22): ReportId, CommitteeContactId, FirstName, MiddleName, LastOrCompanyName, Prefix, Suffix,
  NameOfEmployer, OccupationOrTypeOfBusiness, PrimaryCityAndStateOfEmploymentOrBusiness, AddressLine1, AddressLine2,
  City, StateCode, ZipCode, IsIndividual, TransactionDate, Amount, TotalToDate, ScheduleAId, ScheduleId, ReportUID.
- Join on ReportId: every Schedule A line in the four folders had its header in the same folder's `Report.csv`.
- `Report.csv` carries the filer's phone number and email. Drop them on load.

**Columns, 2005**
- `ScheduleA_PAC.csv` (33, header and line in one row): COMMITTEE_CODE, COMMITTEE_ID, COMMITTEE_TYPE_CODE,
  COMMITTEE_NAME, REPORT_YEAR, DATE_RECEIVED, DATE_ACKNOWLEDGED, FILING_STATUS, FILING_TYPE, ELECTION_YEAR,
  OFFICER_POSITION, LASTNAME, FIRSTNAME, MIDDLENAME, SCHED_ID, ENTITY_NAME, ENTITY_ADDRESS, ENTITY_CITY, ENTITY_STATE,
  ENTITY_ZIP, ENTITY_OCCUPATION, ENTITY_PLACE_OF_BUSINESS, TRANS_TYPE, TRANS_DATE, TRANS_AMNT, TRANS_AGG_TO_DATE,
  ENTITY_EMPLOYER, Report_Due_Date, Report_Code, REPORT_DATE, REPORT_ENDING_DATE, Filing_Source_Type, Amended_Count.
- `ScheduleB.csv` (33, candidates' in-kind): "Committee Code", "Committee Name", "Report Year", "Report Due Date",
  "Report Code", "Report Start Date", "Report Ending Date", "Fling Source Type", "Filing Type", "Amended Count",
  "Date Received", "Filing Status", "Officer Position", "Last Name", "First Name", "Middle Name", "Office Code",
  "Office Sub Code", "Party", "Entity Name", "Entity Address", "Entity City", "Entity State", "Entity Zip",
  "Entity Occupation", "Entity Place Of Business", "Trans Type", "Trans Date", "Trans Amount", "Trans Agg To Date",
  "Trans Value Basis", "Trans Service Or Goods", "Entity Employer".

**Donor ID: no global one. Committee ID: yes.**
- `CommitteeContactId` exists on every 2012+ line, but it is the receiving committee's own address-book entry. Of
  about 22,500 (2015) and 16,500 (2025) IDs, exactly one was used by more than one committee. The same donor gets a
  different ID at each committee: "Hunton Andrews Kurth LLP", spelled identically, has 39 IDs in the 2025 folders;
  "HCA for Good Government" has 45 in 2015. It helps only to follow one donor inside one committee across reports.
- The 2005 files have no donor ID. Donor name is one field (`ENTITY_NAME`, often "LAST FIRST M"), with no
  individual/organization flag.
- `CommitteeCode` is on every report row (none blank), same codes as cfreports: CC-, PAC-, PP-, OSPC-, RC- plus
  two-digit registration year. 2005 uses older codes ("CC980274" for candidates, "91-108" for PACs), so pre-2012
  committees do not join to 2012+ committees by code.

**Employer and occupation fill rates** (same "informative" definition as above)

| House/Senate candidate committees | 2015 bulk | 2025 bulk | 2015 XML sample | 2025 XML sample |
|---|---|---|---|---|
| Individuals: employer non-blank | 98.9% | 99.6% | 99.0% | 100.0% |
| Individuals: employer informative | 56.1% | 38.2% | 51.0% | 44.1% |
| Individuals: occupation non-blank | 99.3% | 99.7% | 99.5% | 100.0% |
| Individuals: occupation informative | 65.1% | 43.9% | 61.4% | 49.1% |
| Organizations: type of business non-blank | 98.9% | 97.8% | 99.9% | 99.8% |
| Organizations: only a generic word | 31.8% | 34.1% | 40.5% | 32.4% |
| Share of itemized dollars from organizations | 74.5% | 85.9% | 65.5% | 86.8% |

- Same picture on four to eight times as many committees: the fields are filled, and about half or less carry an
  industry. The "generic word" row uses a word list rebuilt for this check (the earlier list was not saved in a
  script), so that row is approximate.
- All committees, not just House/Senate: individuals' employer informative 55.5% (2015) and 24.2% (2025); the 2025
  figure is pulled down by the three very large filers.
- 2005 PAC file: employer non-blank 95.2%, informative 92.9%; occupation 99.3% / 98.3%. Most of those lines are
  payroll-deduction PACs listing their own employees, so this says little about candidate donors.

**Is the same donor spelled consistently? No, and worse than the XML sample showed.**
Same normalizer, same script. Among donors appearing 2+ times in House/Senate candidate committees: **41% (1,186 of
2,922) in 2015 and 22% (843 of 3,773) in 2025** had two or more raw spellings (XML sample: 22% and 16%). The rate is
higher because more committees are typing the same names (240 and 234 committees here, 28 and 33 there), so the
earlier numbers were a floor. Examples: six spellings each of "Dominion Energy Inc. PAC", "Altria Client Services",
"DoorDash", "Virginia Automobile & Truck Dealers PAC" (2025); "Branch Banking & Trust", "Dominion PAC", "Realtors
PAC" (2015). The business text for one donor still varies by committee (Comcast, Altria, Sheetz).

**Amended reports**
- Every version of a report is its own row in `Report.csv` with its own ReportId; `IsAmendment` and `AmendmentCount`
  (0 = original, up to 18 seen) say which. All versions of one report share a **`ReportUID`**.
- **Superseded versions are not removed, and their Schedule A lines are all still there.** In the two 2025 folders,
  40,220 of 393,711 lines (10%) belong to superseded versions; 6,328 of 74,047 (9%) in 2015. Loading without
  de-duplication double-counts.
- To keep the latest: group by ReportUID, keep the highest AmendmentCount, and keep only Schedule A lines whose
  ReportId is that one. This has to be done across all folders, because an amendment sits in the folder for the month
  it was submitted: 552 amended reports in the 2025 folders (261 in 2015) had no earlier version in the folders
  sampled, and amendments reached back to 2019 periods.
- Do not group by committee + period dates instead of ReportUID: many separate reports share the same dates (for
  example several large-contribution reports on one day).
- After de-duplication, 36% (2025) and 19% (2015) of House/Senate lines sit in amended reports (XML sample: 23%).
- No ReportId appeared in two of the sampled folders. An original first filed in July 2024 appears in 2025_07 with a
  SubmittedDate one minute before its amendment, so a report can apparently move folders when amended. Not confirmed
  (2024_07 was not downloaded). A loader should key on ReportId and reload every folder each time.
- 2005: no report ID or UID. `Amended_Count` and "Filing Type" (R/A) are on every line; 196 of 894 committee +
  report-code groups in the PAC file had more than one version present. Keep the highest Amended_Count per
  committee code + report code.
- `FilingType` is "Report", "Large Contribution Report" or (2025) "Large Expenditure Report". Large-contribution
  reports are about 1 to 2% of lines. Only some of their lines could be matched to a regular report in the same
  extract (103 of 545 for 2025 House/Senate), which is expected when the regular report is filed in a later month;
  whether they always repeat, and so must be excluded, is not settled by this sample.

**Recipient matching to legislators**
- `Report.csv` gives, per report: CommitteeCode, CommitteeName, CommitteeType, **CandidateName**, Party, OfficeSought,
  District, ElectionCycle. Candidate name was present on every candidate-committee report. This is the
  committee-to-candidate lookup the earlier section said was unchecked: it exists, inside `Report.csv`. There is no
  separate committee file and still no legislator ID shared with LIS.
- **`IsGeneralAssembly` cannot be relied on.** In 2015 it is True for House and Senate candidates. In both 2025
  folders it is never True; all 1,940 reports whose office text mentions Delegates or Senate are flagged IsLocal.
- OfficeSought and District are the same free text as in the XML: 21 spellings of the two chambers in 2015, 24 in
  2025; districts as "House Of Delegates - 34th District", "88", "002", "6th", "86 HD", "Reston". Office is "0.00" on
  58 and blank on 54 of the 2015 House/Senate reports (found only through the flag); district blank on 54 (2015) and
  3 (2025) of about 1,200.
- CandidateName is free text with titles ("Mr. Thomas Cole Wright Jr", "Mrs Jeion  Ward"). One committee code had two
  candidate-name spellings per year; 5 (2015) and 13 (2025) codes had more than one committee name.
- 2005 is cleaner for this purpose: "Office Code" (HOD, SEN, GOV, LG, AG), "Office Sub Code" (district number),
  "Party", and the candidate's name in separate columns.
- So: yes, recipients can be matched, by the same hand-built crosswalk as before (candidate name + chamber +
  district), now with party and candidate name available in bulk.

**Format differences between 2005, 2015 and 2025**
- 2015 and 2025 are identical in layout: same columns, same order, all fields quoted, CRLF, dates as
  "2015-10-01 14:56:11.990000000" in `Report.csv` and "09/01/2015" in `ScheduleA.csv`. One loader handles both.
- 2012+ files are **Windows-1252, not UTF-8** (curly apostrophes, the registered-trademark sign); reading them as
  UTF-8 fails. A few rows are broken by unescaped quotes in names: 4 Schedule A rows in 2015, 1 report row in 2025_07.
  New values appear over time (filing type "Large Expenditure Report"; "Out Of State" in two capitalizations).
- 2005 is a different system: one row carries both header and line; different column names, and the candidate and
  PAC files do not even share a naming style (quoted "Committee Code" with a UTF-8 byte-order mark vs unquoted
  COMMITTEE_CODE without); no report ID; no individual flag; a single name field; coded values (committee type 2, 3,
  5, 6; status T, L, R) with no key published. In `ScheduleA_PAC.csv` every date but those in the first row is an
  **Excel serial number** (38454 = 4/12/2005); `ScheduleB.csv` has normal dates.
- Amounts parsed cleanly in all files; no negative amounts in the 2012+ sample.

### 4. Do the XML-based answers carry over?
**Yes.** For every report present in both sources (56 reports from 2015 and 68 from 2025; 4,158 lines) the Schedule A
amounts were identical line for line, and the header fields compared (committee code, office, district, cycle, period,
amendment flag) matched. The bulk CSV is the same data as the XML, flattened.

| Earlier finding | In the bulk CSV |
|---|---|
| No donor ID; names typed by each committee | Holds. A committee-scoped contact ID exists and does not help across committees. |
| 22% / 16% of repeat donors have variant spellings | Understated. 41% / 22% on the larger sample. |
| Employer/occupation filled, about half informative | Holds; 2025 is somewhat lower (38% / 44%). |
| Committee code, office, district on every report; free text | Holds. Candidate name and party are also there. The General Assembly flag is unusable for 2025. |
| No legislator ID; crosswalk by hand | Holds. |
| Amended report replaces the original; keep the latest | Holds, and the bulk keeps every old version with its lines, so de-duplication by ReportUID is required. |
| One format for 2015 and 2025 | Holds for 2012+. |
| "1999-2011 exists only in the bulk CSV" | **Only partly.** No itemized cash contributions to candidates exist there for 1999-2011. |
| "about 23% of lines sit in amended reports" | 19% (2015) and 36% (2025) on this sample. |

Row 2 is not affected, except that an alias table will have more variants to absorb than the XML sample suggested.

### Size of a full load (from the directory listing only)
| Scope | Files | Bytes |
|---|---|---|
| Everything, 1999 to 2026 | 2,001 | 2.47 GB |
| 2012_03 to 2026_12, all schedules | 1,780 | 1.99 GB |
| What row 1 needs: `Report.csv` + `ScheduleA.csv`, 2012+ | 356 | 1.43 GB |
| Same plus in-kind (`ScheduleB.csv`) | 534 | 1.46 GB |
| 1999 to 2011, all files | 221 | 0.49 GB |
| 1999 to 2011, contributions only (`ScheduleA_PAC`, `ScheduleB`, `ScheduleB_PAC`) | 39 | 0.23 GB |

- All Schedule A files 2012+ total 1.29 GB. At the 230 bytes per line measured in 2025_10 that is roughly 5.6 million
  lines before removing superseded versions (an estimate, not a count).
- At one request per second the 356 files are a few minutes of requests plus transfer time. Because every file is
  rewritten daily and amendments land in new folders, the simple design is a full re-download (1.4 GB) on a schedule,
  de-duplicated by ReportId and ReportUID.

### Not verified
- **Where pre-2012 candidate cash contributions are.** They are not in this directory. Whether the Department has them
  elsewhere was not checked.
- Whether a report really moves between monthly folders when amended, and whether any ReportId appears in two folders
  across the full set (none did in the four sampled).
- Whether large-contribution-report lines always reappear in a regular report.
- The meaning of the 2005 codes (committee type, filing status, source type); no key is published in the directory.
- Schedules B to I for 2012+ and all years other than 2005, 2015 and 2025 were not opened; "no format change within
  2012+" rests on two years, two months each.
- 2005 candidate committees were seen only through in-kind (B) and summary (H) files.
- The line-for-line match with the XML covers amounts and six header fields on 124 reports, not every column.

## Update: expenditures (Schedule D and others)

Retrieved 2026-12-17. Host fetched: apps.elections.virginia.gov only (11 files, 24.5 MB). Scripts:
`scripts/bulk_expenditures.py`, `scripts/bulk_schedule_peek.py` (both reuse `flatten_bulk_cf.py`; the first also
reuses the donor-name normalizer in `analyze_contributions.py`). Samples:
`bulk_expenditures_2015_house_senate_sample.csv` and `..._2025_...` in `data/samples/01_contributions/`. Same folders
as the contributions check: 2015_07 + 2015_10, 2025_07 + 2025_10.

**Verdicts**
- **How campaign committees spend their money: feasible with caveats.** Every itemized payment has a payee, date,
  amount and a filled-in purpose. The purpose is free text, so any category is our own labelling, and payees have no
  shared ID.
- **Trace money through intermediary committees: feasible with caveats.** A third of House/Senate candidate dollars
  goes to other political committees, and 86 to 89% of the transfers that could be checked show up in the receiver's
  Schedule A. But the receiving committee is recorded as a typed name only, never a committee code, so every link is
  a name match.

Weak points first:
- No data dictionary exists. What each schedule and code means below is read off the column names and rows, not
  from documentation. (The form instructions are on www.elections.virginia.gov, which was not on the approved list.)
- Two months per year were sampled. Totals are for reports submitted in those months, not for a year or an election.
- The category table and the "is this payee a political committee" test are keyword rules written for this check.
  Nobody has hand-checked them against a sample. The sample files carry them in columns prefixed `our_`.
- Only a committee that filed in the same sampled folders can be matched by name, so the matched share is a floor.

### 1. What each schedule holds (2025_07, one month, all filers)

| File | Rows | What it is (read from the columns) |
|---|---|---|
| ScheduleA | (see above) | Itemized cash contributions. |
| ScheduleB | 833 | In-kind contributions received: donor, amount, `ValuationBasis` (actual cost / fair market value), `ProductOrService`. |
| ScheduleC | 402 | Other receipts: bank interest, vendor refunds, rebates (`ReceiptType`, free text, 108 distinct values). |
| **ScheduleD** | 19,871 | **Itemized expenditures.** Confirmed: see below. |
| ScheduleE | 427 | Loans: lender and co-borrower, `TransactionType` R (226) or P (201), `LoanBalance`. Presumably R = received and P = payment; not documented. Loan repayments are money out and are here, not in D. |
| ScheduleF | 2,952 | Debts still unpaid at the end of the period (`PurposeOfObligation`, blank on 95% of rows). The amounts ($91.3M) equal Schedule H's `TotalUnPaidDebts`, so this is a standing balance repeated on each report, not money paid out. Do not sum it across reports. |
| ScheduleG | 2,902 | One row per report: totals of A, B, unitemized contributions, C, D and loans. |
| ScheduleH | 2,902 | One row per report: the summary page (beginning balance, receipts, payments, ending balance, unpaid debts, cycle-to-date totals). |
| ScheduleI | 8 | Surplus funds paid out, apparently when a committee closes: payee, amount, `TypeOfDisposition` (free text, for example "surplus to another committee"). Money out, to other committees among others; tiny ($50,544 in the month). |

- Schedule D is complete for expenditures: for all 1,298 reports with expenditures in 2025_07, the D lines add up to
  the report's own `ScheduleDTotal` in Schedule G to the cent ($27,234,572). There is no "unitemized expenditures"
  column; every payment is a line.
- Money out is therefore D (spending and transfers) + E type P (loan repayments; Schedule H `LoansPaidTotal` is
  $586k for the month) + I (surplus, $51k). Contribution refunds are ordinary D lines whose purpose says "refund"
  (30 lines in 2015, 100 in 2025, House/Senate).

### 2. Schedule D for House/Senate candidate committees

| | 2015 (2 folders) | 2025 (2 folders) |
|---|---|---|
| D rows read, all filers | 47,303 (plus 9 unparseable) | 57,453 (plus 3 unparseable) |
| Rows kept, latest versions, all filers | 42,586 | 51,152 |
| House/Senate candidate committees | 17,247 lines, 276 committees, $23.7M | 19,348 lines, 274 committees, $57.5M |

**Columns (20):** ScheduleDId, ReportId, CommitteeContactId, FirstName, MiddleName, LastOrCompanyName, Prefix, Suffix,
AddressLine1, AddressLine2, City, StateCode, ZipCode, IsIndividual, TransactionDate, Amount, AuthorizingName,
ItemOrService, ScheduleId, ReportUID. Joins to `Report.csv` on ReportId (2 of 104,756 rows had no header).

- Payee name, address, date, amount: present on 99.2 to 100% of lines in both years. No unparseable dates or amounts,
  no negative amounts, every date inside its report period. 19% (2015) and 12% (2025) of payees are individuals.
- `AuthorizingName` is the person who approved the payment (99.4% / 100% filled). `ScheduleId` is always blank.
- **Purpose is `ItemOrService`: free text, not coded.** Filled on 100% of lines; 3,639 distinct values in 2015 and
  3,384 in 2025 after case-folding, up to 213 characters. Uninformative (blank or a single generic word such as
  "expense", "services", "fees", "reimbursement"): **1.9% of lines and 0.1% of dollars in 2015; 3.1% of lines and
  0.7% of dollars in 2025.** Most common values: "contribution", "office supplies", "postage", "consulting",
  "advertising", "processing fee", "payroll", "donation".
- Informative is not the same as specific. "Media", "advertising" or "campaign services" paid to a firm says what
  kind of spending it was, not where the firm then placed the money.

**Payee ID: none that works across committees.** `CommitteeContactId` is filled on only 69% (2015) and 56% (2025) of
lines, and no ID was used by more than one committee (0 of 6,249; 0 of 4,838). One large vendor's name group carries
64 different IDs in 2025. Same limit as the donor side.

**Payee spelling.** Same grouping key and normalizer as the donor measure: of payees appearing 2+ times, **13% (285
of 2,120) in 2015 and 18% (324 of 1,779) in 2025** had two or more raw spellings. Lower than donors (41% and 22%),
but the vendors shared by many committees vary most: 10 to 13 spellings of one voter-file vendor, 5 to 7 each of
several card processors and web hosts.

### 3. Transfers to other political committees

- **There is no recipient committee code and no flag that a payee is a committee.** Only the typed name,
  `IsIndividual` = False, and the purpose text ("contribution", "donation", "transfer").
- Test used (ours): the payee name, normalized, equals the normalized name of a committee that filed a report in the
  same folders ("matches a filing committee"); failing that, the name contains a word such as PAC, committee, caucus,
  "for Delegate", "Friends of", Republican, Democratic ("reads as a political committee").

| | 2015 | 2025 |
|---|---|---|
| Payee matches a filing committee | 1,402 lines, $7.24M, 30.5% of dollars | 2,293 lines, $17.75M, 30.9% |
| Payee only reads as a political committee | 554 lines, $0.62M, 2.6% | 511 lines, $2.08M, 3.6% |
| Of the matched dollars: to "Political Party Committee" filers (the legislative caucuses are registered under this type) | $5.29M | $13.61M |
| to other candidate committees | $1.28M | $3.64M |
| to "Political Action Committee" filers (leadership PACs are in this type) | $0.67M | $0.50M |
| **Counted as transfers after removing fee and refund lines** | **$7.81M, 32.9%** | **$19.74M, 34.3%** |

- The fee lines removed are mostly payments to a contribution processor that is itself a registered committee
  (purposes like "processing fee"). A name match alone would count them as transfers.
- A payment to a party committee with a purpose like "campaign services" or "event ticket" is counted as a transfer
  here. Whether that is a contribution or a purchase is a judgment the data does not make.
- The largest receivers in both years are the House and Senate caucuses of the two parties and the two state
  parties; the largest single receiver took $1.79M of the 2015 sample and $10.64M of the 2025 sample. So the money
  does flow through intermediaries, in volume.
- Receiver names vary: 2 to 5 spellings each for the top receivers. Only one line in the four folders matched a
  name shared by two committee codes.
- The Department's `CommitteeType` does not separate caucuses or leadership PACs from other party committees and
  PACs. That label would have to be ours.

### 4. Do transfers reconcile with the receiver's Schedule A?

Checked every transfer over $100 from a House/Senate candidate committee to a payee matching exactly one filing
committee, against that committee's latest-version Schedule A: same amount, giver's committee name or candidate
surname in the donor name, date within 45 days.

| | 2015 | 2025 |
|---|---|---|
| Transfers tested | 1,017 | 1,109 |
| Not checkable: receiver has no regular report covering that date in the sampled folders | 268 | 444 |
| Checkable | 749 | 665 |
| Found, same date | 195 | 261 |
| Found, date differs (median 4 and 3 days; max 27 and 41) | 448 | 331 |
| **Found, total** | **643 (86%)** | **592 (89%)** |
| Receiver lists the giver, but no line with that amount near that date | 43 | 31 |
| Receiver's Schedule A has no line from the giver | 63 | 42 |

Ten per year, taken at even intervals through the checkable list (giver code -> receiver code, giver's date, amount,
result, receiver's ReportId):

| Year | ScheduleDId | Giver -> receiver | Date | Amount | Result |
|---|---|---|---|---|---|
| 2015 | 991185 | CC-12-00242 -> CC-12-00160 | 06/03/2015 | $250 | giver listed, no matching amount |
| 2015 | 1009238 | CC-13-00560 -> PAC-15-00594 | 06/19/2015 | $250 | found, dated 06/28 (report 65978) |
| 2015 | 1022529 | CC-12-01059 -> CC-15-00454 | 06/24/2015 | $1,000 | found, dated 06/30 (64961) |
| 2015 | 1029026 | CC-15-00400 -> CC-13-00292 | 06/30/2015 | $624.20 | found, same date (65608) |
| 2015 | 1123313 | CC-13-00560 -> PP-15-00809 | 09/28/2015 | $500 | found, dated 09/29 (72431) |
| 2015 | 1139593 | CC-12-00951 -> CC-15-00435 | 09/09/2015 | $1,000 | found, dated 09/16 (74009) |
| 2015 | 1150004 | CC-14-00214 -> PP-14-00250 | 09/23/2015 | $5,000 | found, dated 09/25 (74849) |
| 2015 | 1154224 | CC-15-00454 -> PP-12-00331 | 09/30/2015 | $25,000 | giver listed, no matching amount |
| 2015 | 1172544 | CC-12-00946 -> CC-12-01105 | 10/19/2015 | $1,000 | found, dated 10/21 (78912) |
| 2015 | 1181715 | CC-12-00169 -> CC-12-01139 | 10/16/2015 | $20,000 | found, dated 10/19 (78411) |
| 2025 | 5244191 | CC-22-00695 -> CC-24-00514 | 06/09/2025 | $2,500 | found, same date (448293) |
| 2025 | 5264616 | CC-18-00505 -> CC-23-02436 | 05/03/2025 | $500 | found, same date (448375) |
| 2025 | 5274235 | CC-12-01191 -> PP-12-00583 | 06/20/2025 | $110 | found, dated 06/24 (444695) |
| 2025 | 5286371 | CC-25-00058 -> PP-12-00331 | 06/09/2025 | $3,250 | found, same date (448990) |
| 2025 | 5398998 | CC-13-00560 -> PAC-19-00567 | 09/30/2025 | $25,000 | found, same date (459026) |
| 2025 | 5409535 | CC-18-00529 -> PP-12-00331 | 09/24/2025 | $19,600 | found, same date (461749) |
| 2025 | 5420794 | CC-25-00052 -> PP-12-00331 | 09/29/2025 | $19,400 | found, same date (461749) |
| 2025 | 5424204 | CC-22-00098 -> PP-12-00331 | 09/10/2025 | $1,000 | found, same date (461749) |
| 2025 | 5444467 | CC-23-00139 -> CC-21-00057 | 10/17/2025 | $500 | no line from this giver |
| 2025 | 5454300 | CC-20-00299 -> CC-23-00119 | 10/17/2025 | $2,000 | found, dated 10/16 (466106) |

- These twenty: 8 of 10 (2015) and 9 of 10 (2025) found, in line with the full count.
- The receiver types the giver's name its own way: the committee name, a shortened committee name, or only the
  candidate's surname. The receiver's line carries no committee code either. A trace has to match names at both ends.
- "Not found" means not found by this match, not that the receiver failed to report it. The 11 to 14% were not
  investigated. Possible reasons, none confirmed: recorded as an in-kind gift (Schedule B, downloaded for one month
  only), recorded under a name this match misses, amounts split or combined, or filed in a report submitted in
  another month.
- The surname fallback is loose and could accept a different donor with the same surname, amount and date window.
  Not measured.
- Most matches are a few days apart (check written vs check deposited), so a quarter-end can put the two sides in
  different reports.

### 5. Largest categories of spending (our classification)

Rule: first keyword match on the purpose text, in a fixed order; a payee that is a political committee is a transfer
unless the text says fee or refund. This is our labelling, not the Department's, and is unreviewed.

| Category | 2015 | 2025 |
|---|---|---|
| Media buys and advertising | $8.68M (36.5%) | $29.49M (51.3%) |
| Transfers to other political committees | $7.81M (32.9%) | $19.74M (34.3%) |
| Mail and printing | $1.95M (8.2%) | $1.71M (3.0%) |
| Consultants and professional services | $1.51M (6.4%) | $1.72M (3.0%) |
| Staff and payroll | $1.21M (5.1%) | $1.55M (2.7%) |
| Office, rent and technology | $0.52M (2.2%) | $0.60M (1.1%) |
| Donations and gifts, recipient not a political committee | $0.45M (1.9%) | $0.34M (0.6%) |
| Fundraising and events | $0.44M (1.8%) | $0.67M (1.2%) |
| Fees (bank, card, processing) | $0.33M (1.4%) | $0.56M (1.0%) |
| Travel and lodging | $0.10M (0.4%) | $0.19M (0.3%) |
| Meals and food | $0.07M (0.3%) | $0.08M (0.1%) |
| Refunds of contributions | $0.01M (0.0%) | $0.04M (0.1%) |
| **Not categorized** | **$0.69M (2.9%), 1,728 lines** | **$0.79M (1.4%), 1,509 lines** |
| Total | $23.7M | $57.5M |

- By dollars almost everything lands in a category. By lines, 10% (2015) and 8% (2025) do not: a long tail of small
  one-off descriptions. The largest uncategorized purpose in both years is "campaign services" ($169k and $199k).
- The keyword list was widened once after looking at the largest uncategorized purposes (first pass left 4.3% and
  2.5% of dollars uncategorized), so the low remainder partly reflects fitting to this sample.
- Keyword rules misfile some lines. The error rate was not measured. Before categories are published, a
  hand-labelled sample is needed, judged without seeing the rule's answer.
- Two months around an election are media-heavy; the shares would differ over a whole cycle.

### 6. Amendments

- Same structure as contributions: every version of a report keeps its own D lines. For House/Senate candidate
  committees, **11.3% (2,208 of 19,455) of D rows in the 2015 folders and 13.4% (3,004 of 22,352) in 2025 belong to
  superseded versions** and must be dropped, or spending is double-counted.
- The same rule works: per ReportUID keep the highest AmendmentCount, keep only lines with that ReportId, across all
  folders.
- After that, 20.3% (2015) and 33.7% (2025) of kept lines sit in amended reports.
- Whether a `ScheduleDId` survives from an original into its amendment was not tested.
- All kept House/Senate D lines are in filings of type "Report". The 2025 "Large Expenditure Report" filing type
  contributed none for these committees.

### Not verified
- The meaning of each schedule and of the E codes R and P (no documentation fetched).
- Why 11 to 14% of checkable transfers were not found on the receiving side.
- The accuracy of the keyword categories and of the political-committee name test.
- Schedules B, C, E, F, G, H, I were opened for 2025_07 only, and E, F, I were not analysed for House/Senate
  committees. Loan repayments and surplus payouts are therefore not in the category table.
- Whether Schedule D in the 1999 to 2011 yearly folders has the same content (not opened).
- Domain wanted but not fetched: www.elections.virginia.gov (schedule instructions).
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
# Findings: news on funders (row 5) and scorecards for Part B

Retrieved 2026-12-17. Samples: `data/samples/05_funder_news/` and `data/samples/scorecards/`.

## Row 5: news on funders

**Verdict: feasible with caveats** for "synthesize a funder's agenda from news".

**Answer to the check question.** For ten mid-sized PACs, the four approved outlets that could be reached yielded 60 usable articles: between 0 and 10 per PAC, median 8. Six PACs had 8 or more, one had 4, and three had 2 or fewer. Each count for the stronger PACs is a floor, because the search tool returns about ten results per query.

| PAC (name searched) | Sector | 2025 receipts | Approved results checked | Usable, approved outlets (substantive + thin) | Usable-looking, other news outlets (snippet only) | Group's own or affiliated sites in results |
|---|---|---|---|---|---|---|
| Va Automobile and Truck Dealers PAC (Virginia Automobile Dealers Association) | Business | $622,275 | 10 | 10 (8 + 2) | 0 | 7 |
| Virginia Beer Wholesalers Association PAC | Business | $407,988 | 10 | 0 | 4 | 5 |
| Virginia Trial Lawyers PAC (Virginia Trial Lawyers Association) | Professional | $371,429 | 9 | 8 (7 + 1) | 3 | 1 |
| Virginia Dental PAC (Virginia Dental Association) | Professional | $173,418 | 11 | 1 (0 + 1) | 3 | 6 |
| Virginia Professional Fire Fighters | Labor | $161,252 | 15 | 4 (3 + 1) | 4 | 2 |
| Virginia AFL-CIO | Labor | $164,770 | 16 | 9 (6 + 3) | 5 | 4 |
| Virginia Chapter Sierra Club PAC | Issue: environment | $101,110 | 9 | 8 (6 + 2) | 1 | 9 |
| Virginia Citizens Defense League PAC | Issue: gun rights | $41,839 | 10 | 10 (9 + 1) | 3 | 5 |
| The Middle Resolution PAC | Issue: described by VPM as conservative | $49,936 | 8 | 2 (2 + 0) | 0 | 1 |
| REPRO Rising Virginia PAC | Issue: abortion rights | $31,343 | 10 | 8 (5 + 3) | 0 | 6 |

"Substantive" means the article quotes or describes the group's position or action on a named bill or policy. "Thin" means a one-clause mention of a position, a leadership item, or a quote with no stated position. Usable articles by outlet: Virginia Mercury 39, VPM News 14, Virginia Business 5, Cardinal News 2. By year: 2019 to 2021, 19; 2022 to 2024, 26; 2025 to 2026, 15.

### How the ten were chosen

1. All 1,214 committees of type "Political Action Committee" were listed from cfreports.elections.virginia.gov.
2. The listing shows no dollar amounts, so 27 candidate committees were picked by name across sectors and their committee pages were read for "Contributions Received" per reporting period.
3. Committees with 2025 receipts above $1 million were set aside as too large (of those checked: Dominion Energy PAC $14.6M, Virginia League of Conservation Voters PAC $3.0M, Planned Parenthood Virginia PAC $1.6M, Realtors PAC $1.3M). Committees with almost no 2025 receipts were set aside as inactive.
4. Ten were kept: three business or trade, two professional, two labor, four issue advocacy (gun rights, a group VPM calls conservative, environment, abortion rights).

Limits of this selection: it started from names, so it is not a random sample of mid-sized PACs. Receipts are a proxy; giving to General Assembly candidates was not confirmed from the itemized expenditure schedules. No active mid-sized PAC opposing abortion was found among those checked (Virginia Society for Human Life PAC reported no 2025 receipts; Women Speak Out Virginia-2025 reported $808,917).

### Caveats that affect the design

1. **News covers the sponsoring organization, not the PAC.** Of the ten, only The Middle Resolution was called a PAC in the articles. The tool needs a reviewed mapping from each PAC to its sponsor's name and the names of its lobbyists and officers.
2. **Coverage is uneven by type.** Issue groups and groups with a lobbyist who testifies often were well covered. Two trade and professional PACs were nearly invisible in the approved outlets (Beer Wholesalers 0, Dental 1) despite being among the larger of the ten.
3. **Coverage can be one topic deep.** All ten Automobile Dealers articles concern clean car standards and electric vehicle rebates. Search snippets from the association's own site show other priorities (warranty reimbursement, dealership sale rules) that the approved outlets did not cover in these results.
4. **Positions change.** The Automobile Dealers Association opposed a clean car measure in 2020, supported one in 2021 and supported moving away from the standards in 2024. A synthesized agenda must be dated per claim.
5. **Each group's own site is the densest source** of what it wants: legislative updates, bill position lists and its own scorecards appeared for eight of the ten. These are self-descriptions and would need to be labelled as such.
6. **The House's public-comment record** (hodspeak.house.virginia.gov) appeared in results for two groups with positions on numbered bills. It may be a structured source worth its own check.

### Not verified

- richmond.com and pilotonline.com could not be searched or fetched (the search tool reports both as not accessible to its user agent), so two of the six approved outlets contributed nothing.
- Usability was judged from the passages around each mention of the group's name, not from a full read of each article.
- Counts for outlets off the approved list rest on titles and snippets from one query per PAC.
- No second approved-outlet query was run for the five stronger PACs.

### Outlets that would add the most if approved

| Domain | Why |
|---|---|
| The groups' own sites (vada.com, vbwa.org, vtla.com, vadental.org, va-aflcio.org, vasierra.club, sierraclub.org/virginia, vcdl.org, reprorisingva.org) | Bill-level positions and stated priorities; fills the gap for trade and professional PACs |
| valawyersweekly.com | Three results on Trial Lawyers positions on 2025 and 2026 bills |
| richmondbizsense.com | Two results on the beer distribution bills the Beer Wholesalers negotiated |
| whro.org, wdbj7.com, nbcwashington.com | The only news results on the Dental Association's 2026 workforce bills |
| thecentersquare.com, ffxnow.com, courthousenews.com, henricocitizen.com | 2026 collective bargaining veto coverage naming the Fire Fighters |
| hodspeak.house.virginia.gov | Official record of public comments on bills, by organization |
| pluribusnews.com, newsweek.com, wtvr.com, wric.com | One result each |

## Scorecards for Part B

| Group | Latest session found | Other sessions | Scored bills | Format | Problems |
|---|---|---|---|---|---|
| Virginia League of Conservation Voters | 2026 | 2000 to 2025 as PDFs on a host that is not approved (valcv26.wpenginepowered.com) | 25 scored items covering 38 bills and resolutions plus the budget bill (HB30), which is scored three times | PDF, 24 pages, designed layout | Position stated per item (24 support, 1 oppose). The vote stage behind each column is not stated. House and Senate companions are one item. The budget bill is opposed as a whole and supported on two Governor's amendments. One bill number is printed two ways (HB397 and HB897). SB25 is described but has no vote column. Vote tables are images of check marks; text extraction scrambles them |
| Virginia Education Association | 2026 | 2025 PDF exists on veanea.org (not fetched) | 19 bills in 10 priority areas | PDF, 3 pages | Scoring is one composite mark per priority area, not per bill, so a legislator's vote on a single bill cannot be recovered. Support is implied, not stated per bill. Vote stage is stated for only three bills. Some marks are committee votes that exist only for committee members |
| The Family Foundation of Virginia | 2024-2025 (from a search result title only) | 2018-19 and 2021 PDFs on familyfoundation.org (not approved) | Not retrieved | Appears to be a web page | The site connected but returned no data on four attempts. Nothing extracted |
| Virginia Chamber of Commerce | 2024 | Posts for 2013, 2014, 2016, 2017, 2019; none found for 2025 or 2026 | 0 | PDF, 2 pages | Letter grade per legislator only, with no bill list. The landing page for the report card returns 404 and the "Bills We're Watching" page is password-protected |

**What this means for Part B.** Only the conservation and education scorecards produced bill rows, both for 2026. In both, the published tables show most Democratic members at or near 100% and most Republican members lower, so as collected the scorecards do not meet the brief's requirement of groups from more than one side. The Family Foundation site needs a retry, and the Chamber publishes no bill list. Other groups that publish bill-level positions were seen in search results and could fill the gap if approved: the Virginia Citizens Defense League's annual gun bill analysis, the Sierra Club Virginia Chapter scorecard, the REPRO Rising Virginia scorecard and The Middle Resolution's legislative ratings.

## Update: Family Foundation report card

Retrieved 2026-12-17, after familyfoundation.org was approved. Sample: `data/samples/scorecards/family_foundation_2024_2025.csv`. Sources: `data/samples/scorecards/SOURCES.md`.

| Group | Latest session found | Other sessions | Scored bills | Format | Problems |
|---|---|---|---|---|---|
| The Family Foundation of Virginia (report card published by The Family Foundation Action) | 2024-2025, one report covering the 2024 and 2025 sessions. No 2026 report card is on the site | Listed on the report cards page: 2020-2021, 2020 session, 2018-19, 2016-17, 2014-15, 2012-13, 2010-11, 2008-09, 2006-07, 2004-05. No 2022-2023 report card is listed | 21 scored items naming 34 bills and resolutions (14 numbers from 2024, 20 from 2025). The group marks 18 items "Opposes" and 3 "Supports" | PDF, 8 pages, designed layout. A "searchable online report card" at reportcard.familyfoundation.org still does not respond | See below |

**What the report card contains.** One table lists each scored item with a session year, the group's title, bill numbers, the group's summary, House and Senate tallies, and the outcome. Each item carries a symbol for "Family Foundation Supports" or "Family Foundation Opposes", and each tally marks which vote the group counts as the "pro-family vote". Position is therefore stated per item, not implied. Per-legislator tables follow: 20 columns for the House (items 1 to 20) and 20 for the Senate (items 1 to 19 and 21).

**Problems for Part B.**

1. **Session mismatch.** The report covers 2024 and 2025; the other two scorecards cover 2026. Using it needs 2024 and 2025 bill data. A bill number alone is ambiguous: the year printed beside each item must be kept.
2. **Companions are one item.** Thirteen items pair a House and a Senate measure in one row with one position.
3. **Two items score an amendment, not a bill.** Item 19 is a floor amendment and a Governor's amendment to HB 1614 and SB 1418; item 20 is one budget amendment item (4.05#1h) to HB 1600. The group's position on those three bills as a whole is not stated, so they should not be used as bill-level labels.
4. **Two marks that do not line up.** Items 19 and 20 carry the "Supports" symbol, but the House column marks No as the pro-family vote. The report does not say what motion those House votes were on.
5. **Vote stage is not named.** The report says "wherever feasible, the most recent or final vote" was used, that votes on similar versions of a bill replaced "Not Voting" where applicable, and that six items use the vote before a Governor's amendment. Which recorded vote stands behind each column would have to be matched against LIS.
6. **Positions are symbols and colours**, which plain text extraction drops. They were read from a rendering of the page.
7. **The descriptions are the group's own wording** and state its view of each bill. They are stored as quoted text attributed to the group, and would need to be withheld from a model being tested on labelling.
8. **Few supported items.** 3 of 21, of which 2 are the amendments in point 3. Only item 9 (HB 1593 / SB 846, 2025) is a whole bill the group supports, and its printed tallies are 98 to 0 and 40 to 0.

**Not verified.** Bill numbers, years and tallies were not checked against LIS. The online report card was not seen, so whether it holds more bills or a 2026 edition is unknown. The older PDFs were not opened. The per-legislator tables were not transcribed.

**Access note.** The PDF link on familyfoundation.org redirects to `static1.squarespace.com`, which is not an approved domain. The download followed that redirect before it was noticed. The older report card PDFs are linked the same way and were not fetched.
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
