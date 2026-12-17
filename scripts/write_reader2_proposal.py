"""Writes reader 2's blind topic proposal for the energy bills. Run: python3 -I scripts/write_reader2_proposal.py"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BILLS = ROOT / "data/axes/energy/blind/energy_bills.csv"
OUT = ROOT / "data/axes/energy/proposals/reader2.json"


def rows(text):
    return ["N" + n.zfill(3) for n in text.split()]


TOPICS = [
    {
        "id": "B1",
        "question": "Amount and timing of renewable energy and storage that electric utilities must procure",
        "end_a": "raises the required amounts, adds new required categories, or moves deadlines earlier",
        "end_b": "repeals, suspends, or delays the requirements, or lowers the payments owed for missing them",
        "scope": "Covers the renewable energy portfolio standard percentages and deadlines, the deficiency payments that enforce them, and the related offshore wind, storage and zero-carbon procurement targets. Out: which sources count toward the standard (B2), rules on carbon-emitting plants (B3), and emissions trading (B4). HB1090 (N208) swaps the standard for an emissions-intensity target and N139 moves solar targets both ways; neither is listed at an end.",
        "end_a_rows": rows("4 40 192 104 190 67 106"),
        "end_b_rows": rows("20 31 93 95 206 230 228 274"),
    },
    {
        "id": "B2",
        "question": "Which energy sources count toward the renewable energy portfolio standard",
        "end_a": "adds sources that count (nuclear, fusion, other zero-carbon generation, remediated mine gas)",
        "end_b": "removes or restricts sources that count (certain waste-to-energy, landfill gas and biomass output)",
        "scope": "Covers only the list of eligible sources and the conditions a source must meet to earn certificates. Out: how much must be procured and by when (B1). A bill that sets aside a share for one source already eligible (geothermal, N104 and N190) is in B1.",
        "end_a_rows": rows("54 181 200 169 150 186 115 139"),
        "end_b_rows": rows("53"),
    },
    {
        "id": "B3",
        "question": "Building, running and retiring power plants that emit carbon dioxide",
        "end_a": "adds conditions before such plants may be built or used, or withholds a benefit from users of them",
        "end_b": "removes limits on building them, exempts plants from the retirement deadline, or prohibits retirement until other conditions are met",
        "scope": "Covers the 2045 retirement requirement, limits on approving new carbon-emitting utility generation, and conditions on carbon-emitting generation located at large customers. Out: emergency backup generators at data centers (one-ended area), renewable procurement amounts (B1), and emissions trading (B4).",
        "end_a_rows": rows("264 195"),
        "end_b_rows": rows("46 123 90 206 230"),
    },
    {
        "id": "B4",
        "question": "Participation in a carbon dioxide allowance trading program for power plants (Regional Greenhouse Gas Initiative)",
        "end_a": "requires the state to establish the allowance auction and rejoin the program",
        "end_b": "repeals the authority for the program, or prohibits utilities from recovering its costs from customers",
        "scope": "Covers the allowance auction, the regulations that cap power plant carbon dioxide emissions for trading, and who bears the cost of allowances. Out: other rules on carbon-emitting plants (B3).",
        "end_a_rows": rows("130 137"),
        "end_b_rows": rows("206 230 90"),
    },
    {
        "id": "B5",
        "question": "Which costs and returns utilities may collect from customers through rates",
        "end_a": "limits or conditions what a utility may recover (caps return on equity, excludes categories of cost, requires refunds or cost sharing, limits how often rates may rise)",
        "end_b": "authorizes or extends recovery of additional costs from customers",
        "scope": "Covers rate of return, fuel and purchased power pass-through, rate adjustment clauses, and named cost categories such as lobbying, advertising, project development and vehicle charging infrastructure. Out: how costs are divided between customer classes such as data centers and households (one-ended area), and bill assistance programs (one-ended area).",
        "end_a_rows": rows("33 80 84 85 198 237 144 131 278"),
        "end_b_rows": rows("123 115 10 22 141 58 270"),
    },
    {
        "id": "B6",
        "question": "Approval of solar and battery storage projects",
        "end_a": "limits the grounds or steps for local approval, makes projects permitted uses, or sets automated or time-limited permitting",
        "end_b": "adds a review step, a fee, or a condition that a project must meet",
        "scope": "Covers local zoning and permitting of ground-mounted solar, storage and residential solar, and state steps laid on top of them. Out: public grants and tax credits for solar (one-ended area), installer contract rules, and rules on small plug-in solar devices in utility law except where they limit local prohibition.",
        "end_a_rows": rows("1 256 70 143 45 42 280 217 15 120"),
        "end_b_rows": rows("203 145"),
    },
    {
        "id": "B7",
        "question": "Approval of new high-voltage transmission lines",
        "end_a": "sets a deadline for the State Corporation Commission to decide applications",
        "end_b": "adds routing restrictions or hearing requirements that a line must satisfy",
        "scope": "Covers Commission proceedings and route requirements for lines of 138 kilovolts or more, and local conveyance of land for lines. Out: undergrounding pilots and who pays for them (one-ended area). N014 and N212 both restrict routes by a priority order and ask for ways to speed siting in existing corridors; they are not listed at an end.",
        "end_a_rows": rows("41 217"),
        "end_b_rows": rows("216 49"),
    },
]

ONE_ENDED = [
    ("Local and state approval of data centers and other large electricity users",
     "adds assessments, hearings, zoning limits, certificates or a moratorium before approval or service",
     "52 201 158 147 180 289 260 97 234 103 224 284 47 204"),
    ("Who pays grid costs caused by data centers and other large electricity users",
     "shifts costs from other customers to the large users, or orders review of whether other customers subsidise them",
     "171 221 118 43 30 148"),
    ("Taxes and tax exemptions for data centers",
     "narrows or conditions the sales tax exemption, adds a tax, or requires disclosure (N019, a lower local tax rate for cleaner backup generators, is the only bill pulling the other way)",
     "27 87 195 249 188 253 258 246"),
    ("Backup generators, air emissions and water use at data centers",
     "adds limits, standards, monitoring or reporting",
     "63 277 255 210 5 37 257 211"),
    ("Bill assistance, weatherization and shutoff rules for residential utility customers",
     "expands eligibility or funding, extends programs, or limits disconnections and fees",
     "109 172 157 10 22 141 81 125 113 227 9 248 75 173 127 55 50 82"),
    ("Customer-owned generation, shared solar and supply from non-utility sellers",
     "expands what customers may own or buy outside the incumbent utility",
     "12 15 94 120 129 36 96 17 194 167 283 62 142 7 166 235 108 114"),
    ("Public grants, tax credits and financing for solar, storage and other clean energy projects",
     "creates or increases public funding",
     "35 179 73 241 276 152 236 218 232 136 126"),
    ("Demand flexibility and grid utilization programs",
     "requires utilities or regulators to set them up",
     "105 134 88 116 193 240"),
    ("Energy efficiency standards for appliances and buildings",
     "sets or raises minimum standards, or adds incentives",
     "48 86 285 159 176"),
    ("Electric vehicles and charging",
     "adds funding, targets or local authority to require charging infrastructure",
     "177 196 98 91 272"),
    ("Prevailing wage and apprenticeship rules on energy construction work",
     "requires prevailing wage or apprentice hours",
     "68 133 112 290"),
    ("Utility political activity and disclosure",
     "prohibits contributions or requires reporting of votes and spending",
     "72 84 215 245 154"),
    ("Liability of fossil fuel producers for climate costs",
     "imposes cost recovery payments on large producers",
     "132 146"),
    ("Local authority to require or restrict equipment (parking-lot solar canopies, gas leaf blowers)",
     "grants localities new authority",
     "76 199 242 16 110"),
    ("Undergrounding of power lines",
     "authorizes undergrounding with localities or local customers paying the added cost",
     "38 178 64"),
    ("State grants for transformer manufacturing and energy workforce training",
     "creates grants or training programs",
     "100 160 213 239 74 138 259"),
]

OFF_SUBJECT_OR_DIRECTIONLESS = rows(
    # off-subject
    "3 6 8 11 13 18 21 23 24 25 26 28 29 32 44 57 60 66 69 79 102 107 117 121 122 149 153 155 162 164 168 170 "
    "182 183 184 185 187 191 197 207 209 214 222 223 229 238 247 250 262 263 265 267 269 271 275 279 282 287 "
    "65 71 128 140 219 225 254 "
    # energy but administrative, study-only, or no clear direction
    "39 111 51 61 243 119 220 124 161 205 189 202 244 252 268 288 56 34 101 78 83 231 99 273 226 175 286 "
    "2 165 14 212 59 163 77 92 135 174 208 251 89 261 266 281 156"
)

NOTES = (
    "I read all 290 rows and grouped bills by the legal change each makes, then kept as topics only the groups where "
    "bills change the law in opposite directions. Most opposition in this file is around the 2020 clean-energy "
    "requirements on utilities, which I split into four axes (amount and timing, eligible sources, carbon-emitting "
    "plants, emissions trading) because single bills take different positions on each. Most data center, consumer "
    "assistance and customer-generation bills pull the same way, so they are listed as one-ended areas. Rows can "
    "appear in more than one list when one bill makes changes on more than one question."
)


def build():
    known = {r["row_id"] for r in csv.DictReader(BILLS.open(newline="", encoding="utf-8"))}
    one_ended = [{"name": n, "direction": d, "rows": rows(r)} for n, d, r in ONE_ENDED]
    in_topics = {x for t in TOPICS for x in t["end_a_rows"] + t["end_b_rows"]}
    off = [x for x in dict.fromkeys(OFF_SUBJECT_OR_DIRECTIONLESS) if x not in in_topics]
    used = in_topics | {x for o in one_ended for x in o["rows"]} | set(off)
    assert used <= known, sorted(used - known)
    for t in TOPICS:
        assert t["end_a_rows"] and t["end_b_rows"], t["id"]
        assert not set(t["end_a_rows"]) & set(t["end_b_rows"]), t["id"]
    return {"topics": TOPICS, "one_ended": one_ended, "off_subject_or_directionless": off, "notes": NOTES}


if __name__ == "__main__":
    result = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for t in result["topics"]:
        print(t["id"], len(t["end_a_rows"]), len(t["end_b_rows"]))
    print("one-ended", [len(o["rows"]) for o in result["one_ended"]], "off", len(result["off_subject_or_directionless"]))
