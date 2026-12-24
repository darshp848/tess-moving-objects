DIR=['ztf/']
from zstack import *; from scipy.ndimage import gaussian_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def raw(r,ra,de,half=130,step=1.):
    b=DIR[0]+r['image'].replace('_sciimg',''); f=fits.open(b+'_scimrefdiffimg.fits.fz'); h=[q for q in f if q.data is not None and q.data.ndim==2][0]
    d=h.data.astype(float); med=np.nanmedian(d); sd=1.4826*np.nanmedian(abs(d-med)); bad=~np.isfinite(d)|(abs(d-med)>5*sd)|(d==0); bad=uniform_filter(bad.astype(float),3)>0; d=np.where(bad,0,d-med); w=(~bad)/sd**2
    s=10**(.4*(h.header['MAGZP']-25-NZ[r['filt']])); n=np.arange(-half,half+step/2,step); E,N=np.meshgrid(n,n); W_=WCS(h.header); X,Y=W_.world_to_pixel_values(ra+E/3600/math.cos(math.radians(de)),de+N/3600)
    d=d/s; w=w*s**2; a=map_coordinates(d*w,[Y,X],order=1,cval=0); c=map_coordinates(w,[Y,X],order=1,cval=0); return a,c      # flux per ztf px (1.012")
from scipy.signal import fftconvolve as fc
x=np.load('j21_x.npy'); f=np.load('j21.npy')[:300]
def setup(lo,hi,half,L=15.,W_=2.,step=1.):
    R=[r for r in IM if lo<=r['day']<=hi and os.path.exists(DIR[0]+r['image'].replace('_sciimg','')+'_scimrefdiffimg.fits.fz')]; ep=[obs(r['mjd']+15/86400,'ztf') for r in R]; S0=sky(x[None],ep,4.)[:,:,0]
    S1=sky(x[None],[(e[0]+.5,e[1]) for e in ep],4.)[:,:,0]  # same observer: motion on the sky from orbit alone (no parallax change)
    n=np.arange(-60,61); xx,yy=np.meshgrid(n,n); out=[]
    for i,r in enumerate(R):
        t=np.arctan2((S1[i,0]-S0[i,0])*np.cos(np.radians(S0[i,1])),S1[i,1]-S0[i,1]); u=xx*np.sin(t)+yy*np.cos(t); v=xx*np.cos(t)-yy*np.sin(t); k=np.exp(-.5*(u/L)**2-.5*(v/W_)**2)
        try: a,c=raw(r,*S0[i],half=half)
        except Exception as e: print('  skip',r['image'][:30],str(e)[:50]); continue
        a,c=np.nan_to_num(a),np.nan_to_num(c); 
        if (c>0).mean()<.3: print('  skip coverage',r['image'][:30],(c>0).mean().round(2)); continue
        g=c>0; c=np.where(c>.2*np.median(c[g]),c,0); a=np.where(c>0,a,0); med=np.average((a/np.maximum(c,1e-12))[c>0],weights=c[c>0]); med=np.median((a/np.maximum(c,1e-12))[c>0]); p=fc(a-med*c,k,'same'); q=fc(c,k*k,'same'); full=fc(c,k*k,'same')/((k*k).sum()*np.median(c[c>0])); q=np.maximum(q,1e-12); z=p/np.sqrt(q); ok=full>.5; sd=1.4826*np.median(abs(z[ok]-np.median(z[ok]))); p=np.where(ok,p,0)/sd**2; q=np.where(ok,q,0)/sd**2
        out.append((r,ep[i],S0[i],p,q,np.degrees(t)%180))
    print('images',len(out),'PA',out[0][5].round(1),out[-1][5].round(1)); return out
def run(o,half,f,ctl=True):
    R=[q[0] for q in o]; S0=np.array([q[2] for q in o]); A=np.array([q[3] for q in o]); B=np.array([q[4] for q in o]); s=sky(f,[q[1] for q in o],4.); cd=np.cos(np.radians(S0[:,1]))[:,None]; DX=(s[:,0]-S0[:,:1])*cd*3600; DY=(s[:,1]-S0[:,1:])*3600; I=np.arange(len(o))[:,None]
    def z(cx,cy):
        X=np.rint(DX+cx+half).astype(int);Y=np.rint(DY+cy+half).astype(int); ok=(X>=0)&(X<=2*half)&(Y>=0)&(Y<=2*half); X=np.clip(X,0,2*half);Y=np.clip(Y,0,2*half); return (A[I,Y,X]*ok).sum(0),(B[I,Y,X]*ok).sum(0)
    p,q=z(0,0); t=p/np.sqrt(np.maximum(q,1e-9)); c=[]
    if ctl:
        pa=np.radians(62)
        for perp in (-130,-105,-80,-60,60,80,105,130):
            for par in (-60,-36,-12,12,36,60):
                a,b=z(perp*np.cos(pa)+par*np.sin(pa),-perp*np.sin(pa)+par*np.cos(pa)); m=b>.3*np.median(q); c.append((a/np.sqrt(np.maximum(b,1e-9)))[m].max() if m.any() else np.nan)
    return t,p,q,np.array(c),DX,DY
def go(o,f,half,amp=.36):
    S0=np.array([q[2] for q in o]); A=np.array([q[3] for q in o]); B=np.array([q[4] for q in o]); s=sky(f,[q[1] for q in o],4.); cd=np.cos(np.radians(S0[:,1]))[:,None]; DX=(s[:,0]-S0[:,:1])*cd*3600; DY=(s[:,1]-S0[:,1:])*3600; I=np.arange(len(o))[:,None]
    def z(cx,cy,wh=slice(None)):
        b=(-9,)
        for u_ in (-2,-1,0,1,2):
            for v_ in (-2,-1,0,1,2):
                X=np.rint(DX+cx+u_+half).astype(int);Y=np.rint(DY+cy+v_+half).astype(int); ok=(X>=0)&(X<=2*half)&(Y>=0)&(Y<=2*half); X=np.clip(X,0,2*half);Y=np.clip(Y,0,2*half); p=(A[I,Y,X]*ok)[wh].sum(0);q=(B[I,Y,X]*ok)[wh].sum(0); r=p/np.sqrt(np.maximum(q,1e-9)); k=r.argmax()
                if r[k]>b[0]: b=(r[k],u_,v_,p[k]/max(q[k],1e-9),q[k],k)
        return b
    t=z(0,0); c=[]; pa=np.radians(62)
    for perp in (-105,-80,-60,-45,45,60,80,105):
        for par in (-60,-36,-12,12,36,60): c.append(z(perp*np.cos(pa)+par*np.sin(pa),-perp*np.sin(pa)+par*np.cos(pa))[0])
    print('images',len(o),'offset range from reference',np.abs(DX).max().round(),np.abs(DY).max().round(),'S/N %.2f at %d %d amp %.2f; controls max %.2f median %.2f; expected %.1f'%(t[0],t[1],t[2],t[3],max(c),np.median(c),amp*np.sqrt(t[4]))); return z



if __name__=='__main__':
    import io,contextlib
    SETS=[('2018 Sep','ztf/','ssois0.json',-16.5,16.5,1),('2018 Aug','ztf/','ssois0.json',-46,-16.5,1),('2018 Sep-Oct','ztf/','ssois0.json',16.5,34,1),('2018 Nov','ztf2/','ssj44.json',55,69,1),('2019 Jun-Dec','ztf2/','ssj44.json',290,480,300),('2021 Aug-Oct 10','ztf21/','z21.json',1000,1130,1),('2021 Oct 10-Dec','ztf21/','z21.json',1130,1300,1)]
    for nm,dr,ls,lo,hi,nf in SETS:
        IM[:]=[r for r in json.load(open(ls)) if r['archive']=='ztf']; DIR[0]=dr; half=130 if nf==1 else 200
        for sg in (3.,6.,10.):
            with contextlib.redirect_stdout(io.StringIO()): q=setup(lo,hi,half,L=sg,W_=sg)
            P=0;B=0
            f1=np.median(f,0)[None] if nf==1 else f[:nf]; s=sky(f1,[a[1] for a in q],4.); S0=np.array([a[2] for a in q]); cd=np.cos(np.radians(S0[:,1]))[:,None]; X=np.rint((s[:,0]-S0[:,:1])*cd*3600+half).astype(int); Y=np.rint((s[:,1]-S0[:,1:])*3600+half).astype(int); I=np.arange(len(q))[:,None]; A=np.array([a[3] for a in q]);BB=np.array([a[4] for a in q])
            g=lambda dx,dy:(A[I,np.clip(Y+dy,0,2*half),np.clip(X+dx,0,2*half)].sum(0),BB[I,np.clip(Y+dy,0,2*half),np.clip(X+dx,0,2*half)].sum(0))
            best=max(((lambda p,b:(p/np.sqrt(b)).max())(*g(dx,dy)),dx,dy) for dx in range(-3,4) for dy in range(-3,4)); p,b=g(0,0); k=(p/np.sqrt(b)).argmax(); z0=(p/np.sqrt(b))[k]; ctl=[]
            for t in np.linspace(0,2*np.pi,24,endpoint=False): u_,w_=g(int(60*np.cos(t)),int(60*np.sin(t))); ctl.append((u_/w_)[k])
            un=2*np.pi*sg**2/1.012**2; F_=(p/b)[k]*un; e=1.48*np.median(abs(np.array(ctl)-np.median(ctl)))*un; print('%-16s n %d sigma %d": at the orbit flux %.1f +- %.1f (from 24 places; r %s), S/N %.1f; best within 3 px S/N %.1f at %d %d'%(nm,len(q),sg,F_,e,'%.2f'%(25-2.5*np.log10(F_)) if F_>0 else '-',z0,*best),flush=True)
