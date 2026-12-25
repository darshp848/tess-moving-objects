import json,numpy as np,core,sys
D=core.DL; o=json.load(open(D/'o.json'))['A35']; X=np.array(o['state']); R=[]
tab=None
for l in open(D/'web/kids.txt'):
    if l.startswith('#Table'): tab=l.strip(); 
    q=l.rstrip('\n').split('\t')
    if len(q)==16 and q[0].strip().isdigit(): R.append((int(q[2]),float(q[3]),float(q[5]),float(q[7]),q[8],float(q[9] or 'nan'),float(q[11]),float(q[12]),q[14].strip(),'L' if 'large' in tab else 'S'))
ep=np.array([r[3] for r in R]); print(len(R),'epochs',ep.min(),ep.max(), 'candidates',len({(r[9],r[0]) for r in R}))
jd=2451545+(ep-2000)*365.25; d=core.look(X,o['epoch'],core.utc2tdb(jd),core.ground(jd,'X11'),core.P,core.MASS); d/=np.linalg.norm(d,axis=1)[:,None]; u=core.unit(np.array([r[1] for r in R]),np.array([r[2] for r in R])); s=np.degrees(np.linalg.norm(d-u,axis=1)); k=np.argsort(s)[:3]
for z in k: print(R[z],round(s[z],3))
v=np.array([np.hypot(r[6],r[7]) for r in R]); sl=[r for r,x in zip(R,v) if x<6]; print('rows slower than 6"/h',len(sl),'names',{r[8] for r in sl if r[8]}); 
kn=[r for r in R if r[8] and r[8]!='']; print('matched to SkyBoT',len({(r[9],r[0]) for r in kn}),'example',kn[0])
json.dump(dict(rows=len(R),first=float(ep.min()),last=float(ep.max()),nearest_deg=float(s.min()),nearest=R[k[0]]),open(D/'kids.json','w'))
