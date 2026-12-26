import numpy as np,csv
a=np.loadtxt('pairs.csv',delimiter=',',skiprows=1,dtype=int)
ids=a[(a[:,6]==1)&(a[:,3]!=a[:,4]),0]
r=np.loadtxt('out.csv',delimiter=',',skiprows=1,usecols=(2,5,7,8),max_rows=267).reshape(3,89,4)
sel=np.all([2*r[k,:,2+(k!=1)]>r[k,:,1] for k in range(3)],0)
assert sel.sum()==48
W=np.random.default_rng(2601).normal(size=(4096,5))[ids[sel]].T
V=np.random.default_rng(2701).normal(size=(5,89))[:,sel]
g=np.random.default_rng(2801);i=np.arange(48);lone=g.integers(10,size=48)
with open('detail.csv','w') as f:
 w=csv.writer(f);w.writerow('world phase id lone conflicts minority_correct old_pick tie collapse stable_pick'.split())
 for mode in ['iid','slow']:
  h=np.zeros((48,256,2));s=np.zeros(48,int);bal=np.zeros((48,10,10));prev=trace=0
  y=g.integers(2,size=48);change=np.zeros((48,10));last=None;match=np.ones_like(bal,bool)
  for t in range(1536):
   phase=t//512
   if t%512==0:cnt=np.zeros((48,6),int)
   y=y^(g.random(48)<(.5 if mode=='iid' else .05))
   major=y^(g.random(48)<(.5 if phase==1 else .05));minor=y^(g.random(48)<.2)
   X=np.repeat(major[:,None],10,axis=1);X[i,lone]=minor
   match &= X[:,:,None]==X[:,None,:]
   if last is not None:change=.97*change+(X!=last)
   last=X
   order=g.random((48,10)).argsort(1);winner=order[:,0]
   for k in range(1,10):
    A=winner;B=order[:,k];C=order[:,(k+1)%10] if k<9 else np.where(order[:,0]==A,order[:,1],order[:,0])
    x=X[i,A];b=X[i,B];c=X[i,C]
    z=h[i,s];p=(z[:,1]+1)/(z.sum(1)+2)
    read=W[0]+W[1]*p+W[2]*x+W[3]*trace+W[4]*prev>0
    trace=np.where(read,2*b-1,.75*trace);prev=read
    check=V[0]+V[1]*p+V[2]*x+V[3]*trace+V[4]*read>0
    v=bal[i,A,B];v=np.where(read&check,.94*v+(b==c).astype(float)-(x==c),v)
    bal[i,A,B]=v;bal[i,B,A]=-v
    trace=np.where(read&(v<0),2*x-1,trace)
    winner=np.where(read&(v>0),B,A)
    h[i,s,x]+=1;s=(2*s+x)%256
   if t%512>=256:
    d=major!=minor
    if mode=="iid" and phase==1:
     twin=y^major^minor
     assert np.array_equal(d&(minor==twin),d&(major==y))
    weights=1/match.sum(2);tie=np.isclose((weights*(2*X-1)).sum(1),0)
    cnt+=np.stack([d,d&(minor==y),d&(winner==lone),d&tie,np.isclose(weights.sum(1),2),d&(change[i,lone]<change[i,(lone+1)%10])],1)
   if t%512==511:
    for id,j,row in zip(ids[sel],lone,cnt):w.writerow([mode,phase,id,j,*row])
    print(mode,phase,cnt.sum(0), (2*cnt[:,2]>cnt[:,0]).sum(),(2*cnt[:,5]>cnt[:,0]).sum())
