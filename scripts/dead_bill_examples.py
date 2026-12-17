"""Print one example history per way-of-dying from the outputs of lis_csv_analysis.py.
Usage: python3 -I dead_bill_examples.py dead_bills_structured_vs_history.csv History.csv"""
import csv, re, sys

rows = list(csv.DictReader(open(sys.argv[1])))
want = ["Left in", "Passed by indefinitely", "Tabled in", "Failed to report", "Continued to", "Stricken from docket", "Incorporated", "Defeated by Senate", "Stricken at request"]
picks = []
for w in want:
    for r in rows:
        if w in r["final_history_description"] and r not in picks and (w != "Left in" or "laying on the table" in r["subcommittee_history_lines"]):
            picks.append(r)
            break
hist = list(csv.reader(open(sys.argv[2], encoding="latin-1")))
for r in picks:
    print("### {Bill_id}  Failed={Failed} Carried_over={Carried_over} Last_house_committee_id={Last_house_committee_id} Last_senate_committee_id={Last_senate_committee_id} Last_actid={Last_actid}".format(**r))
    for x in hist:
        if x[0] == r["Bill_id"] and not re.search(r"Impact statement|Prefiled|printed|Read |Engross|Constitutional", x[2]):
            print("   ", x[1], "|", x[2], "|", x[3])
