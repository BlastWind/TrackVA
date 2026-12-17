"""Flatten 2012+ bulk campaign-finance folders (Report.csv + ScheduleA.csv) into the column layout that
flatten_reports.py produces, so analyze_contributions.py runs on it unchanged. Street addresses, phones and emails are dropped.

Usage: python3 -I flatten_bulk_cf.py <raw_dir> <out_all.csv> <out_ga.csv> <folder> [<folder> ...]
  out_all: every committee, latest version of each report.  out_ga: candidate committees for House of Delegates / Senate only.
Bulk files are Windows-1252, not UTF-8. Rows broken by unescaped quotes in the source are skipped and counted.
"""
import collections as C
import csv
import re
import sys

COLS = ["sample_year", "report_id", "committee_code", "committee_name", "office_sought", "district", "election_cycle",
        "period_start", "period_end", "is_amendment", "schedule", "is_individual", "prefix", "first", "middle", "last_or_org",
        "suffix", "city", "state", "zip", "employer", "occupation_or_business", "employment_city_state", "date", "amount",
        "total_to_date", "candidate_name", "party", "committee_type", "filing_type", "amendment_count", "report_uid",
        "committee_contact_id", "folder"]
GA = re.compile(r"deleg|senat", re.I)


def read(path):
    """Yield dict rows; skip rows whose field count is wrong (source has unescaped quotes)."""
    with open(path, encoding="cp1252", errors="replace", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        for row in rd:
            yield dict(zip(head, row)) if len(row) == len(head) else None


def latest(reports):
    """One report per ReportUID: highest AmendmentCount, then highest ReportId."""
    best = {}
    for r in reports:
        k = r["ReportUID"]
        if k not in best or (int(r["AmendmentCount"]), int(r["ReportId"])) > (int(best[k]["AmendmentCount"]), int(best[k]["ReportId"])):
            best[k] = r
    return best


_t = [{"ReportUID": "u", "AmendmentCount": "0", "ReportId": "9"}, {"ReportUID": "u", "AmendmentCount": "2", "ReportId": "5"},
      {"ReportUID": "v", "AmendmentCount": "0", "ReportId": "1"}]
assert {k: v["ReportId"] for k, v in latest(_t).items()} == {"u": "5", "v": "1"}


def main(raw, out_all, out_ga, folders):
    reports, seen_in = {}, C.defaultdict(set)
    for fo in folders:
        bad = 0
        for r in read(f"{raw}/{fo}/Report.csv"):
            if r is None or not r["ReportId"].isdigit() or not r["AmendmentCount"].isdigit():
                bad += 1
                continue
            r["_folder"] = fo
            reports[r["ReportId"]] = r
            seen_in[r["ReportId"]].add(fo)
        print(f"{fo}: Report.csv unparseable rows {bad}")
    keep = {r["ReportId"] for r in latest(reports.values()).values()}
    print(f"report versions {len(reports)}, logical reports (ReportUID) {len(keep)}, superseded versions dropped {len(reports) - len(keep)}; "
          f"ReportIds present in more than one folder {sum(len(v) > 1 for v in seen_in.values())}")
    n = C.Counter()
    seen_line = set()
    with open(out_all, "w", newline="", encoding="utf-8") as fa, open(out_ga, "w", newline="", encoding="utf-8") as fg:
        wa, wg = csv.writer(fa), csv.writer(fg)
        wa.writerow(COLS); wg.writerow(COLS)
        for fo in folders:
            for a in read(f"{raw}/{fo}/ScheduleA.csv"):
                if a is None:
                    n["bad schedule A rows"] += 1
                    continue
                n["schedule A rows read"] += 1
                r = reports.get(a["ReportId"])
                if r is None:
                    n["lines with no report header"] += 1
                    continue
                if a["ScheduleAId"] in seen_line:
                    n["duplicate ScheduleAId (same line in two folders)"] += 1
                    continue
                seen_line.add(a["ScheduleAId"])
                if r["ReportId"] not in keep:
                    n["lines in superseded versions (dropped)"] += 1
                    continue
                n["lines kept"] += 1
                n["kept lines in amended reports"] += r["IsAmendment"] == "True"
                row = [fo[:4], r["ReportId"], r["CommitteeCode"], r["CommitteeName"], r["OfficeSought"], r["District"], r["ElectionCycle"],
                       r["StartDate"][:10], r["EndDate"][:10], r["IsAmendment"].lower(), "A", a["IsIndividual"].lower(), a["Prefix"],
                       a["FirstName"], a["MiddleName"], a["LastOrCompanyName"], a["Suffix"], a["City"], a["StateCode"], a["ZipCode"],
                       a["NameOfEmployer"], a["OccupationOrTypeOfBusiness"], a["PrimaryCityAndStateOfEmploymentOrBusiness"],
                       a["TransactionDate"], a["Amount"], a["TotalToDate"], r["CandidateName"], r["Party"], r["CommitteeType"],
                       r["FilingType"], r["AmendmentCount"], r["ReportUID"], a["CommitteeContactId"], fo]
                wa.writerow(row)
                if r["CommitteeType"].startswith("Candidate") and (GA.search(r["OfficeSought"]) or r["IsGeneralAssembly"] == "True"):
                    n["kept lines, General Assembly candidate committees"] += 1
                    wg.writerow(row)
    for k, v in n.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
