"""MPC file of isolated tracklets: every observation within 180 arcsec of each path at its own time (geocentre; parallax under 1 arcsec), then the motion of its tracklet. A6 is the control (tracklet C1M76NP is known to lie on its path)."""
import gzip,json,sys,numpy as np; from path import *
P={k:Path(*v) for k,v in states().items()}; lim=180.; hits=[]; n=bad=0; last=b''
def num(b,a,z):
    c=b[:,a:z].copy(); s=c.view('S%d'%(z-a)).ravel(); s=np.where(np.char.strip(s)==b'',b'nan',s); return s.astype(float)
f=gzip.open(S+'shared/itf.txt.gz','rb'); rest=b''
from datetime import date
while True:
    b=f.read(81*400000)
    if not b: break
    b=rest+b; m=len(b)//81*81; rest=b[m:]; A=np.frombuffer(b[:m],np.uint8).reshape(-1,81)
    if not (A[:,80]==10).all(): raise SystemExit('line length differs')
    n+=len(A)
    try:
        y,mo,d=num(A,15,19),num(A,20,22),num(A,23,32); r=15*(num(A,32,34)+num(A,35,37)/60+np.nan_to_num(num(A,38,44))/3600); de=num(A,45,47)+num(A,48,50)/60+np.nan_to_num(num(A,51,56))/3600
    except ValueError:
        keep=np.ones(len(A),bool); V=np.full((len(A),8),np.nan)
        for i,l in enumerate(A):
            l=l.tobytes()
            try: V[i]=[float(l[15:19]),float(l[20:22]),float(l[23:32]),float(l[32:34]),float(l[35:37]),float(l[38:44] or 0),float(l[45:47]),float(l[48:50])+float(l[51:56].strip() or 0)/60]
            except ValueError: bad+=1
        y,mo,d=V[:,0],V[:,1],V[:,2]; r=15*(V[:,3]+V[:,4]/60+V[:,5]/3600); de=V[:,6]+V[:,7]/60
    de=np.where(A[:,44]==ord('-'),-de,de); a=np.floor((14-mo)/12); Y=y+4800-a; M=mo+12*a-3; jd=np.floor(d)+np.floor((153*M+2)/5)+365*Y+np.floor(Y/4)-np.floor(Y/100)+np.floor(Y/400)-32045-.5+d%1
    last=max(last,A[np.nanargmax(jd)].tobytes()[15:25]) if len(A) else last
    for k,p in P.items():
        g=np.isfinite(jd+r+de)&(jd>p.lo+5)&(jd<p.hi-5); q=np.where(g)[0]; X,D,_=p.geo(jd[q]); s=sep(r[q],de[q],X,D)*3600
        for i in q[s<lim]: hits.append((k,round(float(sep(r[i],de[i],*[z[0] for z in p.geo(jd[i])[:2]])*3600),1),float(jd[i]),float(r[i]),float(de[i]),A[i].tobytes().decode('latin1').rstrip()))
    print(n,len(hits),flush=True)
out={k:[] for k in P}
for h in sorted(hits,key=lambda h:h[1]):
    out[h[0]].append(dict(sep=h[1],line=h[5]))
for k in out:
    g={}
    for h in hits:
        if h[0]==k: g.setdefault(h[5][5:12]+h[5][77:80]+h[5][15:23],[]).append(h)
    print('==',k,'observations within 180 arcsec',len(out[k]),'tracklets',len(g))
    for t,v in sorted(g.items(),key=lambda z:min(q[1] for q in z[1])):
        v.sort(key=lambda q:q[2]); a,b=v[0],v[-1]; dt=b[2]-a[2]; m=''
        if dt>.003: c=np.cos(np.radians(a[4])); u,w=P[k].geo([a[2],b[2]])[:2]; m='motion "/h E,N %.2f %.2f ; path %.2f %.2f'%((b[3]-a[3])*c*3600/dt/24,(b[4]-a[4])*3600/dt/24,(u[1]-u[0])*c*3600/dt/24,(w[1]-w[0])*3600/dt/24)
        print('  ',t,'n',len(v),'min sep',min(q[1] for q in v),m,'|',a[5][15:80])
print('lines',n,'not read',bad,'newest',last); json.dump(dict(lines=n,bad=bad,newest=last.decode(),hits=out),open(S+'known/itf.json','w'))
