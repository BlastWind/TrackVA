"""Write the blind rater's hand-made topic assignments to rater.csv and check them.

Every judgment below was made by reading the bill; no keyword rules.
Run: python3 -I scripts/tidy_rater_write.py
"""
import csv
import json
from pathlib import Path

TIDY = Path(__file__).resolve().parent.parent / "data/axes/energy/tidy"

# (row_id, topic_id, end, reason)
ASSIGNED = [
    ("N050", "T31", "A", "Requires Dominion and Appalachian Power to run an energy upgrade program whose project costs are recovered through a special charge on the participating customer's bill."),
    ("N082", "T31", "A", "Requires Dominion and Appalachian Power to run an energy upgrade program whose project costs are recovered through a special charge on the participating customer's bill."),
    ("N075", "T29", "A", "Requires investor-owned utilities and cooperatives to file monthly residential disconnection reports that the Commission publishes in an online database."),
    ("N173", "T29", "A", "Requires investor-owned utilities and cooperatives to file monthly residential disconnection reports that the Commission publishes in an online database."),
    ("N154", "T29", "A", "Requires Dominion and Appalachian Power to list each rate adjustment clause and its amount on residential bills and post related information online."),
    ("N189", "T29", "A", "Requires owners of generating facilities of one megawatt or more to report monthly output and capacity factor annually to the Commission, which publishes a compilation."),
    ("N215", "T29", "A", "Requires utilities and licensed suppliers that belong to a regional transmission entity to report their votes there to the Commission each year."),
    ("N245", "T29", "A", "Requires utilities and licensed suppliers that belong to a regional transmission entity to report their votes and related actions to the Commission each year."),
    ("N088", "T30", "A", "Requires the Commission to set a grid utilization standard for Dominion and Appalachian Power and the utilities to run grid utilization programs."),
    ("N116", "T30", "A", "Requires Dominion and Appalachian Power to petition the Commission for approval of grid utilization metrics."),
    ("N099", "T28", "A", "Extends integrated resource plan filing to Appalachian Power, lengthens the planning horizon, adds required analyses and gives stakeholders access to the utility's modeling, while moving filing from every two to every three years."),
    ("N273", "T28", "A", "Extends integrated resource plan filing to Appalachian Power, lengthens the planning horizon, adds required analyses and gives stakeholders access to the utility's modeling, while moving filing from every two to every three years."),
    ("N175", "T28", "A", "Requires Dominion to assess energy storage resources with a power flow model in its integrated resource plan."),
    ("N226", "T28", "A", "Requires Dominion to include renewable portfolio standard compliance forecasting information in its integrated resource plans."),
    ("N076", "T32", "A", "Allows localities to require solar canopies over large nonresidential surface parking areas in land development ordinances."),
    ("N199", "T32", "A", "Allows localities to require solar canopies over large nonresidential surface parking areas in land development ordinances."),
    ("N242", "T32", "A", "Allows localities to require solar canopies over large nonresidential surface parking areas in land development ordinances."),
]

NONE = {
    "N003": "Requires voice service providers to authenticate caller identification.",
    "N005": "Directs a study of air pollution from data center generators.",
    "N006": "Creates an emergency management grant program and a work group.",
    "N008": "Expands local authority over tree conservation during development.",
    "N009": "Adds a town to those that may discount water and sewer fees.",
    "N011": "Directs development of a fisheries climate adaptation plan.",
    "N013": "Assigns liability for vehicle weight violations to the vehicle owner.",
    "N018": "Lets bicycle and scooter riders yield at stop signs under conditions.",
    "N021": "Adds weapons offenses to the gang predicate criminal act definition.",
    "N023": "Requires apprentice licenses for trades work toward tradesman licensure.",
    "N024": "Updates child care terminology in the Code.",
    "N025": "Makes the State Water Control Board lead on precipitation design standards.",
    "N026": "Makes DEQ lead on light pollution education and allows Dark Sky Preserve designations.",
    "N028": "Prohibits sale of nitrous oxide delivery devices.",
    "N029": "Requires Governor's Schools to offer school meals.",
    "N030": "Directs one-time Commission proceedings on cost allocation between data centers and other customers.",
    "N032": "Directs a work group on the safety of electric bicycles and scooters.",
    "N034": "Creates a task force on income-qualified energy efficiency and weatherization.",
    "N039": "Directs a work group on performance-based utility regulation.",
    "N044": "Clarifies who may transport persons under emergency custody or temporary detention.",
    "N049": "Requires a local public hearing before conveying public land interests for utility or data center uses.",
    "N051": "Directs the Department of Energy to evaluate demand response programs and report.",
    "N055": "Limits how often a utility may raise a budget-plan customer's monthly payment and requires notice.",
    "N056": "Directs the Department of Energy to plan for use of data center waste heat and report.",
    "N057": "Requires legislative fiscal impact statements to estimate citizen cost impacts.",
    "N058": "Lets utilities file tariffs for charging infrastructure, requires triennial transportation electrification plans and limits utility-owned fast chargers near private ones.",
    "N059": "Lets a large cooperative member petition to build a substation and transfer it to the cooperative.",
    "N060": "Adds data center revenue to the school funding composite index.",
    "N061": "Directs an analysis of existing electric infrastructure for cost-saving alternatives and a report.",
    "N065": "Changes reclamation tax rate setting and entrance fees for the coal surface mining pool fund.",
    "N066": "Requires PFAS monitoring of industrial wastewater sources.",
    "N069": "Raises the maximum local court cost assessment for courthouse and jail facilities.",
    "N071": "Requires landlords to keep and provide records of tenant utility billing under submetering or allocation systems.",
    "N077": "Requires utilities to consult localities when trimming vegetation in public parks.",
    "N078": "Defines agrivoltaics and convenes an advisory panel.",
    "N079": "Sets officer suspension, study and meeting rules for certain towns.",
    "N083": "Defines agrivoltaics and convenes an advisory panel.",
    "N092": "Directs the Commission to conduct an all-source competitive procurement process for two utilities.",
    "N101": "Creates a task force on income-qualified energy efficiency and weatherization.",
    "N102": "Sets operating and registration rules for kei vehicles.",
    "N107": "Adds mental health history to bail considerations.",
    "N111": "Directs a work group on performance-based utility regulation.",
    "N113": "Allows water and sewer utilities to offer discounted rates to low-income customers.",
    "N117": "Creates an income tax credit for real property taxes.",
    "N119": "Directs a work group on load flexibility protocols for large customers.",
    "N121": "Directs pursuit of a pediatric early literacy pilot under FAMIS.",
    "N122": "Sets requirements for motor vehicle glass repair shops.",
    "N124": "Directs a Commission investigation of renewable portfolio standard incentives and a report.",
    "N126": "Creates a solar-and-battery resilience hub pilot program.",
    "N127": "Creates an Office of the Public Utility Ombudsman at the Commission.",
    "N128": "Requires climate change instructional materials to be made available to school boards.",
    "N135": "Permits Dominion and Appalachian Power to join a regional energy market.",
    "N140": "Exempts off-grid homeowners from Building Code electrical provisions.",
    "N148": "Directs one-time Commission proceedings on cost allocation between data centers and other customers.",
    "N149": "Allows localities to require large organic waste generators to divert that waste.",
    "N151": "Creates a tax credit for sustainable aviation fuel production.",
    "N153": "Expands the offense of damaging public utility or critical infrastructure equipment.",
    "N155": "Sets requirements for motor vehicle glass repair shops.",
    "N161": "Renames the Commission on Electric Utility Regulation and broadens its scope.",
    "N162": "Expands the offense of damaging public utility or critical infrastructure equipment.",
    "N163": "Lets a large cooperative member petition to build a substation and transfer it to the cooperative.",
    "N164": "Limits landlord pre-tenancy fees and security deposits.",
    "N168": "Adds weapons offenses to the gang predicate criminal act definition.",
    "N170": "Changes qualifications for division superintendents.",
    "N182": "Removes the hepatitis B vaccine from required childhood immunizations.",
    "N183": "Changes performance guarantee limits and release rules in subdivision ordinances.",
    "N184": "Excludes public utility account numbers from mandatory FOIA disclosure.",
    "N185": "Requires open captioning screenings at motion picture theaters.",
    "N187": "Prohibits sale of nitrous oxide delivery devices.",
    "N191": "Requires bicycle and scooter riders to obey bicycle signals.",
    "N197": "Adds communications facilities to the offense of damaging public utilities.",
    "N202": "Creates a Distributed Energy Resources Task Force that sunsets in 2027.",
    "N205": "Renames the Commission on Electric Utility Regulation and broadens its scope.",
    "N207": "Authorizes green warning lights on certain highway work vehicles.",
    "N209": "Requires health insurance coverage of speech therapy for stuttering.",
    "N214": "Requires sickle cell disease training for school nurses.",
    "N219": "Requires propane fitters to offer removal and reimbursement when a customer ends service.",
    "N220": "Directs a work group on load flexibility protocols for large customers.",
    "N222": "Authorizes a land exchange at Leesylvania State Park.",
    "N223": "Adds a meal credit donation program to the Hunger-Free Campus grant criteria.",
    "N227": "Allows water and sewer utilities to offer discounted rates to low-income customers.",
    "N229": "Lets localities require helmets for children on scooters and motorized skateboards.",
    "N231": "Defines agrivoltaics and convenes an advisory panel.",
    "N233": "Creates a separate personal property tax class for electric landscaping equipment.",
    "N238": "Requires certain landlords to give tenants itemized statements of rent and utility charges on request.",
    "N243": "Directs an analysis of existing electric infrastructure for cost-saving alternatives and a report.",
    "N244": "Creates a Distributed Energy Resources Task Force that sunsets in 2027.",
    "N247": "Exempts sealed affidavits from being left at a searched residence.",
    "N248": "Adds a town to those that may discount water and sewer fees.",
    "N250": "Authorizes green warning lights on farm vehicles.",
    "N251": "Creates a grant program for localities using waste to energy plants.",
    "N252": "Establishes a clean energy research and support center.",
    "N254": "Directs a work group on a carbon credit fund.",
    "N258": "Requires the Department of Taxation to publish data center sales tax exemption data annually.",
    "N262": "Changes prevailing wage rules and preserves federal labor and mine safety protections in state regulation.",
    "N263": "Authorizes warning lights on Department of Military Affairs emergency vehicles.",
    "N265": "Changes the highway use fee, insurer repair networks and car tax relief distribution.",
    "N266": "States a Commonwealth policy on data center operation, including data center energy and water reporting.",
    "N267": "Sets visitation and dress code rules for state correctional facilities.",
    "N268": "Establishes a clean energy research and support center.",
    "N269": "Prohibits certain maintenance and utility fee provisions in rental agreements.",
    "N270": "Lets utilities file tariffs for charging infrastructure, requires triennial transportation electrification plans and limits utility-owned fast chargers near private ones.",
    "N271": "Changes who may inspect school HVAC systems and what the inspection covers.",
    "N275": "Expands permitted uses of dealer's license plates.",
    "N278": "Limits water utilities to one rate increase application every three years.",
    "N279": "Sets bidding preferences for Virginia compost and allows local organic waste diversion ordinances.",
    "N281": "Makes reliable electricity at low, just and reasonable rates the Commission's primary duty in electric regulation.",
    "N282": "Creates a state government internship coordinator position.",
    "N286": "Makes the Office of Working Lands Preservation trustee of in-lieu fees from small renewable energy projects.",
    "N287": "Expands state agency consultation duties with federally recognized tribes.",
    "N288": "Directs a work group on energy generation and storage by data centers.",
}

rows = ASSIGNED + [(r, "", "none", why) for r, why in NONE.items()]
rows.sort()
with open(TIDY / "rater.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row_id", "topic_id", "end", "reason"])
    w.writerows(rows)

# self-check
topics = {t["id"] for t in json.load(open(TIDY / "new_topics.json"))["topics"]}
with open(TIDY / "unplaced_bills.csv", newline="") as f:
    bills = {r["row_id"] for r in csv.DictReader(f)}
out = list(csv.DictReader(open(TIDY / "rater.csv", newline="")))
assert len(bills) == 128 and {r["row_id"] for r in out} == bills
assert len({(r["row_id"], r["topic_id"]) for r in out}) == len(out)
for r in out:
    assert r["reason"]
    assert (r["end"] == "none" and r["topic_id"] == "") or (r["end"] in {"A", "B", "mixed"} and r["topic_id"] in topics), r
assert not {r["row_id"] for r in out if r["end"] == "none"} & {r[0] for r in ASSIGNED}
print(len(out), "lines;", len(bills), "bills; checks pass")
