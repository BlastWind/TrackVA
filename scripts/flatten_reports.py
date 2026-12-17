"""Flatten cfreports report XMLs (Schedule A cash + Schedule B in-kind contributions) into one CSV.

Usage: python3 -I flatten_reports.py <xml_dir> <out_csv>
XML files are named <year>_<reportid>.xml. Parsed as data only (ElementTree, no entity expansion of external refs).
"""
import csv
import os
import sys
import xml.etree.ElementTree as ET

NS = "{http://www.sbe.virginia.gov}"
COLS = ["sample_year", "report_id", "committee_code", "committee_name", "office_sought", "district",
        "election_cycle", "period_start", "period_end", "is_amendment", "schedule", "is_individual",
        "prefix", "first", "middle", "last_or_org", "suffix", "city", "state", "zip",
        "employer", "occupation_or_business", "employment_city_state", "date", "amount", "total_to_date"]


def txt(el, tag):
    c = el.find(NS + tag) if el is not None else None
    return (c.text or "").strip() if c is not None else ""


def rows(path):
    year, rid = os.path.basename(path)[:-4].split("_")
    root = ET.parse(path).getroot()
    h = root.find(NS + "ReportHeader")
    head = [year, rid, txt(h, "CommitteeCode"), txt(h, "CommitteeName"), txt(h, "OfficeSought"), txt(h, "District"),
            txt(h, "ElectionCycle"), txt(h, "StartDate"), txt(h, "EndDate"), txt(h, "IsAmendment")]
    for sched, li in (("A", "LiA"), ("B", "LiB")):
        for item in root.iter(NS + li):
            c = item.find(NS + "Contributor")
            if c is None:
                continue
            a = c.find(NS + "Address")
            yield head + [sched, c.get("IsIndividual", ""), txt(c, "Prefix"), txt(c, "FirstName"), txt(c, "MiddleName"),
                          txt(c, "LastName"), txt(c, "Suffix"), txt(a, "City"), txt(a, "State"), txt(a, "ZipCode"),
                          txt(c, "NameOfEmployer"), txt(c, "OccupationOrTypeOfBusiness"),
                          txt(c, "PrimaryCityAndStateOfEmploymentOrBusiness"),
                          txt(item, "TransactionDate"), txt(item, "Amount"), txt(item, "TotalToDate")]


def main(xml_dir, out):
    n = bad = 0
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for name in sorted(os.listdir(xml_dir)):
            if not name.endswith(".xml"):
                continue
            try:
                for r in rows(os.path.join(xml_dir, name)):
                    assert len(r) == len(COLS)
                    w.writerow(r)
                    n += 1
            except ET.ParseError as e:
                bad += 1
                print("unparseable", name, e)
    print(n, "contribution rows;", bad, "unparseable files")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
