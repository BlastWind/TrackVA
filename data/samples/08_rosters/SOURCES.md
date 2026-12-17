# Sources: 08_rosters (retrieved 2026-12-17)

| File | Source | Notes |
|---|---|---|
| 2024_csv/Members.csv | https://legacylis.virginia.gov/SiteInformation/csv/241/Members.csv | MBR_HOU, MBR_MBRNO (H0173), MBR_NAME, MBR_MBRID (H173) |
| 2024_csv/Committees.csv | https://legacylis.virginia.gov/SiteInformation/csv/241/Committees.csv | CHAMBER, COM_NAME, COM_COMNO |
| 2024_csv/CommitteeMembers.csv | https://legacylis.virginia.gov/SiteInformation/csv/241/CommitteeMembers.csv | Committee id, member id. No role (chair) and no dates |
| 2024_csv/SubCommitteeMembers.csv | https://legacylis.virginia.gov/SiteInformation/csv/241/SubCommitteeMembers.csv | Chamber, committee id, subcommittee number, member id. No subcommittee names |
| 2024_csv/Sponsors.csv | https://legacylis.virginia.gov/SiteInformation/csv/241/Sponsors.csv | Member name and id per bill with patron type. Rows carry an unquoted trailing label after the last quoted field |
| 2016_html/members_161.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+mbr+MBR (redirects to /161/mbr/MBR.HTM) | 2016 member list with ids |
| 2016_html/committees_161.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+com+COM | 2016 committee list |
| 2016_html/committee_H08_161.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+com+H08 | House Courts of Justice roster, chair marked |
| 2016_html/committee_S04_161.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+com+S04 | Senate Education and Health roster |
| 2016_html/subcommittee_H08007_161.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+sub+H08007 | Subcommittee roster with name |
| 2016_html/member_H264_161.html | https://legacylis.virginia.gov/cgi-bin/legp604.exe?161+mbr+H264 | Member page with committee assignments |

LIS asks that original CSV files not be redistributed; keep these copies private and link to the source.

## 2026 regular session (added 2026-12-17, retrieved 2026-12-17)

| File | Source | Notes |
|---|---|---|
| 2026_csv/Members.csv | https://lis.blob.core.windows.net/lisfiles/20261/Members.csv | MBR_HOU, MBR_MBRNO, MBR_NAME. The MBR_MBRID column is gone; names are now "First Last" |
| 2026_csv/Committees.csv | https://lis.blob.core.windows.net/lisfiles/20261/Committees.csv | Same columns and same 25 ids and names as 2024 |
| 2026_csv/CommitteeMembers.csv | https://lis.blob.core.windows.net/lisfiles/20261/CommitteeMembers.csv | Committee id, member id. Still no role and no dates |
| 2026_csv/SubCommitteeMembers.csv | https://lis.blob.core.windows.net/lisfiles/20261/SubCommitteeMembers.csv | Header typo fixed (COMMITTEE_NUMBER). Still no role and no dates |
| 2026_csv/SubCommittees.csv | https://lis.blob.core.windows.net/lisfiles/20261/SubCommittees.csv | New: subcommittee names (71 rows, 18 of them Senate) |
| 2026_csv/Sponsors.csv | https://lis.blob.core.windows.net/lisfiles/20261/Sponsors.csv | PATRON_TYPE is now a running number per bill (1 = chief patron) with the label after it; bill numbers no longer zero-padded |

Comparison with 2024 is in ../06_bill_text/2026_checks_output.txt (scripts/lis_2026_checks.py). The 2026_csv folder is git-ignored.
