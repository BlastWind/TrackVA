import csv, glob, json, collections
W='data/axes/energy/'
topics={t['id'] for t in json.load(open(W+'assign/topics.json'))['topics']}
ids=[r['row_id'] for r in csv.DictReader(open(W+'blind/energy_bills.csv',newline=''))]
rows=[]
for f in sorted(glob.glob(W+'work/rater2/a0*.txt')):
    for line in open(f):
        if line.strip():
            p=line.rstrip('\n').split('|'); assert len(p)==4,line; rows.append(p)
seen=set()
for rid,t,e,reason in rows:
    assert rid in ids,rid
    assert (t=='' and e=='none') or (t in topics and e in('A','B','mixed')),(rid,t,e)
    assert (rid,t) not in seen,(rid,t); seen.add((rid,t))
    assert reason.strip()
by=collections.defaultdict(list)
for r in rows: by[r[0]].append(r)
assert set(by)==set(ids) and len(ids)==290, set(ids)-set(by)
for rid,rs in by.items(): assert len(rs)==1 or all(r[1] for r in rs),rid
with open(W+'assign/rater2.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['row_id','topic_id','end','reason']); w.writerows(rows)
print('bills',len(by),'lines',len(rows),'no-topic',sum(1 for r in rows if r[2]=='none'))
c=collections.Counter((r[1],r[2]) for r in rows if r[1])
for t in sorted(topics): print(t,{e:c[(t,e)] for e in('A','B','mixed') if c[(t,e)]})
