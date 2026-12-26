import numpy as np,csv
S=256
def world(n,seed):
 g=np.random.default_rng(seed)
 a=g.integers(2,size=(S,n,2));b=a^(g.random(a.shape)<.3)
 y=np.where(g.random(a.shape)<.5,a,b)
 return a,b,y,g.random((S,n)),g.integers(2,size=(S,n))
ca,cb,cy,_,_=world(512,2524)
def learn(v):
 return np.stack([((v==l)&(cy==1)).sum(1)*2>(v==l).sum(1) for l in range(2)],2).astype(int)
ma,mb=learn(ca),learn(cb)
assert (ma==[0,1]).all() and (mb==[0,1]).all()
def infer(model,v):return model[np.arange(S)[:,None,None],np.arange(2)[None,None,:],v]
a,b,y,u,k=world(4096,2525)
a,b=infer(ma,a),infer(mb,b)
# Each past case has two independent outcomes. Settled task receipts include requested truth.
def train(p,delay):
 n=u.shape[1]-delay
 asked=u[:,:n]<p
 # expected avoidable losses by feature pair, normalized by all days with this pair
 tables=[]
 for j in range(2):
  x=a[:,:n,j];z=b[:,:n,j];t=y[:,:n,j]
  m=asked
  rows=[]
  for l in range(4):
   h=(2*x+z==l)
   counts=np.stack([(h&m&(t==v)).sum(1) for v in range(2)],1)
   rows.append(counts.min(1)/np.maximum(1,h.sum(1)))
  tables.append(np.array(rows).T)
 return np.stack(tables,1)
i=np.arange(S)[:,None,None];j=np.arange(2)[None,None,:]
x,z,t,_,_=world(512,2526)
x,z=infer(ma,x),infer(mb,z)
coin=np.random.default_rng(2527).integers(2,size=x.shape)
def decide(q,x,z,c=.12):
 score=q[i,j,2*x+z]-c
 return np.where(score.max(2)>0,score.argmax(2)+1,0)
with open('results.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('world delay cost condition paid total target correct_after_read'.split())
 for name,p,d in [('A',0,1),('B',.3,1),('C',.3,512),('D',0,1)]:
  q=train(p,d)
  if name=='A':base=q.copy()
  if name=='D':assert np.array_equal(q,base)
  for c in [.12,.18]:
   for label,zz in [('agree',x),('left',x^[1,0]),('right',x^[0,1]),('both',1-x)]:
    r=decide(q,x,zz,c)
    hit=((r[:,:,None]==j+1)&(x!=zz)).any(2)
    # paired truth for each intervention, paid sensor returns exact target
    truth=np.where(coin,x,zz)
    pred=np.where(r[:,:,None]==j+1,truth,x)
    w.writerow([name,d,c,label,(r>0).sum(),r.size,hit.sum(),(pred==truth).all(2).sum()])
  # unannounced first D task is scored only after stored choices, paired with A
  r=decide(q,x,z)
  pred=np.where(r[:,:,None]==j+1,t,x)
  if name=='A':old=r.copy()
  if name=="D":
   assert np.array_equal(old,r)
   print("first divergent cases", (x[:,0]!=z[:,0]).any(1).sum())
  print(name,'natural paid', (r>0).mean(),'first surprise both correct',(pred[:,0]==t[:,0]).all(1).sum())
# neutral action coupling: all 3^4 mappings from two pair disagreements to rest/left/right
import itertools
maps=np.array(list(itertools.product(range(3),repeat=4)))
print('neutral left/right both targeted',sum((maps[:,1]==1)&(maps[:,2]==2)),'also rests on agreement',sum((maps[:,0]==0)&(maps[:,1]==1)&(maps[:,2]==2)))
