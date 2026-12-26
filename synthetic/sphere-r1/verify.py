import csv,itertools,json,pathlib
r=pathlib.Path(__file__).resolve().parent
D=range(80,301,20); B=(320,520)
rows=list(csv.DictReader((r/'raw.csv').open(encoding='utf-8')))
expected={}
for durations in itertools.product(D,repeat=2):
 for budget in B:
  for arm in ('mean_active','slots','fixed_mean','open_loop'):
   d1,d2=durations; category='primary' if arm in ('mean_active','slots') else 'control'
   success=int(arm!='mean_active' and d1+d2<=budget)
   alias=int(arm=='mean_active')
   completed=1+success
   elapsed=d1 if alias else min(d1+d2,budget)
   expected[(category,d1,d2,'00',budget,arm)]=(success,completed,elapsed,completed,alias,1-success-alias)
for d in D:
 for budget in B:
  for arm in ('mean_active','slots','fixed_mean','open_loop'):
   expected[('single',d,0,'0',budget,arm)]=(1,1,d,1,0,0)
   a=int(arm=='mean_active')
   expected[('one_already',0,d,'10',budget,arm)]=(1-a,2-a,0 if a else d,1-a,a,0)
seen=set()
for row in rows:
 k=(row['category'],int(row['d1']),int(row['d2']),row['initial'],int(row['budget']),row['arm'])
 v=tuple(int(row[f]) for f in ('success','completed','elapsed','moves','alias_stop','timeout'))
 assert k not in seen and k in expected and expected[k]==v,(k,v,expected.get(k));seen.add(k)
assert seen==set(expected)
s=json.loads((r/'summary.json').read_text(encoding='utf-8'))
for x in s:
 sel=[v for k,v in expected.items() if (k[0],k[5],k[4])==(x['category'],x['arm'],x['budget'])]
 assert [x[k] for k in ('n','success','alias_stop','timeout')]==[len(sel),sum(v[0] for v in sel),sum(v[4] for v in sel),sum(v[5] for v in sel)]
print('PASS',len(rows),'raw rows; independently derived analytic expectations; summary',len(s),'rows')
