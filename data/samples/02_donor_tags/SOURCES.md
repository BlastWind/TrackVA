# Sources - 02_donor_tags

Retrieval date: 2026-12-17. No new downloads: everything here is derived from the two contribution CSVs in
../01_contributions/ (source: https://cfreports.elections.virginia.gov/Report/ReportXML/{report_id}, see that folder's SOURCES.md).

| File | Source | What it is |
|---|---|---|
| top200_donors_untagged.csv | derived by scripts/analyze_contributions.py from ../01_contributions/contributions_2015_*.csv + contributions_2025_*.csv | Top 200 donors by total amount across both sample years (61 committees), grouped on a crude normalized name. |
| tags_by_rank.txt | written by the model (Claude) on 2026-12-17 from donor name + employer + occupation/business text only | rank, industry code, confidence, one-line reason. No outside lookups, no VPAP. |
| donor_industry_tags.csv | scripts/join_tags.py joining the two files above | The deliverable: donor name, employer, occupation/business, total amount, industry, confidence, reason, and an empty `hand_check` column for the user. |

There is no ground truth here. Confidence is the tagger's own estimate, not a measured accuracy.
