# Sources - 01_contributions

Retrieval date for everything here: 2026-12-17. Only host contacted: cfreports.elections.virginia.gov (plus www.elections.virginia.gov to find the links).

IMPORTANT: this is NOT the bulk CSV named in the plan. The bulk CSV lives at https://apps.elections.virginia.gov/SBE_CSV/CF/
(linked from https://www.elections.virginia.gov/candidatepac-info/reporting/ as "Download Campaign Finance Data - 1999 through present (CSV)").
That host was outside the allowed fetch list, so it was not fetched. The sample below was built from the per-report XML
that the Department publishes for the same filings.

| File | Source URL | What it is |
|---|---|---|
| contributions_2025_house_senate_sample.csv | https://cfreports.elections.virginia.gov/Report/ReportXML/{report_id} for each `report_id` in the file (170 reports) | Schedule A (cash) and B (in-kind) contribution lines from reports with a 2025 period start, flattened by scripts/flatten_reports.py. 5,627 rows, 33 committees. Street addresses dropped. |
| contributions_2015_house_senate_sample.csv | same URL pattern (192 reports) | Same, for reports with a 2015 period start. 5,771 rows, 28 committees. |
| example_report_2025.xml | https://cfreports.elections.virginia.gov/Report/ReportXML/434646 (committee CC-22-00150) | One raw report XML, unmodified, to show the native layout. Contains filer contact details and donor street addresses as published. |
| example_report_2015.xml | https://cfreports.elections.virginia.gov/Report/ReportXML/108978 (committee CC-13-00292) | One raw 2015 report XML, unmodified. |
| ContributionReport.xsd | https://cfreports.elections.virginia.gov/ContributionReport.xsd | The Department's XML schema for reports. |
| committees_sampled.csv | https://cfreports.elections.virginia.gov/?CommitteeName=for+Delegate&CommitteeType=Candidate+Campaign+Committee&page=1..14 and ...CommitteeName=for+Senate...&page=1..6, then https://cfreports.elections.virginia.gov/Committee/Index/{guid} | The 200 committees examined: site GUID, committee code, committee name, candidate name, first and last report year listed. |

How the sample was chosen (it is not random): candidate committees whose name matches "for Delegate" (first 14 result
pages) or "for Senate" (first 6 pages), in the site's alphabetical order; for each, the latest version of every report
whose period starts in 2025 or 2015 and that shows contributions > $0. 2025: all 178 such reports requested (170 had
itemized lines). 2015: capped at the first 200 of 297. Committees named differently ("Friends of X", "X for Virginia")
are under-represented, and losing candidates are included alongside sitting legislators.

Scripts: scripts/fetch_cf_sample.py (fetch, 1 request per 1.1 s, cached), scripts/flatten_reports.py, scripts/analyze_contributions.py.

## Update: bulk CSV (apps.elections.virginia.gov)

Retrieval date: 2026-12-17. Host contacted: apps.elections.virginia.gov only. One request at a time, at least 1.1 s apart.
Original downloads are in `raw/` (git-ignored; they contain donors' street addresses and, in Report.csv, filers' phone
numbers and emails). To re-create, fetch the URLs below.

| File here | Source URL | What it is |
|---|---|---|
| bulk_directory_listing.csv | https://apps.elections.virginia.gov/SBE_CSV/CF/ and each of its 191 sub-folder listing pages (`.../CF/1999/` ... `.../CF/2011/`, `.../CF/2012_03/` ... `.../CF/2026_12/`) | Folder, last-modified date, size in bytes and name of all 2,001 files, parsed by scripts/sbe_listing.py. No file contents. |
| bulk_contributions_2015_house_senate_sample.csv | https://apps.elections.virginia.gov/SBE_CSV/CF/2015_07/Report.csv, .../2015_07/ScheduleA.csv, .../2015_10/Report.csv, .../2015_10/ScheduleA.csv | Schedule A lines joined to their report header, latest version of each report only, candidate committees for House of Delegates / Senate only, every 6th row (3,475 of 20,848). Street address, phone and email columns dropped. Made by scripts/flatten_bulk_cf.py then scripts/bulk_cf_extra.py. Same first 26 columns as the XML-based samples, plus 8 bulk-only columns. |
| bulk_contributions_2025_house_senate_sample.csv | https://apps.elections.virginia.gov/SBE_CSV/CF/2025_07/Report.csv, .../2025_07/ScheduleA.csv, .../2025_10/Report.csv, .../2025_10/ScheduleA.csv | Same, every 7th row (3,597 of 25,175). |
| bulk_2005_scheduleA_PAC_sample.csv | https://apps.elections.virginia.gov/SBE_CSV/CF/2005/ScheduleA_PAC.csv | Every 50th row (3,795 of 189,716) of the 2005 non-candidate Schedule A, original columns minus ENTITY_ADDRESS. Dates are left as published (Excel serial numbers). |

Also downloaded to `raw/` and read, not redistributed: .../CF/2005/ScheduleB.csv, .../CF/2005/ScheduleH.csv (to see the
candidate-side legacy layout). Checked and absent (HTTP 404): .../CF/2005/ScheduleA.csv, .../CF/2011/ScheduleA.csv, .../CF/readme.txt.

How the sample was chosen (not random): two monthly folders per year, July and October, because they hold the reports
filed after the June 30 and September 30 period ends. A folder holds reports by submission month, so each also contains
amendments to older periods. "House / Senate" = committee type "Candidate Campaign Committee" and office text containing
"deleg" or "senat", or IsGeneralAssembly = True. Losing candidates are included.

## Update: expenditures (Schedule D and others)

Retrieval date: 2026-12-17. Host contacted: apps.elections.virginia.gov only (11 files, 24.5 MB, one at a time, 1.2 s apart,
redirects not followed). Original downloads are in `raw/<folder>/` (git-ignored; they contain payees' street addresses).

| File here | Source URL | What it is |
|---|---|---|
| bulk_expenditures_2015_house_senate_sample.csv | https://apps.elections.virginia.gov/SBE_CSV/CF/2015_07/ScheduleD.csv, .../2015_10/ScheduleD.csv, joined to .../2015_07/Report.csv and .../2015_10/Report.csv | Schedule D (itemized expenditure) lines joined to their report header, latest version of each report only, candidate committees for House of Delegates / Senate only, every 5th line (3,450 of 17,247). Street address and AuthorizingName dropped. The last three columns (`our_category`, `our_payee_committee_test`, `our_payee_committee_code`) are our own keyword classification and name match, not the Department's. Made by scripts/bulk_expenditures.py. |
| bulk_expenditures_2025_house_senate_sample.csv | https://apps.elections.virginia.gov/SBE_CSV/CF/2025_07/ScheduleD.csv, .../2025_10/ScheduleD.csv, joined to .../2025_07/Report.csv and .../2025_10/Report.csv | Same, every 5th line (3,870 of 19,348). |

Also downloaded to `raw/2025_07/` and read, not redistributed: .../CF/2025_07/ScheduleB.csv, ScheduleC.csv, ScheduleE.csv,
ScheduleF.csv, ScheduleG.csv, ScheduleH.csv, ScheduleI.csv (to see what each schedule holds; scripts/bulk_schedule_peek.py).

Same sample choice and same "House / Senate" definition as the bulk contributions sample above. Not random; losing candidates included.
