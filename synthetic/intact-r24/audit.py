import numpy as np
z=np.load('policy.npz');p=z['P'];cost=(p!=0).sum(1);i=np.arange(128)
q=z['val']-.1*cost
pick=q.argmax(2)
assert (pick[:,0]==pick[:,1]).all()
assert (p[pick[:,0]][i,z['t']]==z['channel']).all()
assert (cost[pick]==1).all()
for y in [0,1]:assert (z['actions'][i,pick[:,0],y*2**z['t']]==y).all()
def test(noise=False,reset=False):
 Q=q.copy() if not reset else np.zeros_like(q)
 r=np.random.default_rng(2442402);g=np.random.default_rng(100);out=[]
 for d in range(4096):
  b=r.integers(2,size=128);a=Q[i,b].argmax(1);out.append(a)
  raw=g.integers(2,size=(128,3,3))
  y=np.random.default_rng(d+8000).integers(2,size=128)
  if not noise:raw[i,z['t'],z['channel']]=y
  obs=raw[i[:,None],np.arange(3),p[a]]
  Q[i,b,a]+=.1*(-.1*cost[a]-Q[i,b,a])
 return np.array(out)
a=test();assert np.array_equal(a,test(True));assert not test(reset=True).any()
assert np.allclose((a!=0).mean(1),np.loadtxt('withdraw0.1.csv'))
print('day100',sum(a[99]!=0),sum(a[99]==pick[:,0]),'obs',cost[a].sum(),'original',sum((a==pick[:,0]).ravel()))
print('identical',a.size)
