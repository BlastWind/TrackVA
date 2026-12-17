# 07_lobbying sources

All retrieved 2026-12-17 from https://ethics.dls.virginia.gov. No actual filings are here: the public filing database is on a host outside the permitted list (see findings).

| File | Source URL |
|---|---|
| ethics_home.html | https://ethics.dls.virginia.gov/ |
| ethics_lobbyists.html | https://ethics.dls.virginia.gov/lobbyists.asp |
| ethics_public-information.html | https://ethics.dls.virginia.gov/public-information.asp |
| ethics_filing-resources.html | https://ethics.dls.virginia.gov/filing-resources.asp (older page, not in the current nav) |
| LDS_Guide.pdf | https://ethics.dls.virginia.gov/LDS%20Guide.pdf (guide to the Lobbyist's Disclosure Statement) |
| 2017_Lobbyist_Registrations_and_Disclosures_user_guide.pdf | https://ethics.dls.virginia.gov/pdf/2017%20Lobbyist%20Registrations%20and%20Disclosures.pdf |
| 2017_Lobbyist_Registration_form.pdf | https://ethics.dls.virginia.gov/Reporting%20Forms/2017%20Lobbyist%20Registration%20FINAL.pdf |

## Update 2026-12-17: filing database attempt

No filing was obtained. `disclosure_sample.csv` has a header row only (0 filings), because the public database is behind a CAPTCHA and was not passed. Raw pages are in `raw/` (git-ignored).

| File | Source URL | Note |
|---|---|---|
| raw/es_home.html, raw/es_home.hdr | https://ethicssearch.dls.virginia.gov/ | HTTP 200, 815 bytes: a text CAPTCHA page ("Please enter the text below to continue to the Ethics Search page"). Stopped here. |
| raw/es_robots.txt | https://ethicssearch.dls.virginia.gov/robots.txt | HTTP 404 (no robots.txt) |
| raw/sol_db.hdr | https://solutions.virginia.gov/Lobbyist/Reports/Database | HTTP 301 to https://brave-bay-0d674cb0f.5.azurestaticapps.net/ |
| raw/sol_db.html | https://brave-bay-0d674cb0f.5.azurestaticapps.net/ | Redirect target, fetched once by mistake (curl followed the redirect; host is not on the permitted list). A "Virginia Applications" landing page listing 14 Secretary of the Commonwealth apps; none is a lobbyist database. |
