import numpy as np,csv
N=4096
g=np.random.default_rng(2601)
W=g.normal(size=(N,5))
def run(period,mode,flip=1,cut=False,invert=False):
 # empirical next bit by past 8 primary bits; backup recorded separately
 hist=np.zeros((256,2),int); state=0; trace=np.zeros(N); energy=np.full(N,1000.)
 out=[]; prev=np.zeros(N,bool)
 for t in range(-479,17):
  scheduled=int(t%period==0) if period else int(random[t+479])
  truth=scheduled
  if mode=='E' and t>0 or mode in 'AB' and t==period:truth=0
  eye=0 if mode=='D' and t>0 else truth
  p=(hist[state,1]+1)/(hist[state].sum()+2)
  # unbiased random motor wiring, no error term or reward
  score=W[:,0]+W[:,1]*(0 if cut and t==period else p)+W[:,2]*eye+W[:,3]*trace+W[:,4]*prev
  paid=(flip*score>0)&(energy>=.12)
  energy[paid]-=.12
  trace=np.where(paid,2*(1-truth if invert and t>=4 else truth)-1,trace*.75)
  if t>=0:out.append((p,eye,paid.copy(),trace.copy()))
  prev=paid;hist[state,eye]+=1;state=(2*state+eye)%256
 return out
random=g.random(497)<.25;random[479]=1
with open('ticks.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['group','tick','prediction','primary','absolute_error','paid','reverse_paid'])
 for m,k in zip('ABCDE46',[4,6,0,4,4,4,6]):
  a=run(k,m);b=run(k,m,-1)
  for t,((p,x,r,_),rev) in enumerate(zip(a,b)):
   w.writerow([m,t,p,x,abs(x-p),r.sum(),rev[2].sum()])
  if m=='D':d=a
  if m=='E':e=a
  if m=='4':normal=a
  if m=='6':six=a
  if m in 'ABC':print(m,[(t,round(abs(p-x),3),r.sum()) for t,(p,x,r,_) in enumerate(a[1:8],1)])
for t in range(5):assert np.array_equal(d[t][2],e[t][2])
r=d[4][2];n=normal[4][2]
print('paid,normal,new,lost,first after 3 quiet',r.sum(),n.sum(),(r&~n).sum(),(n&~r).sum(),(r&~(d[1][2]|d[2][2]|d[3][2])).sum())
print('next different', (d[5][2]!=e[5][2]).sum())
for a in [d,e]:
 print('stop next, stop to 16', (r&~a[5][2]).sum(),(r&~np.any([v[2] for v in a[5:]],axis=0)).sum())
print('both omissions only', (r&~n&run(6,'B')[6][2]&~six[6][2]).sum())
both=r&~n&run(6,'B')[6][2]&~six[6][2]
keep=both&~run(4,'D',cut=True)[4][2]&~run(6,'B',cut=True)[6][2]
print('needs prediction at both',keep.sum(),'also changes next',(keep&(d[5][2]!=e[5][2])).sum())
inv=run(4,'D',invert=True)
assert np.array_equal(inv[5][2],e[5][2])
print('both stop through 16',(r&~np.any([v[2] for v in d[5:]+e[5:]],axis=0)).sum())
np.savetxt('pairs.csv',np.column_stack([np.arange(N),n,r,d[5][2],e[5][2],both,keep]),fmt='%d',delimiter=',',header='id,normal4,missing4,D5,E5,both,needs_prediction',comments='')
