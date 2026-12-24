"""Rule R3 (same sky place on other nights), R4 (neighbours), and brightness against Pan-STARRS DR2."""
from meas import *; from run1 import LIST,GF,cl; from concurrent.futures import ProcessPoolExecutor as PP
import csv
K=json.load(open(S+'a11/code1_locked.json'))['positions']; RF=json.load(open(S+'a11/refs.json')); PS={'14':'ps1_27.14_29.40.csv','18':None}
def ps(ra,de):
    import glob; b=None
    for f in glob.glob(I+'ps1_*.csv'):
        a,d=map(float,f[:-4].split('_')[-2:]); q=np.hypot((a-ra)*np.cos(np.radians(de)),d-de)
        if b is None or q<b[0]: b=(q,f)
    R=list(csv.DictReader(open(b[1]))); fl=lambda v:float(v) if v not in('','null','None') else np.nan; return {k:np.array([fl(r[k]) for r in R]) for k in R[0]},b
def zp(F,P,b,lo=.3,hi=1.2):
    ra0,de0=F.w.all_pix2world(1023,2047,0); G,w=ps(float(ra0),float(de0)); G={k:np.where(v<-90,np.nan,v) for k,v in G.items()}; m=G[b+'MeanPSFMag']; gr=G['gMeanPSFMag']-G['rMeanPSFMag']; x,y=F.w.all_world2pix(G['raMean'],G['decMean'],0,quiet=True); Z=[]
    for i in np.where((m>15.8)&(m<20.5)&(abs(G['rMeanPSFMag']-G['rMeanKronMag'])<.08)&(G[b+'MeanPSFMagErr']<.05)&(gr>.2)&(gr<1.4)&(x>25)&(x<2020)&(y>25)&(y<4068))[0]:
        d=np.hypot(x-x[i],y-y[i]); d[i]=99; X,Y=int(x[i]),int(y[i])
        if (d<3*F.f).any() or F.bad[Y-4:Y+5,X-4:X+5].any() or F.a[Y-4:Y+5,X-4:X+5].max()>.7*F.sat: continue
        q=psffit(F,P,x[i],y[i])
        if q is None or q[6]>6 or q[2]<20*q[3] or np.hypot(q[0]-x[i],q[1]-y[i])>2: continue
        Z.append((m[i]+2.5*np.log10(q[2]),gr[i]))
    Z=np.array(Z); s=(Z[:,1]>lo)&(Z[:,1]<hi); z=Z[s]; u=np.ones(len(z),bool)
    for _ in range(6): c=np.polyfit(z[u,1]-.75,z[u,0],1); e=z[:,0]-np.polyval(c,z[:,1]-.75); sc=max(rob(e[u]),.005); u=abs(e)<3*sc
    return c[1],sc,int(u.sum()),c[0]
def job(a):
    kind,n,l=a; i=l if kind=='t' else l['id'].replace('decam-',''); k=K[n]
    try:
        F=Frame(i); P,o,sn,r,r0,nb=build(F); b=F.h0['FILTER'][0]; Z=zp(F,P,b)
        if kind=='t':
            m=Z[0]-2.5*np.log10(k['flux']); e=np.sqrt((1.0857*k['eflux_empty']/k['flux'])**2+(1.25*Z[1]/np.sqrt(Z[2]))**2+.02**2); return kind,n,b,m,e,Z
        R=stars(F,P,(o,sn,r,r0),GF(cl[n]['ra'],cl[n]['dec'])); x,y=map(float,F.w.all_world2pix(k['ra'],k['dec'],0)); t=tie(R,x,y,1.); x-=0; ra,de=sky(F,x,y,t['d']); q=F.w.all_world2pix(k['ra']-t['d'][0]/3600/np.cos(np.radians(k['dec'])),k['dec']-t['d'][1]/3600,0); x,y=map(float,q)
        E=empties(F,P,x,y,200,np.random.default_rng(5)); s=rob([forced(F,P,*e)[0] for e in E]); best=max((forced(F,P,x+a,y+c)[0]/s for a in np.arange(-2,2.1,.5) for c in np.arange(-2,2.1,.5) if np.hypot(a,c)*.263<=.5),default=np.nan); X,Y=int(x+.5),int(y+.5); fl=int((F.dq[max(0,Y-4):Y+5,max(0,X-4):X+5]!=0).sum())
        dep=lambda m:10**(-.4*(m-Z[0]))/s; return kind,n,l['name'],b,best,forced(F,P,x,y)[0]/s,Z[0]-2.5*np.log10(5*s),fl,x,y,Z
    except Exception as e: return kind,n,str(l)[:60],'ERR',repr(e)[:200]
if __name__=='__main__':
    J=[('t',n,i) for n,i in LIST]+[('r',n,l) for n,_ in LIST for l in RF[n]]; O=[]
    with PP(2) as x:
        for r in x.map(job,J): O.append(r); print(*[ (round(v,3) if isinstance(v,float) else v) for v in r],flush=True)
    json.dump(O,open(S+'a11/r3phot.json','w'),default=float)
    from astropy.table import Table; import glob
    for n,_ in LIST:
        k=K[n]
        for f in glob.glob(I+'ls_*.fits'):
            a,d=map(float,f[:-5].split('_')[-2:])
            if np.hypot(a-k['ra'],d-k['dec'])<.05:
                T=Table.read(f); T.rename_columns(T.colnames,[c.lower() for c in T.colnames]); s=np.hypot((T['ra']-k['ra'])*np.cos(np.radians(k['dec'])),T['dec']-k['dec'])*3600; j=np.argsort(s)[:3]; print(n,f[-25:],'LS neighbours',[(round(float(s[q]),2),[round(float(22.5-2.5*np.log10(max(T['flux_'+b][q],1e-3))),1) for b in 'grz']) for q in j])
