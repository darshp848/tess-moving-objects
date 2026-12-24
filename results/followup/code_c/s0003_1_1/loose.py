"""Do the listed objects fit the S3 track? Mean anomaly free (it is not in the lists); place compared in arcsec, speed in arcsec/day, seen from TESS."""
from pk import *; import requests
L=D.tracks[0]['line']; tt=np.linspace(L['start'],L['stop'],9); ob=ephem.tess(tt); k=int(round(T0-TG[0])); sun=PG[k,0]
def track(el,M):
    e=dict(el,epoch=T0-2400000.5,M=M); lt=np.zeros(9)
    for _ in range(3): x=A.helio(e,tt-2400000.5-lt)+sun-ob; r=np.linalg.norm(x,axis=1); lt=r/link.C
    y=link.plane(x/r[:,None],D.W[0][1])*link.AS; f=np.polyfit(tt-tt.mean(),y,1); return f[1],f[0],r.mean()
def scan(n,el):
    Ms=np.arange(0,360,.02); lam=None; b=None
    Mg=np.arange(0,360,1.); d=[np.hypot(*track(el,m)[0]) for m in Mg]; m0=Mg[int(np.argmin(d))]
    for h in (.1,.005): 
        g=m0+np.arange(-15,16)*h; d=[np.hypot(*track(el,m)[0]) for m in g]; m0=g[int(np.argmin(d))]
    p,v,r=track(el,m0); print(PKN,n,'nearest approach of the path to the track: offset E %.0f N %.0f arcsec; speed %.2f %.2f against %.2f %.2f arcsec/day (error %.1f); distance %.1f au'%(*p,*v,L['rate_ra'],L['rate_dec'],L['sigma_rate'],r))
C=dict(P=[('GCT0028',dict(a=39.463,e=.2595,i=22.528,node=137.946,peri=301.791))],Q=[('GCT0128 = 2026 GJ131',dict(a=41.399,e=.1129,i=23.613,node=126.369,peri=107.771))])[PKN]
for n,e in C: scan(n,e)
