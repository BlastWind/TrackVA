# 09_budget sources

All retrieved 2026-12-17 with curl (max 1 request/second). Base: https://budget.lis.virginia.gov

| File | Source URL |
|---|---|
| index_2026_1.html | /amendments/2026/1/ |
| index_2026_2.html | /amendments/2026/2/ (2026 Special Session I: conference report + governor's recommendations) |
| index_2016_1.html | /amendments/2016/1/ |
| mbramendments_2026_1.html | /mbramendments/2026/1/ (member list) |
| mbramendments_2016_1.html | /mbramendments/2016/1/ (member list) |
| mbramendment_2026_1_S131.html | /mbramendment/2026/1/S131 |
| mbramendment_2016_1_S89.html | /mbramendment/2016/1/S89 |
| stage_2026_1_SB30_MR.html | /amendments/2026/1/SB30/Introduced/MR/ (member requests, grouped by member) |
| stage_2026_1_SB30_CA.html | /amendments/2026/1/SB30/Introduced/CA/ (committee approved, grouped by agency) |
| stage_2026_2_HB30_CR.html | /amendments/2026/2/HB30/Introduced/CR/ (conference report) |
| amendment_2026_1_SB30_MR_28_1s.html | /amendment/2026/1/SB30/Introduced/MR/28/1s/ |
| amendment_2026_1_SB30_CA_1_4s.html | /amendment/2026/1/SB30/Introduced/CA/1/4s/ |
| amendment_2016_1_SB30_MR_40_5s.html | /amendment/2016/1/SB30/Introduced/MR/40/5s/ |
| developers.html | /developers |
| api_help.html | /BudgetPortalWebService/help |
| api_help_op_amend2.html | /BudgetPortalWebService/help/operations/BillAmendmentsGetListOfAllItems |
| api_help_op_amend3.html | /BudgetPortalWebService/help/operations/AmendmentsGetListOfDetailsofItemByItemNumber |
| api_amendments_1_list_EMPTY.xml | /BudgetPortalWebService/Budget.Amendments.1.ListOfYearSessionAmendment/ (returned an empty list) |
| api_bills_1_list.xml | /BudgetPortalWebService/Budget.Bills.1.ListOfYearSessionBill/ |
| api_bills5_2026_SB30_item28.xml | /BudgetPortalWebService/Budget.Bills.5.ListOfDetailsByYearSessionBillNumberTypePartItem/2026/1/SB30/Introduced/1/28/ |
| api_bills5_2016_item1.xml | /BudgetPortalWebService/Budget.Bills.5.ListOfDetailsByYearSessionBillNumberTypePartItem/2016/1/HB30/Introduced/1/1/ |
| amendments.js, budgetbill.js, spreadsheet.js | /js/<name> (page scripts, saved to document how the Spreadsheet button builds its URL; not executed) |

Not saved: spreadsheet export output. Every attempt returned HTTP 500 (see findings).
