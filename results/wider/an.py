import pickle, sys, numpy as np, collections
sys.path.insert(0,'/home/user/tess-moving-objects')
from search import cuts
recs=pickle.load(open(sys.argv[1],'rb'))
rows=[]
for k,(g,b,f,r) in recs.items():
    if g!='survey': continue
    for o in r['known_in_range']:
        if o['on_chip'][1]-o['on_chip'][0]<20 or o['r']<4.5 or not o['V']<22.5: continue
        hs=[h for h in r['peaks']['fwd'] if o['name'] in [q['name'] for q in h.get('known',[])]]
        rows.append(dict(k=k,o=o,hs=hs,r=r))
def cat(x):
    hs=x['hs']
    if any(h['good'] and h['z']>=7.5 for h in hs): return 'listed'
    if any(h['z']>=7.5 for h in hs): return 'z>=7.5 but cut'
    if any(h['good'] for h in hs): return 'good peak 6.5-7.5'
    if hs: return 'cut, z 6.5-7.5'
    return 'no peak over 6.5'
for mode in ('fast','slow'):
    print(mode)
    for lo,hi in ((0,20),(20,21),(21,21.5),(21.5,22),(22,22.5)):
        c=collections.Counter(cat(x) for x in rows if x['k'][3]==mode and lo<=x['o']['V']<hi)
        print(f'  V {lo}-{hi}', sum(c.values()), dict(c))

print('--- misses V<22')
def sn_at(x):
    D=x['r']['depth']; br=D.get('by_rate') or []; o=x['o']
    if not br: return None
    s=min(br,key=lambda b:abs((b[0]+b[1])/2-o['rate']))[2]
    return s*10**(-0.4*(o['V']-20.5))
allby=collections.defaultdict(list)
for x in rows: allby[x['o']['name']].append(x)
for x in sorted(rows,key=lambda x:x['o']['V']):
    o=x['o']
    if o['V']>=22 or cat(x)=='listed': continue
    oth=[(y['k'][0],y['k'][3][0],cat(y)) for y in allby[o['name']] if y is not x]
    edge=min(o['x'],2047-o['x'],o['y'],2047-o['y'])
    s=sn_at(x)
    print(f"S{x['k'][0]} {x['k'][1]}-{x['k'][2]} {x['k'][3]} {o['name'][:24]:24} V{o['V']:.2f} v{o['rate']:.1f} r{o['r']:.1f} x{o['x']:.0f} y{o['y']:.0f} edge{edge:.0f} days{o['on_chip'][1]-o['on_chip'][0]:.0f} expS/N {s and round(s,1)} {cat(x)} | others {oth}")
