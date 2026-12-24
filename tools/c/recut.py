# new slow-range segment test (0af6b87) on slow results made with 35ee0c5
import sys,json;sys.path.insert(0,'/home/user/work/lead')
from search import cuts
out={}
for n in('s0022_1_3','s0003_1_3','s0009_1_4','s0004_1_4'):
    p=f'/home/user/tess-moving-objects/results/part-c/{n}_slow.json';r=json.load(open(p));o={}
    for d in('fwd','rev'):
        P=r['peaks'][d];g=[cuts.good(h,mode='slow') for h in P]
        o[d]={'old':[sum(bool(h['good']) and h['z']>=t for h in P) for t in(6.5,7,7.5)],'new':[sum(bool(k) and h['z']>=t for h,k in zip(P,g)) for t in(6.5,7,7.5)],
              'pass_only_now_7.5':[(round(h['x'],1),round(h['y'],1),round(h['vx'],2),round(h['vy'],2),round(h['z'],1),[q['name'] for q in h.get('known',[])]) for h,k in zip(P,g) if k and not h['good'] and h['z']>=7.5]}
    out[n]=o;print(n,o)
json.dump(out,open('/home/user/tess-moving-objects/results/part-c/slow_recut_0af6b87.json','w'),indent=1)
