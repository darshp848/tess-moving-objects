"""s21_place.py BEST : final orbit against catalogue PLACES (MPCORB objects and dated entries of supp.json, two-body, February 2020 and at each object's own epoch) and geocentric places."""
import s21_orb as orb,gzip,json,sys,numpy as np; from archives import helio,ephem
p=np.load(orb.W+sys.argv[1]); m0=orb.T0-2400000.5; out=[]
def rows():
    D='0123456789ABCDEFGHIJKLMNOPQRSTUV'
    for l in gzip.open('/home/user/work/kd/mpc/MPCORB.DAT.gz','rt',encoding='latin1'):
        try: M,w,O,i,e,a=[float(l[x:y]) for x,y in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]
        except ValueError: continue
        if a*(1+e)<24: continue
        jd=(np.datetime64(f"{ {'I':18,'J':19,'K':20}[l[20]] }{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}")-np.datetime64('2000-01-01')).astype(int)+2451544.5; yield l[166:194].strip()+' U'+l[105],dict(epoch=jd-2400000.5,a=a,e=e,i=i,node=O,peri=w,M=M),l[8:13]
    for r in json.load(open('/home/user/work/kd/supp.json')):
        if None not in (r['a'],r['e'],r['i'],r['node'],r['peri'],r['M'],r['epoch']) and r['e']<1: yield r['name']+' '+r['src'][:20],dict(epoch=r['epoch']-2400000.5,a=r['a'],e=r['e'],i=r['i'],node=r['node'],peri=r['peri'],M=r['M']),r['H']
t=orb.sky(p[None],[orb.obs(m0,'geo')])[0][:,0]; n=0
for nm,el,H in rows():
    try: r,d,D=ephem(el,[m0])
    except Exception: continue
    n+=1; s=np.degrees(np.arccos(np.clip(orb.link.unit(r[0],d[0])@orb.link.unit(*t),-1,1))); out.append((s,D[0],nm,round(el['a'],2),round(el['e'],3),round(el['i'],2),round(el['node'],2),round(el['peri'],1),H))
out.sort(); print(n,'objects; nearest to the place on MJD %.1f'%m0,t.round(4)); [print('%.2f deg, %.1f au'%x[:2],*x[2:]) for x in out[:6]]
z=np.load('/home/user/work/kd/itf.npz'); print('tracklet file',z.files)
T=np.arange(53000,61400,2.); P=orb.sky(p[None],[orb.obs(x,'geo') for x in T])[:,:,0]; U=orb.link.unit(P[:,0],P[:,1]); k={q.lower():z[q] for q in z.files}; mj=k['t']-2400000.5
g=np.where((mj>53001)&(mj<61390))[0]; hit=[]
for c in range(0,len(g),500000):
    j=g[c:c+500000]; u=orb.link.unit(k['ra'][j].astype(float),k['dec'][j].astype(float)); x=(mj[j]-T[0])/2; a=x.astype(int); f=(x-a)[:,None]; v=U[a]*(1-f)+U[a+1]*f; s=np.linalg.norm(u-v,axis=1)*206265; hit+=[(s[q],j[q]) for q in np.where(s<600)[0]]
print('MPC isolated tracklet observations checked',len(g),'dates',mj.min(),mj.max(),'within 600 arcsec of the path:',[(round(float(a)),float(mj[b])) for a,b in sorted(hit)[:20]])
for d_ in ('2020-02-05','2022-02-14','2026-12-25'): q=orb.sky(np.load(orb.W+'ch5.npy')[::40],[orb.obs(orb.Time(d_).mjd,'geo')])[0]; print(d_,'%.5f %.5f'%tuple(np.median(q,1)),'sd %.2f %.2f'%tuple(q.std(1)*3600))
