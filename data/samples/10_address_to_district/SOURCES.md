# 10_address_to_district sources

All retrieved 2026-12-17. Test address: Virginia State Capitol, 1000 Bank St, Richmond, VA 23219 (public building).

| File | Source URL |
|---|---|
| census_geocoder_capitol.json | https://geocoding.geo.census.gov/geocoder/geographies/address?street=1000+Bank+St&city=Richmond&state=VA&zip=23219&benchmark=Public_AR_Current&vintage=Current_Current&layers=all&format=json |
| tiger_2026_SLDL_listing.html | https://www2.census.gov/geo/tiger/TIGER2026/SLDL/ |
| tiger_2026_SLDU_listing.html | https://www2.census.gov/geo/tiger/TIGER2026/SLDU/ |
| tl_2026_51_sldl.zip (5.0 MB) | https://www2.census.gov/geo/tiger/TIGER2026/SLDL/tl_2026_51_sldl.zip |
| tl_2026_51_sldu.zip (3.2 MB) | https://www2.census.gov/geo/tiger/TIGER2026/SLDU/tl_2026_51_sldu.zip |
| tl_2026_51_sldl_summary.txt, tl_2026_51_sldu_summary.txt | derived: output of scripts/shp_zip_summary.py on the two zips (member listing, DBF fields, record count) |
| vgin_home.html | https://vgin.vdem.virginia.gov/ |
| vgin_search_legislative_districts.json | https://vgin.vdem.virginia.gov/api/search/v1/collections/all/items?q=legislative%20districts&limit=20 |
| vgin_search_house_of_delegates.json | https://vgin.vdem.virginia.gov/api/search/v1/collections/all/items?q=house%20of%20delegates&limit=15 |
| vgin_search_senate.json | https://vgin.vdem.virginia.gov/api/search/v1/collections/all/items?q=senate&limit=15 |
| vgin_search_geocod.json | https://vgin.vdem.virginia.gov/api/search/v1/collections/all/items?q=geocod&limit=15 |

Not saved: anything from whosmy.virginiageneralassembly.gov (host did not answer; see findings).

## Update 2026-12-17: Who's My Legislator

Raw files are in `raw/` (git-ignored). Test point: the Census geocoder's coordinates for the State Capitol, 1000 Bank St, Richmond, VA 23219.

| File | Source URL |
|---|---|
| raw/whosmy.vga.virginia.gov.html | https://whosmy.vga.virginia.gov/ |
| raw/whosmy_help.html | https://whosmy.vga.virginia.gov/help |
| raw/whosmy_robots.txt | https://whosmy.vga.virginia.gov/robots.txt (comment line only, no rules) |
| raw/map_controller-50463920.js, raw/legislator_simple_controller-a5149d31.js, raw/address_search_controller-85f6b5b1.js, raw/boundary_controller-91ab9e8e.js, raw/address_autocomplete_controller-3f66f2f4.js | https://whosmy.vga.virginia.gov/assets/controllers/... and /assets/lib/... (the page's own scripts, read to find the endpoint) |
| raw/legislators_search_capitol.json | https://whosmy.vga.virginia.gov/legislators/search?lat=37.53850&lng=-77.43532 |

Not saved: whosmy.virginiageneralassembly.gov (connection timed out after 30 s, one attempt).
