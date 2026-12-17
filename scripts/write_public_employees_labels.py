"""Turn my hand-written labels (row_id|label|reason, one per line) into the labels CSV, and check them."""
import csv, re, collections
W = __file__.rsplit('/scripts/', 1)[0]
ids = [r['row_id'] for r in csv.DictReader(open(W + '/data/partB/blind/public_employees_bills.csv'))]
rows = [l.split('|') for l in open(W + '/scripts/public_employees_labels_raw.txt').read().split('\n') if l.strip()]
assert all(len(r) == 3 for r in rows), [r[0] for r in rows if len(r) != 3]
assert [r[0] for r in rows] == ids, 'row_ids differ from input'
assert len(set(ids)) == len(ids) == len(rows)
assert all(r[1] in ('pro', 'anti', 'unrelated') for r in rows)
# count sentence ends, ignoring decimal points like $15.00 and "No." abbreviations
bad = [r[0] for r in rows if len(re.findall(r'\.(?=\s|$)', r[2])) != 2]
assert not bad, ('not two sentences', bad)
with open(W + '/data/partB/labels/public_employees_labels.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['row_id', 'label', 'reason']); w.writerows(rows)
back = list(csv.DictReader(open(W + '/data/partB/labels/public_employees_labels.csv')))
assert [b['row_id'] for b in back] == ids
print(len(back), collections.Counter(b['label'] for b in back))
