import csv, hashlib, json, random
from pathlib import Path
W,H,T,N=192,48,8,128
M=250
digest=lambda b: hashlib.sha256(b).hexdigest()
def classify_anchor(frames):
    xs=[]
    for f in frames:
        seen=[i%W for i,b in enumerate(f) if b==M]
        if len(seen)!=1:return 'UNKNOWN'
        xs.append(seen[0])
    return 'TURN' if xs[0]!=xs[-1] else 'STILL'
def render(tex, noise, cam, bg, marker, g):
    f=bytearray(H*W)
    for y in range(H):
        for x in range(W):
            i=y*W+x
            f[i]=max(1,min(199,tex[y*W+(x+cam-bg)%W]+g+noise[i]))
    if marker is not None:f[(H//2)*W+(marker-cam)%W]=M
    return bytes(f)
rows=[]
for seed in range(11000,11000+N):
    r=random.Random(seed)
    v=r.choice((-1,1))*r.randint(1,5)
    tex=[r.randrange(30,171) for _ in range(H*W)]
    ns=[[r.randrange(-2,3) for _ in tex] for _ in range(T)]
    gs=[r.randint(-16,16) for _ in range(T)]
    p=r.randrange(W)
    for c in ('none','world_fixed','background_locked','occluded'):
        z=[]
        for actual in (True,False):
            frames=[]
            for t in range(T):
                cmd=v*t
                cam=cmd if actual else 0
                bg=0 if actual else -cmd
                marker={'none':None,'world_fixed':p,'background_locked':p+bg,'occluded':None}[c]
                frames.append(render(tex,ns[t],cam,bg,marker,gs[t]))
            z.append((frames,classify_anchor(frames)))
        a,b=z
        shared=sum(x==y for x,y in zip(a[0],b[0]))
        assert shared == (1 if c=='world_fixed' else T)
        correct=int(a[1]=='TURN')+int(b[1]=='STILL')
        unknown=int(a[1]=='UNKNOWN')+int(b[1]=='UNKNOWN')
        assert (correct,unknown)=={'none':(0,2),'world_fixed':(2,0),'background_locked':(1,0),'occluded':(0,2)}[c]
        # HOLD denotes verification not possible; known invalidity is an external premise.
        rows.append(dict(seed=seed,condition=c,amplitude_px=v*(T-1),same_frames=shared,total_frames=T,
            camera_turn_clip_sha256=digest(b''.join(a[0])),background_turn_clip_sha256=digest(b''.join(b[0])),
            anchor_camera_turn=a[1],anchor_background_turn=b[1],anchor_correct=correct,anchor_unknown=unknown))
with open('pairs.csv','w',newline='') as f:
    w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
summary={}
for c in ('none','world_fixed','background_locked','occluded'):
    q=[r for r in rows if r['condition']==c]
    summary[c]=dict(pairs=len(q),same_clips=sum(r['same_frames']==T for r in q),same_frames=sum(r['same_frames'] for r in q),frames=len(q)*T,
                     anchor_correct=sum(r['anchor_correct'] for r in q),anchor_unknown=sum(r['anchor_unknown'] for r in q),clips=len(q)*2)
summary['angle_simulated']={'independent_valid':{'correct':2*N,'unknown':0},
 'known_missing':{'correct':0,'unknown':2*N},
 'unrecognized_command_echo':{'correct':N,'false_turn':N}}
Path('summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
