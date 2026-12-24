"""Brightness of the S17 object from single nights, brought to 23.5 au from the Sun and 22.55 au from the Earth, phase 0.1 mag/deg."""
import json, numpy as np, eph
R='../../results/archive/'; P=json.load(open(R+'s17_positions.json')); o=json.load(open(R+'s17_orbit8.json')); out=[]
F=eph.integrate(np.array(o['state']),o['epoch'],2454900,2461400)
for p in P:
    if p['image'].startswith('ztf'): continue
    a,d,D,r=eph.sky(F,[p['jd_mid']],p['site'],True); D,r=float(np.ravel(D)[0]),float(np.ravel(r)[0]); ob=eph.observer(np.array([p['jd_mid']]),p['site']); R_=np.linalg.norm(ob[0]); ph=np.degrees(np.arccos(np.clip((r*r+D*D-R_*R_)/(2*r*D),-1,1))); L=p.get('mags') or {p['filt']:[p['mag'],p['mag_err']]}
    if p['image'].endswith('-gr'): continue            # two filters mixed
    for f,(m,e) in L.items(): out.append((p['image'],f,p['utc'][:10] if 'utc' in p else '',round(r,2),round(D,2),round(ph,2),round(m,2),round(e,2),m-5*np.log10(D*r/(23.5*22.55))-.1*(ph-1.2)))
for f in 'griz':
    v=[x for x in out if x[1]==f]; 
    if len(v)<2: continue
    m=np.array([x[8] for x in v]); e=np.array([x[7] for x in v]); w=1/e**2; mu=(m*w).sum()/w.sum(); e2=np.hypot(e,.05); print(f,'mean %.2f'%mu,'scatter %.2f'%m.std(ddof=1),'chi2 %.1f for %d'%((((m-mu)/e)**2).sum(),len(v)-1),'with 0.05 added %.1f'%((((m-mu)/e2)**2).sum()))
    for x in v: print('   ',x[0],x[3],x[4],x[5],x[6],'+-',x[7],'reduced %.2f'%x[8])
