# Sources: 03_committee_votes (retrieved 2026-12-17)

| File | Source | Notes |
|---|---|---|
| 2024_committee_stage_actions.csv | Derived from https://legacylis.virginia.gov/SiteInformation/csv/241/History.csv and .../241/Vote.csv | Every committee/subcommittee action line of the 2024 regular session, with chamber, level, action type and how it was recorded. Built by scripts/lis_csv_analysis.py |
| 2024_committee_and_subcommittee_roll_calls.csv | Subset of https://legacylis.virginia.gov/SiteInformation/csv/241/Vote.csv | All 6,473 committee and subcommittee roll calls (floor votes removed). No header in the original: vote id, then member id / vote code pairs (Y, N, A = abstain, X = not voting) |
| 2024_analysis_output.txt | Output of scripts/lis_csv_analysis.py on the 2024 CSVs | Counts quoted in data/findings/legislation.md |
| 2016_history_66_sampled_bills.csv | Parsed from the 66 pages in ../04_bill_history/2016_bill_pages_html/ | Built by scripts/legacy_bill_html_to_history.py |
| 2016_vote_pages_html/vote_H1903V0033_HB1070.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+vot+H1903V0033+HB1070 | 2016 House subcommittee roll call with names |
| 2016_vote_pages_html/vote_H19V0096_HB1070.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+vot+H19V0096+HB1070 | 2016 House committee roll call |
| 2016_vote_pages_html/vote_S03V0351_HB1105.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+vot+S03V0351+HB1105 | 2016 Senate committee roll call |
| 2016_vote_pages_html/vote_S12V0096_HB1175.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+vot+S12V0096+HB1175 | 2016 Senate committee roll call |

The full 2024 Vote.csv (3.8 MB, includes floor votes) is at https://legacylis.virginia.gov/SiteInformation/csv/241/Vote.csv.
LIS asks that original CSV files not be redistributed; keep these copies private and link to the source.

## 2026 regular session (added 2026-12-17, retrieved 2026-12-17)

| File | Source | Notes |
|---|---|---|
| 2026_committee_stage_actions.csv | Derived from https://lis.blob.core.windows.net/lisfiles/20261/HISTORY.CSV and https://lis.blob.core.windows.net/lisfiles/20261/VOTE.CSV | Every committee/subcommittee action line of the 2026 regular session with chamber, level, action type and how it was recorded. Built by scripts/lis_csv_analysis.py |
| 2026_analysis_output.txt | Output of scripts/lis_csv_analysis.py on ../06_bill_text/2026_csv | Counts quoted in data/findings/legislation.md |
| 2026_csv/committee_and_subcommittee_roll_calls.csv | Subset of https://lis.blob.core.windows.net/lisfiles/20261/VOTE.CSV | 6,528 committee and subcommittee rows (floor votes removed). Kept in the git-ignored folder because it is a large verbatim part of an original file |

The original 2026 History.csv and Vote.csv are in ../06_bill_text/2026_csv/ (git-ignored).
