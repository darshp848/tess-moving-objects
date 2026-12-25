import json,csv,gzip,numpy as np,core,ours,re,os
D=core.DL; o=json.load(open(D/'o.json'))['A35']; X=np.array(o['state'])
def pl(jd):
    jd=np.atleast_1d(jd); d=core.look(X,o['epoch'],core.utc2tdb(jd),core.ground(jd,'W84'),core.P,core.MASS); return d/np.linalg.norm(d,axis=1)[:,None]
print('--- exposures'); L=[]
rows=[r for r in csv.DictReader(open(D/'web/cadcall.csv')) if r['proposal_id']=='2016B-0288']; allp=set()
for r in rows:
    q=[float(x) for x in r['position_bounds_samples'].split()[1:]] if r['position_bounds_samples'] else None
    if not q: continue
    ra,de=(q[0]+q[2])/2,(q[1]+q[5])/2; t=float(r['time_bounds_lower'])+2400000.5; d=pl(t+.0023)[0]; dra,dde=np.degrees(np.arctan2(d[1],d[0]))%360,np.degrees(np.arcsin(d[2])); s=np.linalg.norm(core.unit(ra,de)-d)*180/np.pi
    allp.add((r['observationID'][4:10],round(ra,1),round(de,1)))
    if s<1.6: L.append(dict(exp=r['observationID'],start_mjd=round(t-2400000.5,5),center_ra=round(ra,3),center_dec=round(de,3),a35_ra=round(dra,4),a35_dec=round(dde,4),dist_deg=round(float(s),3))); print(L[-1])
print('exposures total',len(rows),'nights',sorted({r['observationID'][4:10] for r in rows}),'distinct pointings',len(allp))
# table 1 of Sheppard et al 2019
T=[l.rstrip('\n').split('\t') for l in open(D/'web/t1_31484.txt') if l[0]=='2']; s6=lambda s,f:f*(-1 if s.strip()[0]=='-' else 1)*sum(abs(float(x))/60**i for i,x in enumerate(s.split()))
near=[]
for r in T:
    if 'CTIO' not in r[2]: continue
    ra,de=s6(r[10],15),s6(r[11],1); jd=ours.iso(r[0]+'T04:00:00Z'); d=pl(jd)[0]; s=np.linalg.norm(core.unit(ra,de)-d)*180/np.pi
    if s<1.4: near.append(dict(date=r[0],date2=r[1].strip(),field=r[9].strip(),ra=ra,dec=de,dist_deg=round(float(s),3),rlim=float(r[7]),timebase=[r[3],r[4]])); print('TABLE1',near[-1])
# all pointings of table at Subaru etc
for r in T:
    if 'CTIO' in r[2]: continue
    ra,de=s6(r[10],15),s6(r[11],1); s=np.linalg.norm(core.unit(ra,de)-pl(ours.iso(r[0]+'T04:00:00Z'))[0])*180/np.pi
    if s<1.4: print('TABLE1 other',r)
print('table dates DECam',sorted({r[0] for r in T if 'CTIO' in r[2]}),len(T))
# orbits of objects with W84 obs on 1-5 Sep
Z=json.load(open(D/'w84near.json')); E={}; first={}; P=sorted((float(r['time_bounds_lower'])+2400000.5) for r in rows)
for f in ('MPCORB.DAT.gz','DAILY.DAT'):
    for l in (gzip.open(D/'mpc'/f,'rt',encoding='latin1') if f.endswith('gz') else open(D/'mpc'/f,encoding='latin1')):
        if l[:7] in Z: E[l[:7]]=(l[166:194].strip(),float(l[92:103]),float(l[70:79]),float(l[59:68]),l[8:13],l[105],l[117:136].strip())
star=set(); prog={}
for l in open(D/'w84_2016.txt',encoding='latin1'):
    k=l[5:12]
    if k in Z and l[12]=='*' and l[15:22] in('2016 09','2016 08'): star.add(k)
ours_=0; k0={}
for k,v in Z.items():
    m=sum(any(0<=t[0]+.0006-e<.008 for e in P) for t in v); k0[k]=m
print('objects with W84 obs',len(Z),'with orbit',len(E),'discovery obs by W84 there',len(star),'with positions at times of 0288 exposures',sum(m>0 for m in k0.values()))
far=[(k,)+E[k]+(min(q[4] for q in Z[k]),k0[k]) for k in E if E[k][1]>6]; print('a>6 au:',far)
print('discovered there nearest:',sorted((min(q[4] for q in Z[k]),E.get(k,('?',0))[0:2]) for k in star)[:5])
json.dump(dict(exposures_near=L,table1=near,n_exposures=len(rows),w84_objects=len(Z),discovered=len(star),distant=far),open(D/'prog.json','w'),indent=1)
