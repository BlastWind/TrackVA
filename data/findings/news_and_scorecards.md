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
