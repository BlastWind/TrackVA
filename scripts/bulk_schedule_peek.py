"""Look at the non-contribution schedules of one 2012+ bulk folder: row counts, coded columns, and whether Schedule D lines
add up to the report's own Schedule D total (Schedule G). Prints counts only, no names.

Usage: python3 -I bulk_schedule_peek.py <raw_dir>/<folder>
"""
import collections as C
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
from flatten_bulk_cf import read  # noqa: E402

CODED = {"B": ["ValuationBasis"], "C": ["ReceiptType"], "E": ["TransactionType"], "F": ["PurposeOfObligation"], "I": ["TypeOfDisposition"]}
num = lambda s: float(s) if s.replace(".", "", 1).replace("-", "", 1).isdigit() else 0.0
assert num(".07") == 0.07 and num("x") == 0.0 and num("-5.50") == -5.5


def main(d):
    dsum = C.Counter()
    for L in "BCDEFGHI":
        rows = [r for r in read(f"{d}/Schedule{L}.csv")]
        ok = [r for r in rows if r]
        print(f"Schedule{L}: {len(ok)} rows, {len(rows) - len(ok)} unparseable, ${sum(num(r.get('Amount', '')) for r in ok):,.0f} in Amount")
        for c in CODED.get(L, []):
            v = C.Counter(r[c].strip().lower() for r in ok)
            print(f"   {c}: {len(v)} distinct, blank {v['']}, top {v.most_common(12)}")
        if L == "D":
            for r in ok:
                dsum[r["ReportId"]] += num(r["Amount"])
        if L == "G":
            g = {r["ReportId"]: num(r["ScheduleDTotal"]) for r in ok}
            both = [k for k in g if g[k] or dsum[k]]
            print(f"   reports with expenditures: {len(both)}; Schedule D lines sum to ScheduleDTotal within $0.01: "
                  f"{sum(abs(g[k] - dsum[k]) < 0.011 for k in both)}; total of lines ${sum(dsum[k] for k in both):,.0f} vs totals ${sum(g[k] for k in both):,.0f}")
        if L == "H":
            for c in ("TotalInKindAndExpenditures", "LoansPaidTotal", "ScheduleITotal", "TotalPaymentsMade", "TotalUnPaidDebts"):
                print(f"   sum {c}: ${sum(num(r[c]) for r in ok):,.0f}")


if __name__ == "__main__":
    main(sys.argv[1])
