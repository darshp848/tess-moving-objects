from ext import *; from scipy.signal import fftconvolve as fc
x=np.load('x0.npy'); f=np.load('post0.npy')[:1500]
def setup(lo,hi,half,L=15.,W_=2.,step=1.):
    R=[r for r in IM if lo<=r['day']<=hi and os.path.exists('ztf/'+r['image'].replace('_sciimg','')+'_scimrefdiffimg.fits.fz')]; ep=[obs(r['mjd']+15/86400,'ztf') for r in R]; S0=sky(x[None],ep,4.)[:,:,0]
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
if __name__=='__main__':
    for nm,lo,hi,half in (('A',-46,-16.5,200),('B',16.5,34,280),('C',55,69,290)):
        o=setup(lo,hi,half); t,p,q,c,DX,DY=run(o,half,f); k=t.argmax(); print(nm,'S/N %.2f, flux r %.2f; controls max %.2f median %.2f n %d'%(t[k],25-2.5*np.log10(p[k]/q[k]*0+1e-9+max(p[k]/q[k],1e-9)*2*np.pi*30/1.012**2),np.nanmax(c),np.nanmedian(c),np.isfinite(c).sum()),'median over orbits %.2f'%np.median(t),'orbit r %.2f'%el(f[k][None])['r'][0]); np.save('z_'+nm,t)
    a,b,c=[np.load(f'z_{n}.npy') for n in 'ABC']; k=np.where((a>3)&(b>3))[0]; print('orbits with A>3 and B>3:',len(k)); k=(np.maximum(a,0)**2+np.maximum(b,0)**2).argmax(); print('joint best',a[k].round(2),b[k].round(2),'C there',c[k].round(2),{q:v[0].round(3) for q,v in el(f[k][None]).items()})
