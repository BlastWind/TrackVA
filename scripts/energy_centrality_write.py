"""Write one rater's centrality calls for energy bill-topic links, then check them.

Run: python3 -I scripts/energy_centrality_write.py
Every call below was decided by the rater from title and summary; no keyword rules.
"""
import csv
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "data/axes/energy/centrality"
M, S = "main", "secondary"

# Companion bills share a summary, so they share a call.
SURPLUS = [("T01", M, "Requiring utilities to seek and select zero-carbon and storage proposals on surplus interconnection sites is the bill's central directive."),
           ("T06", S, "The waiver of extra interconnection and permitting steps for storage charging is one supporting provision of a bill about surplus interconnection procurement.")]
REPEAL = [("T01", M, "Repealing the provisions on developing solar, wind, offshore wind and storage capacity is one of the bill's co-equal repeals."),
          ("T03", M, "Repealing the emission-reduction regulations and the bar on approving new carbon-emitting utility plants is one of the bill's co-equal repeals."),
          ("T04", M, "Repealing the authority for the allowance auction program is part of the first listed repeal and co-equal with the others.")]
DELAY = [("T01", M, "Pausing the annual renewable percentages and moving the 100 percent deadlines back is the bill's chief purpose."),
         ("T03", S, "Shifting the period for emission-reduction regulations is an added provision following from the delayed renewable timeline.")]
ZERO_CARBON = [("T02", M, "Making zero-carbon facilities eligible sources under the portfolio standard is one of the bill's two purposes."),
               ("T14", M, "Widening what accelerated renewable energy buyers may contract for is the bill's other co-equal purpose.")]
WEATHER = [("T16", M, "Setting funding levels for and extending the energy assistance and weatherization pilot programs is the bill's chief purpose."),
           ("T05", S, "The allowance for recovering costs of certain approved electrical facilities is a closing side provision.")]
FLEX = [("T19", M, "Directing the Commission to establish demand flexibility programs is the bill's chief purpose."),
        ("T09", M, "The title and summary frame the programs as measures for high energy demand customers, making this a co-equal subject.")]
SOLAR_LABOR = [("T20", M, "Prevailing wage and apprenticeship requirements for solar facility work are the bill's chief purpose."),
               ("T15", M, "The full state and local tax exemption for certified solar facilities is a second substantial purpose named in the summary heading.")]

CALLS = {
    "HB1065": SURPLUS, "SB508": SURPLUS,
    "SB69": REPEAL, "SB752": REPEAL,
    "HB1031": DELAY, "SB562": DELAY,
    "SB470": ZERO_CARBON, "HB565": ZERO_CARBON,
    "HB369": [("T02", M, "Adding fusion and nuclear to the zero-carbon definition used for the portfolio standard is one of the bill's two purposes."),
              ("T14", M, "Extending accelerated-buyer provisions to zero-carbon electricity and requiring terms for advanced clean energy buyers is the other co-equal purpose.")],
    "HB1090": [("T03", M, "Creating an emissions intensity target program to reach net-zero emissions is the bill's chief purpose."),
               ("T01", M, "Repealing the renewable portfolio standard participation requirement once the new program is in place is the co-equal other half of the bill.")],
    "SB333": [("T02", M, "Counting remediated mine gas generation as an eligible portfolio standard resource is named in the summary heading and is a chief purpose."),
              ("T05", S, "Recovery of project costs through base rates is an incidental provision supporting the authorized projects.")],
    "SB512": [("T05", M, "Conditioning rate increases on a net increase in generating capacity is the bill's lead provision and is named in the title."),
              ("T03", M, "The prohibition on retiring generation facilities until an in-state capacity test is met is a co-equal substantive provision."),
              ("T04", S, "The bar on recovering allowance program costs applies only if the Commonwealth rejoins the program and is a contingent closing provision.")],
    "HB1275": [("T05", M, "Permitting a rate adjustment clause to recover project development costs is the bill's chief purpose."),
               ("T03", S, "The exemption of those facilities from retirement requirements is an added provision to the cost recovery bill.")],
    "HB1393": WEATHER, "SB253": WEATHER, "HB634": WEATHER,
    "SB761": [("T05", M, "Prohibiting recovery of certain costs through retail rates is the bill's chief purpose."),
              ("T26", M, "The costs at issue are political influence activities and the bill requires public annual reports on them, making this a co-equal purpose.")],
    "HB466": [("T06", M, "The 180-day deadline covers small renewable energy projects, one of the two kinds of proceeding the bill addresses."),
              ("T07", M, "The 180-day deadline covers certain transmission lines, the other of the two kinds of proceeding the bill addresses.")],
    "HB284": FLEX, "SB371": FLEX,
    "SB758": SOLAR_LABOR, "HB1372": SOLAR_LABOR,
}

rows = [(b, t, c, r) for b, calls in CALLS.items() for t, c, r in calls]
with open(D / "rater.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["bill_number", "topic_id", "centrality", "reason"])
    w.writerows(rows)

# Self-check: same pairs as the input, valid values, a main for every bill.
with open(D / "links.csv", newline="") as f:
    want = [(r["bill_number"], r["topic_id"]) for r in csv.DictReader(f)]
with open(D / "rater.csv", newline="") as f:
    got = list(csv.DictReader(f))
pairs = [(r["bill_number"], r["topic_id"]) for r in got]
assert len(pairs) == len(set(pairs)) and sorted(pairs) == sorted(want), "pairs differ from links.csv"
assert all(r["centrality"] in (M, S) and r["reason"] for r in got)
assert {b for b, _ in want} == {r["bill_number"] for r in got if r["centrality"] == M}, "a bill has no main"
print(len(got), dict(Counter(r["centrality"] for r in got)))
