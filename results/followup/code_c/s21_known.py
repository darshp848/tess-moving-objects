"""s21_known.py : every catalogue orbit (MPCORB, JPL comets, supp.json = SkyDex, GCT, Giorgi) with a FREE place along its orbit against the TESS track:
closest approach to the track at mid-time and the motion there. Also the distance of the catalogued place."""
import s21_orb as orb,gzip,json,sys,numpy as np; link=orb.link; GM=link.GM
L=orb.trk['line']; T0=(L['start']+L['stop'])/2; eps=np.radians(23.4392911); ob=orb.ephem.tess([T0-1,T0,T0+1]); k=int(round(T0-orb.TG[0])); sun=orb.PG[k,0]; vs=(orb.PG[k+1,0]-orb.PG[k-1,0])/2; o=ob[1]-sun; vo=(ob[2]-ob[0])/2-vs; F=link.frame_at(L['ra'],L['dec']); rate=np.array([L['rate_ra'],L['rate_dec']])
MJD=lambda jd:jd
def rows():
    D='0123456789ABCDEFGHIJKLMNOPQRSTUV'; g=gzip.open('/home/user/work/kd/mpc/MPCORB.DAT.gz','rt',encoding='latin1')
    for l in g:
        try: M,w,O,i,e,a=[float(l[p:q]) for p,q in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]; H=l[8:13].strip()
        except ValueError: continue
        if a*(1+e)<24 or a*(1-e)>46: continue
        jd=(np.datetime64(f"{ {'I':18,'J':19,'K':20}[l[20]] }{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}")-np.datetime64('2000-01-01')).astype(int)+2451544.5; yield 'MPCORB',l[166:194].strip()+' U'+l[105],a*(1-e),e,i,O,w,M,jd,H
    c=json.load(open('/home/user/work/kd/jpl/comets.json')); f=c.get('fields') if isinstance(c,dict) else None; cc=c['data'] if f else c; print('comet file',type(c).__name__,f,str(cc[0])[:200])
    for r in cc:
        r=dict(zip(f,r)) if f else r
        try: q,e,i,O,w=[float(r[x]) for x in ('q','e','i','om' if 'om' in r else 'node','w' if 'w' in r else 'peri')]
        except (KeyError,TypeError,ValueError): continue
        if q<46: yield 'comet',str(r.get('full_name') or r.get('name') or r.get('pdes')),q,e,i,O,w,np.nan,0,r.get('H')
    for r in json.load(open('/home/user/work/kd/supp.json')):
        if None in (r['a'],r['e'],r['i'],r['node'],r['peri']): print('no full orbit:',r['name'],r['a'],r['e'],r['i'],r['src'][:60]) if (r['a'] is None or r['a']*(1-(r['e'] or 0))<18) else None; continue
        if r['a']*(1-r["e"])<46 and r['a']*(1+r['e'])>24: yield 'supp',r['name']+' '+r['src'][:25],r['a']*(1-r['e']),r['e'],r['i'],r['node'],r['peri'],r['M'] if r['M'] is not None and r['epoch'] else np.nan,r['epoch'] or 0,r['H']
R=list(rows()); print(len(R),'orbits',{s:sum(r[0]==s for r in R) for s in ('MPCORB','comet','supp')}); f0=np.linspace(-np.pi,np.pi,2401); out=[]
def motion(q,e,i,O,w,f):
    p=q*(1+e); r=p/(1+e*np.cos(f)); X=np.stack([r*np.cos(f),r*np.sin(f),0*f]); V=np.sqrt(GM/p)*np.stack([-np.sin(f),e+np.cos(f),0*f]); w,O,i=np.radians([w,O,i]); Rz=lambda t:np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]]); Rx=lambda t:np.array([[1,0,0],[0,np.cos(t),-np.sin(t)],[0,np.sin(t),np.cos(t)]]); A=Rx(eps)@Rz(O)@Rx(i)@Rz(w); d=(A@X).T-o; v=(A@V).T-vo; n=np.linalg.norm(d,axis=1); u=d/n[:,None]; m=(v-(v*u).sum(1)[:,None]*u)/n[:,None]; return u,m@F[:2].T*link.AS,n,r
for s,nm,q,e,i,O,w,M,ep,H in R:
    f=f0 if e<1 else f0*np.arccos(-1/e)/np.pi*.98; r=q*(1+e)/(1+e*np.cos(f)); f=f[(r>15)&(r<70)]
    if len(f)<5: continue
    u,m,n,r=motion(q,e,i,O,w,f); sp=np.degrees(np.arccos(np.clip(u@F[2],-1,1))); j=sp.argmin()
    g=np.linspace(f[max(j-1,0)],f[min(j+1,len(f)-1)],41); u,m,n,r=motion(q,e,i,O,w,g); sp=np.degrees(np.arccos(np.clip(u@F[2],-1,1))); j=sp.argmin(); pl=np.nan
    if np.isfinite(M) and e<1:
        a=q/(1-e); Q=np.radians(M)+np.sqrt(GM/a**3)*(T0-n[j]/link.C-ep); E=Q
        for _ in range(60): E=E-(E-e*np.sin(E)-Q)/(1-e*np.cos(E))
        ff=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)); pl=np.degrees(np.arccos(np.clip(motion(q,e,i,O,w,np.array([ff]))[0][0]@F[2],-1,1)))
    out.append((sp[j],float(np.hypot(*(m[j]-rate))),n[j],r[j],pl,s,nm,round(q/(1-e),2) if e!=1 else 0,round(e,3),round(i,2),H))
print('pass within 1.5 deg of the track with motion within 9 arcsec/day (97 measured). Columns: miss deg, motion difference, au from TESS, au from Sun, distance of the catalogued place deg')
for x in sorted([x for x in out if x[0]<1.5 and x[1]<9],key=lambda x:np.hypot(x[0]/.3,x[1]/3))[:30]: print('%.2f %.1f %.1f %.1f place %.1f'%x[:5],*x[5:])
print('catalogued place within 3 deg:'); [print('%.2f %.1f %.1f %.1f place %.2f'%x[:5],*x[5:]) for x in sorted(out,key=lambda x:x[4]) if x[4]<3]
