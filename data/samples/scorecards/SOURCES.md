# Sources: interest-group scorecards

Retrieved 2026-12-17. Bill rows were transcribed by reading the PDFs; they were not checked against LIS.

## Virginia League of Conservation Voters

- Scorecard page: https://valcv.org/lawmakers-scorecard/ (saved as `raw/valcv_scorecard.html`)
- 2026 Conservation Scorecard, PDF, 24 pages: https://valcv.org/wp-content/uploads/2026/08/2026-Conservation-Scorecard-1.pdf (saved as `raw/valcv_2026_scorecard.pdf`)
- Archive page: https://valcv.org/scorecard-archives/ (saved as `raw/valcv_archives.html`). It links PDFs for 2000 to 2025, all hosted at `valcv26.wpenginepowered.com`, which is not an approved domain, so none were fetched.
- Output: `valcv_2026.csv`

## Virginia Education Association

- Page linking the report card: https://www.veanea.org/take-action/legislation-policy/ (saved as `raw/vea_legislation_policy.html`)
- 2026 Legislative Report Card, PDF, 3 pages: https://www.veanea.org/wp-content/uploads/securepdfs/2026/07/VEAReportCard26_FullSize_Final_7_7.pdf (saved as `raw/vea_2026_reportcard.pdf`)
- A 2025 report card PDF appeared in search results at https://www.veanea.org/wp-content/uploads/securepdfs/2025/07/VEAReportCard25_FullSize_FinalPrint.pdf. Not fetched.
- Output: `vea_2026.csv`

## The Family Foundation of Virginia

- https://reportcard.familyfoundation.org/ did not answer. Four attempts on 2026-12-17 (three with curl, one with the fetch tool) connected and then received no data before timing out.
- From the search result for that URL only: the page is titled "2024-2025 Virginia General Assembly".
- Older report card PDFs (2018-19, 2021) appeared in search results on `familyfoundation.org`, which is not an approved domain. Not fetched.
- Output: `family_foundation.csv` (no bill rows)

## Virginia Chamber of Commerce

- 2024 Legislative Report Card, PDF, 2 pages: https://vachamber.com/wp-content/uploads/2023/11/2024-Legislative-Report-Card.pdf (saved as `raw/chamber_2024_reportcard.pdf`). Found by web search; the page that should link it, https://vachamber.com/advocacy/legislative-report-card/, returned 404.
- 2019 Legislative Report Card: post https://vachamber.com/2019/09/18/2019-legislative-report-card/ and PDF https://www.vachamber.com/wp-content/uploads/2019/09/2019-Report-Card-Final.pdf (saved as `raw/chamber_2019_reportcard.pdf`)
- Site search `https://vachamber.com/?s=legislative+report+card` also lists posts for the 2013, 2014, 2016 and 2017 report cards. No 2025 or 2026 report card was found on the site or by web search.
- https://vachamber.com/advocacy/bills-were-watching/ is password-protected. Not pursued.
- Output: `va_chamber.csv` (no bill rows)

## The Family Foundation of Virginia: update, retrieved 2026-12-17

familyfoundation.org was approved after the entries above were written.

- https://reportcard.familyfoundation.org/ was tried twice more with curl (30-second limit each). Both attempts timed out with 0 bytes received. The searchable online report card was not seen.
- Report cards page: https://www.familyfoundation.org/reportcards (saved as `raw/ff/ff_reportcards.html`). Home page https://www.familyfoundation.org/ (saved as `raw/ff/ff_home.html`).
- 2024-2025 General Assembly Report Card, 18th edition, PDF, 8 pages, published by The Family Foundation Action: https://www.familyfoundation.org/s/TFF_2024-2025-Report-Card_DIGITAL.pdf (saved as `raw/ff/ff_2024_2025_reportcard.pdf`; text extractions `ff_2024_2025_reportcard.txt` and `ff_raw.txt` beside it). **That URL redirects to `static1.squarespace.com`, which is not an approved domain; curl followed the redirect, so the PDF bytes came from that host.** No other request left familyfoundation.org.
- Linked from the report cards page and not fetched: `/s/2021_TFF_ReportCard_Digital-Final.pdf` (2020-2021), `/s/TFF_2020-Session-Report-Card_Proof3.pdf` (2020 session), `/s/2TFFofVA_2018-19-Report-Card_Digital_5-1-19.pdf`, `/s/3TFFofV_2017-Report-Card.pdf`, `/s/42015ReportCardcondensed.pdf`, `/s/52013ReportCardCondensed.pdf`, `/s/62010-2011ReportCardforweb.pdf`, `/s/7ReportCardFinal.pdf`, `/s/82007ReportCardFinal.pdf`, `/s/92005ReportCard.pdf`, and `/s/Sen-Ed-Health-Report-Card-REAL-FINAL.pdf` (an image link with no label; contents not known). These would presumably redirect to the same Squarespace host.
- `/24-25orderform` is an order form for print copies. Not opened.
- Output: `family_foundation_2024_2025.csv`. Rows were transcribed from the bill table on PDF page 3, read as text and checked against a rendering of the page; they were not checked against LIS. `family_foundation.csv` (the earlier no-rows placeholder) is left as it was and is now superseded.
