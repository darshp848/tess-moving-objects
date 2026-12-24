import json,csv,glob,re,numpy as np
from pathlib import Path
R=Path('/home/user/tess-moving-objects');P=R/'results/part-c';notes=json.load(open(P/'notes.json'))
cl=[(int(r['sector']),int(r['cam']),int(r['ccd'])) for r in csv.DictReader(open(R/'CLAIMS-C.csv'))]
A={k:json.load(open(f'/home/user/work/all/s0022_1_4{x}.json'))['depth']['sn'][2] for k,x in(('fast',''),('slow','_slow'))};V50=dict(fast=22.03,slow=21.59)
rows=[];S={};kn={'fast':[0,0],'slow':[0,0]};done=[]
def nk(h): return not h.get('known')
for s,c,d in cl:
    n=f's{s:04}_{c}_{d}'
    for m,x in(('fast',''),('slow','_slow')):
        p=P/f'{n}{x}.json'
        if not p.exists(): continue
        r=json.load(open(p));sn=r['depth']['sn'][2];v=V50[m]+2.5*np.log10(sn/A[m]);done+=[(s,c,d)] if m=='fast' else []
        q=S.setdefault(m,dict(n=0,fwd={},rev={},un={},v=[]));q['n']+=1;q['v'].append(v)
        for t in('6.5','7','7.5','8','9'):
            for z in('fwd','rev'): q[z][t]=q[z].get(t,0)+r['count'][z][t]
            q['un'][t]=q['un'].get(t,0)+sum(bool(h['good']) and h['z']>=float(t) and nk(h) for h in r['peaks']['fwd'])
        for o in r['known_in_range']:
            if o['V']<21.5 and o['on_chip'][1]-o['on_chip'][0]>=17: kn[m][0]+=1;kn[m][1]+=bool(o['z'])
        rows.append(f"| S{s} {c}-{d} | {m} | {r['count']['fwd']['6.5']} / {r['count']['fwd']['7']} / {r['count']['fwd']['7.5']} | {r['count']['rev']['6.5']} / {r['count']['rev']['7']} / {r['count']['rev']['7.5']} | {sn:.1f} | {v:.1f} | {sum(r['seconds'].values())/60:.0f} |")
json.dump(dict(done=done,S=S,kn=kn),open('/home/user/work/sum.json','w'),default=float)
print(len(done),'fields',len(set(done)),'area',round(len(done)*2048**2*(21/3600)**2));print('\n'.join(rows))
for m in S: print(m,{k:(S[m][k] if k!='v' else (round(min(S[m]['v']),2),round(float(np.median(S[m]['v'])),2),round(max(S[m]['v']),2))) for k in S[m]},'known V<21.5 on chip>=17 d: total, found',kn[m])
