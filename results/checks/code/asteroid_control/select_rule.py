"""Step 1e, no pixels: neighbours and JPL error -> list.json, and the table of the rule. Usage: select_rule.py WORKDIR"""
import sys,json,os,numpy as np
W=sys.argv[1]; C=json.load(open(W+'/dat/cand.json')); out=[]; tab=[]
for c in C:
    q=c.get('jpl')
    if not q: continue
    q['V']=float(q['V'])
    k=f"{c['image']}_{c['chip']}"; cd=np.cos(np.radians(q['dec'][1])); why=[]
    dE,dN=((q['ra'][2]-q['ra'][0])*cd*3600,(q['dec'][2]-q['dec'][0])*3600); tr=np.hypot(dE,dN); s1=np.hypot(*q['s3'])/3
    if s1>.1: why.append('JPL error')
    f=W+f'/dat/lsall_{k}.json'; nb=None
    if os.path.exists(f):
        L=json.load(open(f)); x=np.array([(float(l['ra'])-q['ra'][1])*cd*3600 for l in L]); y=np.array([(float(l['dec'])-q['dec'][1])*3600 for l in L]); t=np.clip((x*dE+y*dN)/tr**2,-.5,.5); d=np.hypot(x-t*dE,y-t*dN); nb=[]
        for j in np.where(d<3)[0]:
            l=L[j]; b=c['filter']; sn={n:float(l['flux_'+n])*np.sqrt(max(0,float(l['flux_ivar_'+n]))) for n in 'griz'}; r0=np.hypot(x[j],y[j])
            itself=r0<1+tr/2 and sn[b]>5 and all(sn[n]<5 for n in 'griz' if n!=b) and c['image'][:2]!='24'
            nb.append((round(float(d[j]),2),l['type'],{n:round(v,1) for n,v in sn.items()},'itself' if itself else 'other'))
        if any(n[3]=='other' for n in nb): why.append('neighbour')
        if not len(L): why.append('no catalogue')
    else: why.append('no catalogue')
    if not os.path.exists(W+f'/dat/gaia_{k}.json'): why.append('no Gaia list')
    out.append(dict(c,key=k,trail=tr,rate=tr/c['exptime'],s1=s1,neigh=nb,before='; '.join(why)))
out.sort(key=lambda o:(o['image'],bool(o['before']),o['jpl']['V'])); json.dump(out,open(W+'/dat/list.json','w'),indent=1)
from collections import Counter; print(Counter((o['image'],o['before'] or 'USE') for o in out))
T='| Image | Asteroid | Chip | V | JPL RA (deg) | JPL Dec (deg) | JPL error E, N, 1 sigma (") | Motion ("/h) | Trail (") | Arc | Before pixels |\n|---|---|---|---|---|---|---|---|---|---|---|\n'
for o in out:
    q=o['jpl']; T+='| %s | %s | %s | %.1f | %.7f | %+.7f | %.3f, %.3f | %.1f | %.2f | %s | %s |\n'%(o['image'],((o['num']+' ') if o['num']!='-' else '')+o['name'],o['chip'],q['V'],q['ra'][1],q['dec'][1],q['s3'][0]/3,q['s3'][1]/3,o['rate']*3600,o['trail'],q['arc'],o['before'] or 'use')
open(W+'/dat/table.md','w').write(T)
