"""Known objects against the final orbit: elements, places on several dates (two-body), isolated tracklets."""
from fit import *
import gzip,os
J=json.load(open('/home/user/tess-moving-objects/results/followup/s7_1_3_1666_1977_orbit.json')); el=J['elements']; rows=[]
fn=known.cached('MPCORB.DAT.gz','https://www.minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz'); print(fn,Time(os.path.getmtime(fn),format='unix').iso)
Dg='0123456789ABCDEFGHIJKLMNOPQRSTUV'
with gzip.open(fn,'rt',encoding='latin1') as g:
    for l in g:
        if l.startswith('-----'): break
    for l in g:
        try: M_,w,Om,i,e,a=[float(l[p:q]) for p,q in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]
        except ValueError: continue
        if a*(1+e)<15: continue
        y={'I':18,'J':19,'K':20}[l[20]]; jd=(np.datetime64(f'{y}{l[21:23]}-{Dg.index(l[23]):02}-{Dg.index(l[24]):02}')-np.datetime64('2000-01-01')).astype(int)+2451544.5; rows.append((l[166:194].strip() or l[:7],l[105],a,e,i,Om,w,M_,jd,l[8:13].strip(),l[127:136],l[194:202]))
nm=len(rows)
for r in json.load(open('/home/user/data/supp.json')):
    if None not in (r['a'],r['e'],r['i'],r['node'],r['peri']): rows.append((r['name']+' (reported)','?',r['a'],r['e'],r['i'],r['node'],r['peri'],r['M'] if r['M'] is not None and r['epoch'] else np.nan,r['epoch'] or 0,r['H'],'',''))
print('orbits MPCORB beyond 15 au',nm,'supplement',len(rows)-nm); A=np.array([q[2:9] for q in rows],float); d=lambda x,y:(x-y+180)%360-180; g=(abs(A[:,0]-el['a'])<3)&(abs(A[:,2]-el['i'])<1.)&(abs(d(A[:,3],el['node']))<3); print('similar a, i, node:'); [print('  ',rows[k]) for k in np.where(g)[0]]; print('   ours a %.3f e %.4f i %.3f node %.3f peri %.2f M %.2f epoch %.1f'%(el['a'],el['e'],el['i'],el['node'],el['peri'],el['M'],J['epoch_jd_tdb']))
n1=lambda i,o: np.array([np.sin(np.radians(i))*np.sin(np.radians(o)),-np.sin(np.radians(i))*np.cos(np.radians(o)),np.cos(np.radians(i))]); pl=np.degrees(np.arccos(np.clip(n1(el['i'],el['node'])@n1(A[:,2],A[:,3]),-1,1))); k=np.argsort(pl)[:12]; print('nearest orbit planes:'); [print('   %.2f deg'%pl[q],rows[q][:9]) for q in k]
# places
o,s=pickle.load(open(D+'fit5.pkl','rb')); C=f.Cloud.__new__(f.Cloud); Q=orbit.pack(fr,s[:3],np.zeros(3)); C.O=orbit.Orbits(Q['bary'],Q['jd'],T7-5600,T7+2950,h=8.); C.T0=T7; R=np.radians
ok=np.isfinite(A[:,5]); B=A[ok]; nn=[rows[k] for k in np.where(ok)[0]]
for dt in ('2015-01-10','2019-01-20','2022-02-26','2025-12-15','2026-03-15'):
    t=Time(dt); T=t.tdb.jd; s_=known.sun_state(T)[0][0]; ob=(known.eph()[0,3].compute(T)+known.eph()[3,399].compute(T))/known.AU; p,v=known.kepler_state(B[:,0]*(1-B[:,1]),B[:,1],R(B[:,5])+np.sqrt(known.GMS/B[:,0]**3)*(T-B[:,6]),R(B[:,2]),R(B[:,3]),R(B[:,4])); X=p+s_[:,None]-ob[:,None]; dl=np.linalg.norm(X,axis=0); u0=C.at(t.mjd)[:,0]; sp=np.degrees(np.arccos(np.clip(u0@(X/dl),-1,1))); ra,de=known.unit2sky(u0); print(dt,'ours %.4f %.4f'%(ra,de),'; nearest:',[(nn[k][0],nn[k][1],round(float(sp[k]),2),'a %.1f i %.1f d %.1f'%(B[k,0],B[k,2],dl[k])) for k in np.argsort(sp)[:4]])
# isolated tracklets
mj={}; n=0; hit=[]
def rd(l): t=(np.datetime64(f'{l[15:19]}-{l[20:22]}-{l[23:25]}')-np.datetime64('1858-11-17')).astype(int)+float('0'+l[25:32].strip()); return t,15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600),(int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600)*(-1 if l[44]=='-' else 1)
g_=np.arange(T7-2400000.5-5500,T7-2400000.5+2900,5.); P=np.array([C.at(t)[:,0] for t in g_]); 
with gzip.open('/home/user/data/mpc/itf.txt.gz','rt',encoding='latin1') as fz:
    for l in fz:
        h_=l[32:34]
        if h_ not in ('06','07','08','09') or l[45:46] not in ('0','1'): continue
        try: t,ra,de=rd(l)
        except ValueError: continue
        if not g_[0]<t<g_[-1]: continue
        n+=1; k=int((t-g_[0])/5); w=(t-g_[k])/5; u=P[k]*(1-w)+P[min(k+1,len(P)-1)]*w; x=known.sky2unit(ra,de); q=np.degrees(np.linalg.norm(u/np.linalg.norm(u)-x))*3600
        if q<120: z=C.at(t)[:,0]; q=np.degrees(np.linalg.norm(z-x))*3600; hit.append((round(float(q),1),l[5:12],round(t,3),l[65:71],l[77:80]))
print('isolated tracklet observations checked',n,'within 120":',sorted(hit)[:15])
