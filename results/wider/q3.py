import sys
S=sys.argv[1]; src=open(S+'/q.py').read().split("rows2=[x")[0]; exec(src)
import collections, json
def opp(x):
    m=M.get(x['o']['name']); return 'comet' if not m else 'multi' if int(m[2] or 0)>=2 else 'one'
def why(x):
    o=x['o']; hs=x['hs']
    if opp(x)=='one': return '1 catalogue orbit from one season'
    if opp(x)=='comet': return '2 comet (total magnitude, coma)'
    if any(h['good'] and h['z']>=6.5 for h in hs): return '3 peak 6.5-7.5, under the list floor'
    if hs: return '4 peak cut by a filter'
    edge=min(o['x'],2047-o['x'],o['y'],2047-o['y'])
    if edge<50: return '5 within 50 px of chip edge'
    e=sn_at(x)
    if e is not None and e<9: return '6 expected S/N under 9 (field median)'
    return '7 expected S/N 9 or more, no peak'
exec("def sn_at"+open(S+'/an.py').read().split("def sn_at")[1].split("allby=")[0])
res={}
for mode in ('fast','slow'):
    q=[x for x in rows if x['k'][3]==mode and x['o']['V']<22]
    miss=[x for x in q if not any(h['good'] and h['z']>=7.5 for h in x['hs'])]
    c=collections.Counter(why(x) for x in miss)
    print(mode,len(q),'missed',len(miss)); [print('   ',k,v) for k,v in sorted(c.items())]
    res[mode]=dict(total=len(q),missed=len(miss),why=dict(sorted(c.items())))
    for x in miss:
        if why(x).startswith('7'): print('      ',x['k'][:3],x['o']['name'],x['o']['V'],round(sn_at(x),1),x['r']['depth']['sn'])
# false peaks per field at thresholds (survey fields)
for mode in ('fast','slow'):
    fs=[r for k,(g,b,f,r) in recs.items() if g=='survey' and k[3]==mode]
    print(mode,'fields',len(fs),{t:(sum(r['count']['fwd'][t] for r in fs),sum(r['count']['rev'][t] for r in fs)) for t in ('6.5','7','7.25','7.5')})
    res[mode]['fields']=len(fs); res[mode]['fwd_rev']={t:(sum(r['count']['fwd'][t] for r in fs),sum(r['count']['rev'][t] for r in fs)) for t in ('6.5','7','7.5')}
    # known objects V<22.5, sound orbits, listed at each threshold
    q=[x for x in rows if x['k'][3]==mode and opp(x)=='multi']
    res[mode]['known_multi_listed']={t:(sum(any(h['good'] and h['z']>=t for h in x['hs']) for x in q),len(q)) for t in (6.5,7.0,7.5)}; print(res[mode]['known_multi_listed'])
json.dump(res,open('/home/user/tess-moving-objects/results/wider/misses.json','w'),indent=1)
