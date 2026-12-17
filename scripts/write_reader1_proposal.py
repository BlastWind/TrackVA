"""Writes reader1's blind topic proposal for the energy bills. Run: python3 -I scripts/write_reader1_proposal.py"""
import json
import os
import re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "axes", "energy", "proposals", "reader1.json")


def rows(text):
    return ["N%03d" % int(n) for n in text.split()]


topics = [
    {
        "id": "A1",
        "question": "Renewable and zero-carbon procurement requirements on electric utilities",
        "end_a": "raises, adds or accelerates the amounts of renewable, zero-carbon or storage capacity utilities must procure",
        "end_b": "repeals, suspends, delays or removes the penalties behind those requirements",
        "scope": "Covers the size, timing and enforcement of the renewable energy portfolio standard and the related offshore wind, storage and zero-carbon procurement targets for Dominion and Appalachian Power. Out: which technologies count as eligible (A2), limits on carbon-emitting plants themselves (A3), and subsidies or customer programs that carry no utility mandate.",
        "end_a_rows": rows("4 40 192 104 190 67 106"),
        "end_b_rows": rows("20 31 93 95 228 274 206 230"),
    },
    {
        "id": "A2",
        "question": "Which energy sources count toward the renewable portfolio standard",
        "end_a": "adds sources (nuclear, fusion, other zero-carbon generation, remediated mine gas) to those that count",
        "end_b": "removes or narrows sources (certain biomass, waste-to-energy, landfill gas, thermal credits) that count",
        "scope": "Covers the definition of eligible sources and certificates under the standard, not the size of the requirement (A1). Bills that keep the requirement's size but change what satisfies it belong here.",
        "end_a_rows": rows("54 181 200 169 150 186 139 115"),
        "end_b_rows": rows("53"),
    },
    {
        "id": "A3",
        "question": "Limits on carbon-emitting electricity generation",
        "end_a": "requires or adds carbon-emission limits, allowance trading, or prior tests before new carbon-emitting plants are approved",
        "end_b": "repeals or delays those limits, or exempts plants from retirement requirements or emission rules",
        "scope": "Covers the Regional Greenhouse Gas Initiative trading program, carbon-dioxide regulations for power plants, the 2045 retirement requirement for carbon-emitting units and conditions on approving new ones. Out: renewable procurement quotas (A1), backup generators at data centers, and liability of fuel producers for climate costs (one-ended).",
        "end_a_rows": rows("130 137 264"),
        "end_b_rows": rows("46 123 90 206 230 228 274 89"),
    },
    {
        "id": "A4",
        "question": "Costs and returns electric utilities may recover from customers through rates",
        "end_a": "limits, conditions or shifts to the utility the costs and returns it may recover through rates",
        "end_b": "authorises or extends recovery of utility costs through rates or rate adjustment clauses",
        "scope": "Covers what a utility may charge its customers as a whole: return on equity, fuel-cost pass-through, project development costs, political and advertising spending, refunds. Out: how costs are split between customer classes such as data centers and households (one-ended area), and bill assistance for low-income customers.",
        "end_a_rows": rows("84 198 237 85 144 33 80 90 131"),
        "end_b_rows": rows("123 10 22 141 115"),
    },
    {
        "id": "A5",
        "question": "Approval and siting of energy generation, storage and transmission facilities",
        "end_a": "shortens approval timelines or limits the grounds on which a facility can be refused",
        "end_b": "adds siting restrictions, review steps or hearings before a facility can be approved",
        "scope": "Covers state and local approval of solar farms, battery storage and transmission lines: deadlines for decisions, by-right or criteria-based permitting, routing restrictions, hearings. Out: siting of data centers (a load, not an energy facility; one-ended area), who pays for undergrounding lines, and rooftop or plug-in solar at a customer's home.",
        "end_a_rows": rows("41 217 70 143 1 256 45 42 280"),
        "end_b_rows": rows("216 49 203 14 212"),
    },
]

one_ended = [
    {"name": "Local and state approval of data centers", "direction": "adds site assessments, zoning limits, hearings, a moratorium or state findings before a data center can be approved",
     "rows": rows("52 201 158 147 180 289 97 234 103 260")},
    {"name": "Conditions on electric service to very large users", "direction": "adds conditions, certificates, demand-flexibility duties or permitted delays before large users receive service",
     "rows": rows("47 204 224 284 105 134 174 261")},
    {"name": "Division of grid costs between large users and other customers", "direction": "shifts costs toward data centers and other large users, or orders proceedings to test whether other customers subsidise them",
     "rows": rows("171 221 118 43 30 148")},
    {"name": "Taxes and tax exemptions for data centers", "direction": "narrows or conditions the sales tax exemption, or adds a tax or disclosure (N019 alone lowers a tax, for generator upgrades)",
     "rows": rows("87 195 249 27 188 253 258")},
    {"name": "Backup generators, water use and environmental reporting at data centers", "direction": "adds limits on generator use, emission standards, water-use rules or reporting",
     "rows": rows("63 255 277 210 37 257 211 246")},
    {"name": "Customer-owned, plug-in and shared solar", "direction": "expands who may install or subscribe and removes utility, landlord or size limits",
     "rows": rows("12 15 94 120 129 167 283 62 142 36 17 194 76 199 242")},
    {"name": "Buying or producing power outside the incumbent utility", "direction": "expands the customers and arrangements allowed to use competitive suppliers, on-site generation, third-party providers or a regional market",
     "rows": rows("7 166 235 96 156 59 163 135 92 58 270")},
    {"name": "State financial support for clean energy and efficient equipment", "direction": "creates or enlarges grants, tax credits, financing bodies or funds (N145 alone adds a fee on solar and storage developers)",
     "rows": rows("35 179 73 241 276 159 152 236 218 232 136 176 151 251")},
    {"name": "Electric vehicles and charging", "direction": "adds fleet targets, grants, local authority to require charging readiness, or tax relief",
     "rows": rows("98 177 196 91 272")},
    {"name": "Bill assistance, efficiency help and disconnection protections for household customers", "direction": "expands eligibility, funding, required efficiency programs or protections before and after disconnection",
     "rows": rows("109 172 157 81 125 50 82 55 127 75 173 113 227 9 248")},
    {"name": "Utility planning, reporting and oversight", "direction": "adds planning, disclosure or reporting duties on utilities, or widens regulator and public scrutiny",
     "rows": rows("99 273 154 215 245 189 72 88 116 175 281")},
    {"name": "Virtual power plants and demand response", "direction": "authorises or requires programs that aggregate customer devices or reduce peak demand",
     "rows": rows("108 114 193 240")},
    {"name": "Wage and apprenticeship rules on energy construction", "direction": "requires prevailing wages or apprentice hours on solar, renewable or underground utility work",
     "rows": rows("68 133 112 290")},
    {"name": "Liability of fossil fuel producers for climate costs", "direction": "imposes payments on large fossil fuel extractors and refiners",
     "rows": rows("132 146")},
    {"name": "Energy standards for appliances and buildings", "direction": "sets or tightens minimum efficiency standards (N140 exempts off-grid homes from electrical code provisions, a different question)",
     "rows": rows("48 86 285")},
    {"name": "Requirements on residential solar sellers", "direction": "adds contract, disclosure and penalty rules for solar installation companies",
     "rows": rows("2 165")},
    {"name": "Gas-powered equipment and gas pipelines", "direction": "permits local bans on gas leaf blowers or requires leak-detection standards",
     "rows": rows("16 110 225")},
    {"name": "Undergrounding of power lines", "direction": "permits lines to be placed underground with the added cost paid by the locality or a local levy",
     "rows": rows("38 178 64")},
]

off_subject_or_directionless = rows(
    # not about energy
    "3 6 8 11 13 18 21 23 24 25 26 28 29 32 44 57 60 66 69 79 102 107 117 121 122 149 155 164 168 170 182 183 184 185 187 "
    "191 197 207 209 214 222 223 229 247 250 262 263 265 267 269 271 275 279 282 287 128 153 162 219 65 71 238 "
    # studies, work groups, renamings, administrative or economic-development bills with no direction on an axis
    "5 39 111 51 119 220 56 61 243 124 161 205 202 244 252 268 288 78 83 231 226 254 286 74 138 259 100 160 213 239 126 34 101 "
    "266 19 140 145 208"
)

notes = (
    "Read all 290 rows of the one CSV. A topic was kept only where I could name bills making opposite legal changes on the same question; "
    "areas where every bill pulls one way are listed as one-ended even when large (data centers, distributed solar, bill assistance). "
    "A2 has a single bill at end B (N053). A5 joins solar, storage and transmission approval because N217 treats them together; it could be split. "
    "N206/N230 and N228/N274 sit on both A1 and A3 because each repeals or delays both the procurement standard and the carbon rules. "
    "N139 and N208 are mixed: N139 widens eligible sources while raising some targets and lowering others; N208 replaces the portfolio standard with an emissions-intensity target. "
    "Companion House and Senate bills with identical text are both listed."
)

doc = {"topics": topics, "one_ended": one_ended, "off_subject_or_directionless": off_subject_or_directionless, "notes": notes}

# self-check: ids valid, no row at both ends of one topic, no duplicates within a list
valid = re.compile(r"^N(\d{3})$")
all_lists = [t["end_a_rows"] for t in topics] + [t["end_b_rows"] for t in topics] + [o["rows"] for o in one_ended] + [off_subject_or_directionless]
for lst in all_lists:
    assert len(lst) == len(set(lst)), lst
    for r in lst:
        m = valid.match(r)
        assert m and 1 <= int(m.group(1)) <= 290, r
for t in topics:
    assert t["end_a_rows"] and t["end_b_rows"], t["id"]
    assert not set(t["end_a_rows"]) & set(t["end_b_rows"]), t["id"]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(doc, f, indent=1)
    f.write("\n")

for t in topics:
    print(t["id"], len(t["end_a_rows"]), len(t["end_b_rows"]))
for o in one_ended:
    print(len(o["rows"]), o["name"])
print("off/directionless", len(off_subject_or_directionless))
