import csv, json, pathlib, sys, time
root=pathlib.Path(__file__).resolve().parent
C=json.loads((root/'contract.json').read_text(encoding='utf-8-sig'))
assert C['template_only'] is False
D=C['durations']; B=(320,520); t0=time.monotonic()
def encode(state, kind):
    # All target-pot features at the stove identical; off-stove features ignored by this deliberately lossy pooling.
    if kind=='mean_active': return (int(any(state)),0)
    if kind=='slots': return tuple(state)
    if kind=='fixed_mean': return (sum(state),len(state)) # fixed-denominator mean in exact rational form
    if kind=='open_loop': return None
    raise ValueError(kind)
def roll(durations,budget,kind,initial):
    state=list(initial); elapsed=0; actions=0; alias_stop=False
    while elapsed<budget and not all(state):
        if kind!='open_loop' and encode(state,kind)==encode([1]*len(state),kind):
            alias_stop=True; break # policy idles thereafter; evaluator does not mark success
        idx=state.index(0) # shared abstract motor primitive; not learned vision/manipulation
        dt=durations[idx]
        if elapsed+dt>budget: elapsed=budget; break
        elapsed+=dt; state[idx]=1; actions+=1
    return {'success':int(all(state)), 'completed':sum(state), 'elapsed':elapsed, 'moves':actions,'alias_stop':int(alias_stop),'timeout':int(not all(state) and not alias_stop)}
rows=[]
for d1 in D:
  for d2 in D:
    for budget in B:
      for kind in ('mean_active','slots','fixed_mean','open_loop'):
        category='primary' if kind in ('mean_active','slots') else 'control'
        rows.append(dict(category=category,d1=d1,d2=d2,initial='00',budget=budget,arm=kind,**roll((d1,d2),budget,kind,(0,0))))
for d1 in D:
  for budget in B:
    for kind in ('mean_active','slots','fixed_mean','open_loop'):
      rows.append(dict(category='single',d1=d1,d2=0,initial='0',budget=budget,arm=kind,**roll((d1,),budget,kind,(0,))))
      rows.append(dict(category='one_already',d1=0,d2=d1,initial='10',budget=budget,arm=kind,**roll((0,d1),budget,kind,(1,0))))
with (root/'raw.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary=[]
for cat in ('primary','control','single','one_already'):
  for arm in ('mean_active','slots','fixed_mean','open_loop'):
    for budget in B:
      rr=[r for r in rows if (r['category'],r['arm'],r['budget'])==(cat,arm,budget)]
      if rr: summary.append(dict(category=cat,arm=arm,budget=budget,n=len(rr),success=sum(r['success'] for r in rr),alias_stop=sum(r['alias_stop'] for r in rr),timeout=sum(r['timeout'] for r in rr)))
(root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2));print('rows',len(rows),'wall_s',round(time.monotonic()-t0,6))
