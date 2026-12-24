import sys,gzip,json,pickle,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known,followup as f; S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'j4b.pkl','rb')); C=f.Cloud(P,100,-7000,2500,h=8.); D='0123456789ABCDEFGHIJKLMNOPQRSTUV'; J=lambda s:(np.datetime64(s)-np.datetime64('2000-01-01')).astype(int)+2451544.5; med={k:np.median(v) for k,v in P['el'].items()}; R=[]
with gzip.open(known.CACHE/'MPCORB.DAT.gz','rt',encoding='latin1') as fh:
    for l in fh:
        if len(l)<200: continue
        try: M,w,O,i,e,a=[float(l[p:q]) for p,q in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]; lo=l[194:202]; last=J(f'{lo[:4]}-{lo[4:6]}-{lo[6:8]}')
        except (ValueError,IndexError): continue
        if a*(1+e)<15 or not 2452000<last<2461400: continue
        ep=J(f"{ {'I':18,'J':19,'K':20}[l[20]]}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}"); R.append((l[166:194].strip(),l[105],l[8:13].strip(),a,e,i,O,w,M,ep,last))
print(len(R),'orbits beyond 15 au aphelion; at the date of the last observation of each, distance from the peak-4 orbit'); hit=[]; ca={}
for r in R:
    a,e,i,O,w,M,ep,t=r[3:]; k=round(t/20)*20
    if t not in ca: U=C.at(t-2400000.5); m=U.mean(1); ca[t]=m/np.linalg.norm(m)
    p,v=known.kepler_state(np.array([a*(1-e)]),np.array([e]),np.array([np.radians(M)+np.sqrt(known.GMS/a**3)*(t-ep)]),*[np.array([np.radians(x)]) for x in (i,O,w)]); s=known.sun_state(t)[0][0]; o=known.eph()[0,3].compute(t)/known.AU; d=p[:,0]+s-o; sp=np.degrees(np.arccos(np.clip(d@ca[t]/np.linalg.norm(d),-1,1)))
    if sp<1.5: hit.append((round(float(sp),2),r[0],'U',r[1],'H',r[2],'a',a,'e',e,'i',i,'node',O,'r',round(float(np.linalg.norm(p)),1),str(np.datetime64('2000-01-01')+int(t-2451544.5))))
for x in sorted(hit)[:12]: print(x)
print('our elements',{k:round(float(v),3) for k,v in med.items()}); print('similar plane (0.7 deg in i, 2.5 in node):',[(r[0],r[1],r[3],r[4],r[5],r[6]) for r in R if abs(r[5]-med['i'])<.7 and abs((r[6]-med['node']+180)%360-180)<2.5])
for r in json.load(open(S+'sd/supp.json')):
    if r['i'] is not None and r['node'] is not None and abs(r['i']-med['i'])<.7 and abs((r['node']-med['node']+180)%360-180)<2.5: print('reported, similar plane',r['name'],r['a'],r['e'],r['i'],r['node'],r['peri'],r['src'])
