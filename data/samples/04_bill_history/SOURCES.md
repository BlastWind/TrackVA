# Sources: 04_bill_history (retrieved 2026-12-17)

| File | Source | Notes |
|---|---|---|
| 2024_Bills.csv | https://legacylis.virginia.gov/SiteInformation/csv/241/Bills.csv | Unmodified. One row per measure, 2024 regular session (3,595 rows) |
| 2024_History.csv | https://legacylis.virginia.gov/SiteInformation/csv/241/History.csv | Unmodified. One row per history action (55,237 rows) |
| 2024_dead_bills_structured_vs_history.csv | Derived from the two files above | Every failed or carried-over HB/SB: structured fields beside the final free-text history line. Built by scripts/lis_csv_analysis.py |
| 2024_history_sample_40_dead_bills.csv | Subset of 2024_History.csv | Full history of 40 failed bills |
| 2024_dead_bill_examples.txt | Output of scripts/dead_bill_examples.py | Nine example bills, one per way of dying |
| 2016_bill_pages_html/HB*.html (40 files) | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+sum+HB<n>, n = 20, 55, 90, ... 1385 | 2016 regular session bill pages (summary, text links, history) |
| 2016_bill_pages_html/SB*.html (26 files) | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+sum+SB<n>, n = 15, 45, ... 765 | Same, Senate bills |

The parsed 2016 history is in ../03_committee_votes/2016_history_66_sampled_bills.csv.
LIS asks that original CSV files not be redistributed; keep these copies private and link to the source.

## 2026 regular session (added 2026-12-17, retrieved 2026-12-17)

| File | Source | Notes |
|---|---|---|
| 2026_dead_bills_structured_vs_history.csv | Derived from https://lis.blob.core.windows.net/lisfiles/20261/BILLS.CSV and https://lis.blob.core.windows.net/lisfiles/20261/HISTORY.CSV | Every failed or carried-over HB/SB: structured fields beside the final history line. Built by scripts/lis_csv_analysis.py |
| 2026_history_sample_40_dead_bills.csv | Subset of https://lis.blob.core.windows.net/lisfiles/20261/HISTORY.CSV | Full history of 40 failed bills |
| 2026_dead_bill_examples.txt | Output of scripts/dead_bill_examples.py | Nine example bills |
| 2026_history_shapes.txt | Output of scripts/history_shapes.py | The 150 most common history line shapes and whether a reference id is attached |

The original 2026 Bills.csv and History.csv are in ../06_bill_text/2026_csv/ (git-ignored).
