import numpy as np,itertools,csv
P=np.array(list(itertools.product(range(3),repeat=3)))
cost=(P!=0).sum(1)
S=128;idx=np.arange(S);g=np.random.default_rng(2442401)
t=g.integers(3,size=S);channel=g.integers(1,3,size=S)
def world(n):
 skin=g.integers(2,size=(S,n));truth=g.integers(2,size=(S,n))
 data=g.integers(2,size=(S,n,3,3));data[:,:,:,0]=0
 data[idx,:,t,channel]=truth
 return skin,truth,data
def code(data,p):
 return (np.take_along_axis(data,p[:,None,:,None],axis=3)[:,:,:,0]@[1,2,4])
# learn action-conditional outcome frequencies from binary task feedback
hist=np.zeros((S,27,8,2),int)
for j,p in enumerate(P):
 skin,y,d=world(512)
 k=code(d,np.tile(p,(S,1)))
 guess=g.integers(2,size=y.shape);reward=guess==y
 np.add.at(hist[:,j],(idx[:,None],k,np.where(reward,guess,1-guess)),1)
actions=hist.argmax(3)
val=np.zeros((S,2,27))
for j,p in enumerate(P):
 skin,y,d=world(512);k=code(d,np.tile(p,(S,1)))
 ok=actions[idx[:,None],j,k]==y
 for b in range(2):val[:,b,j]=(ok*(skin==b)).sum(1)/(skin==b).sum(1)
# freeze, test matched worlds
skin,y,d=world(1024)
f=open('summary.csv','w',newline='');w=csv.writer(f)
w.writerow('cost accuracy paid correct_single extra skin_flip blackout first day10 day100 day1000 last100 final_paid_day'.split())
for c in [.02,.1,.3,.55]:
 Q=val-c*cost;pick=Q.argmax(2);j=pick[idx[:,None],skin]
 k=np.zeros_like(y)
 for u in range(3):k+=2**u*d[idx[:,None],np.arange(1024),u,P[j,u]]
 acc=(actions[idx[:,None],j,k]==y).mean()
 blackout=(actions[idx[:,None],j,0]==y).mean()
 single=(P[pick][idx[:,None],np.arange(2),t[:,None]]==channel[:,None])&(cost[pick]==1)
 # covert removal, only observation costs remain. No answers or outcome feedback.
 rates=[];last=np.zeros(S,int);r=np.random.default_rng(2442402)
 for day in range(1,4097):
  b=r.integers(2,size=S);j=Q[idx,b].argmax(1)
  rates.append((j!=0).mean());last[j!=0]=day
  Q[idx,b,j]+=.1*(-c*cost[j]-Q[idx,b,j])
  if day==1:assert np.array_equal(j,pick[idx,b])
  if day==100 and c==.1:np.save('snapshot.npy',Q)
 row=[c,acc,(pick!=0).mean(),single.mean(),(cost[pick]>1).mean(),(pick[:,0]!=pick[:,1]).mean(),blackout,rates[0],rates[9],rates[99],rates[999],np.mean(rates[-100:]),last.max()]
 print(row);w.writerow(row)
 np.savetxt('withdraw'+str(c)+'.csv',rates,fmt='%.8f')
 if c==.1:
  assert np.all(single)
  np.savez_compressed('policy.npz',val=val,actions=actions,t=t,channel=channel,P=P)
f.close()
