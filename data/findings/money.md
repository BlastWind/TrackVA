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
