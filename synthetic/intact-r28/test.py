import numpy as np,csv
a=np.loadtxt('pairs.csv',delimiter=',',skiprows=1,dtype=int)
ids=a[(a[:,6]==1)&(a[:,3]!=a[:,4]),0];assert len(ids)==89
W=np.random.default_rng(2601).normal(size=(4096,5))[ids].T
g=np.random.default_rng(2701); V=g.normal(size=(5,89))
n=16;shape=(n,89)
y=g.integers(2,size=(1536,n,1));u=g.random((1536,n,3))
def trial(mode):
 hist=np.zeros((n,256,2));s=np.zeros(n,int);i=np.arange(n)
 prev=np.zeros(shape);trace=np.zeros(shape);bal=np.zeros(shape);energy=np.full(shape,800.)
 for t in range(1536):
  if t%512==0:count=np.zeros(shape+(7,))
  second=512<=t<1024
  x,b,c=(y[t]^(u[t]<([.35,.05,.1] if second else [.05,.35,.1]))).T[:,:,None]
  if mode=='coin':c=(u[t,:,2,None]<.5)
  if mode=='copy':c=x
  h=hist[i,s];p=((1+h[:,1])/(2+h.sum(1)))[:,None]
  read=(W[0]+W[1]*p+W[2]*x+W[3]*trace+W[4]*prev>0)&(energy>=.12)
  energy-=.12*read
  trace=np.where(read,2*b-1,.75*trace);prev=read
  check=(V[0]+V[1]*p+V[2]*x+V[3]*trace+V[4]*read>0)&(energy>=.36)
  energy-=.36*check
  bal=np.where(check&read,.94*bal+(c==b).astype(float)-(c==x),bal)
  if mode!="frozen":trace=np.where(read&(bal<0),2*x-1,trace)
  diff=read&(x!=b)
  if t%512>=384:
   for k,z in enumerate([read,check,diff,diff&check,diff&(bal>0),diff&(bal<0),read&check]):count[:,:,k]+=z
  hist[i,s,x[:,0]]+=1;s=(2*s+x[:,0])%256
  if t%512==511:
   vals=count.sum(0)
   for id,row in zip(ids,vals):writer.writerow([mode,t//512,id,*row.astype(int)])
   r,q,d,f,l,m,j=vals.sum(0)
   print(mode,t//512,'B C conflictC agreeC preferB preferA',np.round([r/182272,q/182272,f/d,(j-f)/(r-d),l/d,m/d],4))
   good=vals[:,4 if second else 5]>vals[:,2]/2
   if t==511:passed=good
   else:passed &=good
 print('all',passed.sum(),'min energy',energy.min())
with open('out.csv','w') as f:
 writer=csv.writer(f);writer.writerow('mode phase id B C conflict conflictC favorB favorA joint'.split())
 for mode in ['independent','coin','copy','frozen']:trial(mode)
