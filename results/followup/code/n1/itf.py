"""MPC isolated tracklets near the N1 path, 2003 to 2026. itf.py ORBIT.json ITF.gz"""
from lib import *; import gzip
from scipy.interpolate import CubicSpline
x,c,ep=load(sys.argv[1]); X=draw(x,c,40); lo,hi=2452700.5,2461400.5; O=orbit.Orbits(X,np.full(40,ep),lo-20,hi+20,h=8.); T=np.arange(lo,hi,2.); U=[]
for t in T: _,o=observer(t-2400000.5); U.append(O.seen(t,o)[0])
U=np.array(U); m=U[:,:,0]; sp=np.array([np.degrees(np.arccos(np.clip(U[i].T@m[i],-1,1))).max()*3600 for i in range(len(T))]); cs=CubicSpline(T,m); ra,de=known.unit2sky(m.T); print('widest error arcsec',sp.max().round(1),'path RA',ra.min().round(1),ra.max().round(1),'Dec',de.min().round(1),de.max().round(1)); n=0; hit=[]; buf=[]; dj={}; d0,d1=de.min()-1,de.max()+1
def flush():
    global buf
    if not buf: return
    t=np.array([b[1] for b in buf]); u_=known.sky2unit(np.array([b[2] for b in buf]),np.array([b[3] for b in buf])).T; q=cs(t); q/=np.linalg.norm(q,axis=1)[:,None]; s=np.degrees(np.linalg.norm(u_-q,axis=1))*3600; lim=np.interp(t,T,sp)+30
    for i in np.where(s<np.maximum(lim,60))[0]: hit.append((round(float(s[i]),1),*buf[i]))
    buf=[]
for l in gzip.open(sys.argv[2],'rt',encoding='latin1'):
    k=l[15:25]
    try:
        if k not in dj: dj[k]=(np.datetime64(k.replace(' ','-'))-np.datetime64('2000-01-01')).astype(int)+2451544.5
        if not lo<dj[k]<hi: continue
        r=15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44])/3600); d=int(l[45:47])+int(l[48:50])/60+float(l[51:56] or 0)/3600; d=-d if l[44]=='-' else d
        if not d0<d<d1: continue
        buf.append((l[5:12],dj[k]+float('0'+l[25:32].strip()),r,d,l[65:71],l[77:80],k)); n+=1
        if len(buf)>50000: flush()
    except ValueError: pass
flush(); print('observations in the Dec range',n,'within 60 arcsec of the place at their own time:',len(hit)); [print(h) for h in sorted(hit)[:20]]
