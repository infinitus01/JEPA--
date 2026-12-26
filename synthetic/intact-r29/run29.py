import sys
sham="--sham" in sys.argv
file="sham.csv" if sham else "trials.csv"
import numpy as np,csv
a=np.loadtxt('pairs.csv',delimiter=',',skiprows=1,dtype=int)
ids=a[(a[:,6]==1)&(a[:,3]!=a[:,4]),0]
r=np.loadtxt('out.csv',delimiter=',',skiprows=1,usecols=(2,5,7,8),max_rows=267).reshape(3,89,4)
sel=np.all([2*r[k,:,2+(k!=1)]>r[k,:,1] for k in range(3)],0)
assert sel.sum()==48
W=np.random.default_rng(2601).normal(size=(4096,5))[ids[sel]].T
V=np.random.default_rng(2701).normal(size=(5,89))[:,sel]
g=np.random.default_rng(2801);i=np.arange(48);lone=g.integers(10,size=48)
def perceive(X):
 global prev,trace,s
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
 return winner,p
with open(file,'w') as f:
 w=csv.writer(f);w.writerow('mirror phase id conflicts conflict_move agree_move useful correct_before correct_after energy_left'.split())
 for mirror in range(2):
  g=np.random.default_rng(2901)
  h=np.zeros((48,256,2));s=np.zeros(48,int);bal=np.zeros((48,10,10));prev=trace=0
  mem=np.zeros((48,2));energy=np.full(48,180.)
  start=g.integers(2,size=48)^mirror
  for t in range(768):
   phase=t//256;key=start^(phase%2)
   if t%256==0:cnt=np.zeros((48,6),int)
   y=g.integers(2,size=48);fake=g.integers(2,size=48);single=g.integers(2,size=48).astype(bool)
   live=(np.arange(10)==lone[:,None])==single[:,None]
   X=np.where(live,y[:,None],fake[:,None])
   win,p=perceive(X)
   scores=np.stack([M[0]+M[1]*p+M[2]*X[i,win]+M[3]*trace+M[4]*mem[:,j] for j,M in enumerate([W,V])],1)
   act=scores.argmax(1);move=(scores.max(1)>0)&(energy>=.12)
   energy-=.12*move
   hit=move&(act==key)
   post=X if sham else X^(hit[:,None]&live)
   mem[i,act]=np.where(move,.9*mem[i,act]+.1*(X!=post).mean(1),mem[i,act])
   perceive(post)
   final,_=perceive(X)
   d=y!=fake
   if t%256>=128:cnt+=np.stack([d,d&move,~d&move,d&hit,d&(X[i,win]==y),d&(X[i,final]==y)],1)
  # end
   if t%256==255:
    print(mirror,phase,cnt.sum(0))
    for id,row,e in zip(ids[sel],cnt,energy):w.writerow([mirror,phase,id,*row,round(e,2)])
z=np.loadtxt(file,delimiter=',',skiprows=1).reshape(2,3,48,-1)
print('both mirrors all phases >50%',np.all(2*z[:,:,:,6]>z[:,:,:,4],axis=(0,1)).sum())
print(z[:,:,:,3:9].sum((0,1,2)))
