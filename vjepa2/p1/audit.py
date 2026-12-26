import csv, collections
with open('pairs.csv',newline='') as f: rows=list(csv.DictReader(f))
g=collections.defaultdict(list)
for r in rows:g[r['condition']].append(r)
assert set(g)=={'none','occluded','world_fixed','background_locked'}
for k,rs in g.items():
    assert {int(r['seed']) for r in rs}==set(range(11000,11128)) and len(rs)==128
    for r in rs:
        same=r['camera_turn_clip_sha256']==r['background_turn_clip_sha256']
        assert same==(k!='world_fixed')==(int(r['same_frames'])==8)
    print(k,len(rs),sum(int(r['same_frames']) for r in rs),collections.Counter((r['anchor_camera_turn'],r['anchor_background_turn']) for r in rs))
