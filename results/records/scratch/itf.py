import sys,pickle,gzip,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'peak.pkl','rb')); T0=2457000+P['t0']; W=200
D0={}; R=[]
for y in (2019,2020):
    for m in range(1,13):
        for d in range(1,32):
            try: D0[f'{y} {m:02} {d:02}']=(np.datetime64(f'{y}-{m:02}-{d:02}')-np.datetime64('2000-01-01')).astype(int)+2451544.5
            except ValueError: pass
with gzip.open(S+'mpc/itf.txt.gz','rt',encoding='latin1') as f:
    for l in f:
        j=D0.get(l[15:25])
        if j is None or abs(j-T0)>W: continue
        try:
            ra=15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600)
            if not 55<ra<100: continue
            de=int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600; de=-de if l[44]=='-' else de
            if not 25<de<60: continue
            R.append((l[5:12],j+float('0'+l[25:32].strip())+69.2/86400,ra,de,l[65:70],l[77:80]))
        except ValueError: pass
print('ITF observations in the box',len(R),flush=True)
O=orbit.Orbits(P['bary'],P['jd'],T0-W-5,T0+W+5); tr={}
for r in R: tr.setdefault((r[0],r[5],int(r[1])),[]).append(r)
print('tracklets',len(tr)); hits=[]; cache={}
for k,v in tr.items():
    t=np.mean([r[1] for r in v]); q=round(t*4)/4
    if q not in cache:
        c=[]
        for a in (q-.5,q,q+.5): ob=known.eph()[0,3].compute(a)/known.AU+known.eph()[3,399].compute(a)/known.AU; c.append(O.seen(a,ob)[0])
        cache[q]=c
    A,B,C=cache[q]; u=B+(C-A)*(t-q); x=known.sky2unit(np.mean([r[2] for r in v]),np.mean([r[3] for r in v])); s=np.rad2deg(np.linalg.norm(u-x[:,None],axis=0)).min()*3600
    if s<600:
        v.sort(key=lambda r:r[1]); dt=v[-1][1]-v[0][1]; w=known.sky2unit(v[-1][2],v[-1][3])-known.sky2unit(v[0][2],v[0][3]); mo=(C-A).mean(1); rate=np.linalg.norm(w)/dt*206265 if dt>.005 else np.nan
        dv=np.linalg.norm(w/dt-mo)*206265 if dt>.005 else np.nan; hits.append((round(s),k,round(t-T0,1),len(v),round(float(rate)),round(float(np.linalg.norm(mo)*206265)),round(float(dv)),v[0][4]))
hits.sort(key=lambda z:z[0]); print('near the cloud (<600 arcsec):',len(hits)); 
for z in hits[:15]: print(z)
print('similar motion (<100 arcsec/day):'); [print(z) for z in hits if z[6]<100]
