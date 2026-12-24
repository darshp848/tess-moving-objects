"""N1 against orbit lists by orbital plane, elements, and by place on several dates. known1.py ORBIT.json MPCORB.gz SUPP.json"""
from lib import *
import gzip, archives as A
x,cov,ep=load(sys.argv[1]); X=draw(x,cov,400); h=known.sun_state(ep); el=orbit.elements(X[:,:3]-h[0][0],X[:,3:]-h[1][0]); m={k:float(v[0]) for k,v in el.items()}; print('N1',{k:(round(float(v[0]),4),round(float(v.std()),4)) for k,v in el.items()})
pole=lambda i,O:np.array([np.sin(np.radians(i))*np.sin(np.radians(O)),-np.sin(np.radians(i))*np.cos(np.radians(O)),np.cos(np.radians(i))]); p0=pole(m['i'],m['node'])
D='0123456789ABCDEFGHIJKLMNOPQRSTUV'; J=lambda s:(np.datetime64(s)-np.datetime64('2000-01-01')).astype(int)+2451544.5; n=0; near=[]; R=[]
for l in gzip.open(sys.argv[2],'rt',encoding='latin1'):
    if len(l)<160: continue
    try: H,M,w,O,i,e,a=[float(l[p:q] or 99) for p,q in ((8,13),(26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]
    except ValueError: continue
    n+=1
    if a*(1+e)<8: continue
    s=float(np.degrees(np.arccos(min(1,pole(i,O)@p0)))); epo=J(f"{ {'I':18,'J':19,'K':20}[l[20]]}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}")-2400000.5; R.append((l[166:194].strip(),l[105],H,dict(epoch=epo,a=a,e=e,i=i,node=O,peri=w,M=M),l[194:202]))
    if s<1.5: near.append((round(s,2),l[166:194].strip(),'U',l[105],'H',H,'a',a,'e',e,'i',i,'node',O,'peri',w,'last',l[194:202]))
print('orbits read',n,'with aphelion beyond 8 au',len(R)); print('planes within 1.5 deg:'); [print('  ',q) for q in sorted(near)[:15]]
dates=[('2018-11-15',58437),('2020-01-07',58855),('2022-01-14',59593),('2024-01-15',60324)]; r0,d0=sky(X[:1],ep,[m_ for _,m_ in dates],h=8.)
for k,(dt,mj) in enumerate(dates):
    P=known.sky2unit(r0[k,0],d0[k,0]).ravel(); hit=[]
    for nm,U,H,E,last in R:
        try: ra,de,_=A.ephem(E,mj)
        except Exception: continue
        s=float(np.degrees(np.arccos(np.clip(known.sky2unit(ra[0],de[0]).ravel()@P,-1,1))))
        if s<1.5: hit.append((round(s,2),nm,'U',U,'H',H,'a',round(E['a'],1),'e',E['e'],'i',E['i'],'node',E['node'],last))
    print(dt,'aphelion beyond 8 au within 1.5 deg:',*sorted(hit)[:8],sep='\n   ')
S=json.load(open(sys.argv[3])); q=[]
for r in S:
    if r.get('i') is None or r.get('node') is None: continue
    s=float(np.degrees(np.arccos(min(1,pole(r['i'],r['node'])@p0))))
    if s<2: q.append((round(s,2),r['name'],r['a'],r['e'],r['i'],r['node'],r['peri'],r['src']))
print('reported list',len(S),'without plane',sum(r.get('i') is None or r.get('node') is None for r in S)); [print('  ',v) for v in sorted(q)[:15]]
