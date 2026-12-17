import csv
rows=list(csv.DictReader(open('data/axes/energy/blind/energy_bills.csv',newline='')))
print(len(rows), rows[0].keys())
for i in range(0,len(rows),30):
    with open(f'data/axes/energy/work/rater2/p{i//30:02d}.txt','w') as f:
        for r in rows[i:i+30]:
            f.write(f"## {r['row_id']} | {r['bill_number']} | {r['title']}\n{r['summary']}\n\n")
