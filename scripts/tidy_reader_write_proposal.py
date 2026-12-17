"""Writes data/axes/energy/tidy/proposal.json (tidy_reader). Run: python3 -I scripts/tidy_reader_write_proposal.py"""
import csv
import json
from pathlib import Path

TIDY = Path(__file__).resolve().parent.parent / "data/axes/energy/tidy"

proposal = {
    "drop": ["T17"],
    "new_topics": [
        {
            "id": "T28",
            "question": "Contents and process of the long-term resource plans electric utilities file with the State Corporation Commission",
            "end_a": "adds required analyses or content, extends the plans to more utilities, or adds stakeholder access and review steps",
            "end_b": "removes required analyses or content, exempts utilities from filing, or removes stakeholder access and review steps",
            "scope": "In: bills that change what an integrated resource plan must contain, who must file one, or how it is reviewed. Out: plans on other subjects (for example transportation electrification plans, which belong with electric vehicle charging), one-off studies, and bills that set procurement amounts directly (T01). A bill that both adds content and lowers filing frequency is placed by its predominant effect.",
            "end_a_rows": ["N099", "N273", "N175", "N226"],
            "end_b_rows": [],
        },
        {
            "id": "T29",
            "question": "Recurring data that electric utilities and power plant owners must report to regulators or show to customers",
            "end_a": "requires additional recurring reports, public data or itemized information on customer bills",
            "end_b": "removes or reduces such reporting or bill-itemization requirements",
            "scope": "In: standing duties to hand over or publish operating data, such as disconnection counts, votes cast at the regional transmission entity, plant output, or the rate adjustment clauses on a bill. Out: planning documents (T28), performance standards (T30), one-time studies and work groups, lobbying and political-spending disclosure (T26), and reporting by data centers (T12). This is the narrowed successor to T17: disclosure only, no planning or oversight duties.",
            "end_a_rows": ["N075", "N173", "N215", "N245", "N189", "N154"],
            "end_b_rows": [],
        },
        {
            "id": "T30",
            "question": "Standards for how fully electric utilities use their existing grid infrastructure",
            "end_a": "requires utilities to adopt grid utilization metrics, standards or programs",
            "end_b": "removes or limits such metrics, standards or programs",
            "scope": "In: bills that make utilities measure, meet or report against a utilization standard for existing wires and substations. Out: studies of existing infrastructure, demand response programs as such (T19), and conditions placed on individual large users (T09).",
            "end_a_rows": ["N088", "N116"],
            "end_b_rows": [],
        },
        {
            "id": "T31",
            "question": "Utility-run programs that install energy upgrades at a customer's premises and recover the cost through a charge on that customer's bill",
            "end_a": "requires or authorizes utilities to offer such programs",
            "end_b": "prohibits or limits such programs",
            "scope": "In: on-bill energy upgrade programs where the cost follows the meter. Out: state-funded grants, credits and loans (T15), weatherization and bill assistance for low-income customers (T16), and task forces studying efficiency programs.",
            "end_a_rows": ["N050", "N082"],
            "end_b_rows": [],
        },
        {
            "id": "T32",
            "question": "Local authority to require solar installations as a condition of new development",
            "end_a": "grants or widens local authority to require solar installations",
            "end_b": "removes or narrows such authority",
            "scope": "In: bills letting localities mandate solar (for example canopies over large parking areas) in land development ordinances. Out: approval of stand-alone solar and storage projects (T06), customer-owned solar rules (T13), and financial support (T15).",
            "end_a_rows": ["N076", "N199", "N242"],
            "end_b_rows": [],
        },
    ],
    "t17_bills_left_without_topic": [
        {"row_id": "N092", "why": "All-source competitive procurement run by the Commission; no other bill in the file raises the question of how utilities must procure new resources."},
        {"row_id": "N058", "why": "Mainly about utility-owned electric vehicle charging infrastructure and where utilities may build fast chargers; the triennial plan filing is incidental. Fits existing T18 better than any new topic."},
        {"row_id": "N270", "why": "Senate companion of N058; same reason."},
        {"row_id": "N281", "why": "Listed in case it was a T17 bill: states the Commission's primary duty (reliable electricity at low rates); no other bill raises this question."},
        {"row_id": "N127", "why": "Listed in case it was a T17 bill: creates a Public Utility Ombudsman office; single bill and largely administrative."},
        {"row_id": "N030", "why": "Listed in case it was a T17 bill: directs a Commission proceeding on data center cost allocation, a fact-finding step rather than a change in the rule; subject matter is existing T10."},
        {"row_id": "N148", "why": "Senate companion of N030; same reason."},
    ],
    "notes": (
        "The CSV does not mark which 15 bills were in T17, so membership was inferred from the summaries. The inferred 15 are "
        "N099, N273, N175, N226 (now T28); N075, N173, N215, N245, N189, N154 (now T29); N088, N116 (now T30); and N092, N058, N270 "
        "(left without topic). N281, N127, N030 and N148 are the other plausible T17 members and are also listed as left without topic; "
        "check the list against the real assignments. T17 is dropped; T29 is its narrowed successor under a new id (disclosure only). "
        "All bills in this file sit at end_a of every new topic. N099 and N273 also lower filing frequency from every two to every three "
        "years, which is an end_b element inside a predominantly end_a bill. T31 and two of the three pairs in T29 are House/Senate "
        "companions, so they represent fewer distinct proposals than the row counts suggest."
    ),
}

with open(TIDY / "unplaced_bills.csv", newline="") as f:
    known = {r["row_id"] for r in csv.DictReader(f)}
placed = [r for t in proposal["new_topics"] for r in t["end_a_rows"] + t["end_b_rows"]]
left = [b["row_id"] for b in proposal["t17_bills_left_without_topic"]]
assert len(known) == 128
assert set(placed + left) <= known, set(placed + left) - known
assert len(set(placed + left)) == len(placed + left), "row in two places"
assert all(len(t["end_a_rows"] + t["end_b_rows"]) >= 2 for t in proposal["new_topics"])

(TIDY / "proposal.json").write_text(json.dumps(proposal, indent=1) + "\n")
print("wrote", TIDY / "proposal.json", "placed", len(placed), "left", len(left))
