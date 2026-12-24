DIR=['ztf/']
from zstack import *; from scipy.ndimage import gaussian_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def raw(r,ra,de,half=130,step=1.):
    b=DIR[0]+r['image'].replace('_sciimg',''); f=fits.open(b+'_scimrefdiffimg.fits.fz'); h=[q for q in f if q.data is not None and q.data.ndim==2][0]
    d=h.data.astype(float); med=np.nanmedian(d); sd=1.4826*np.nanmedian(abs(d-med)); bad=~np.isfinite(d)|(abs(d-med)>5*sd)|(d==0); bad=uniform_filter(bad.astype(float),3)>0; d=np.where(bad,0,d-med); w=(~bad)/sd**2
    s=10**(.4*(h.header['MAGZP']-25-NZ[r['filt']])); n=np.arange(-half,half+step/2,step); E,N=np.meshgrid(n,n); W_=WCS(h.header); X,Y=W_.world_to_pixel_values(ra+E/3600/math.cos(math.radians(de)),de+N/3600)
    d=d/s; w=w*s**2; a=map_coordinates(d*w,[Y,X],order=1,cval=0); c=map_coordinates(w,[Y,X],order=1,cval=0); return a,c      # flux per ztf px (1.012")
from scipy.signal import fftconvolve as fc
x=np.load('j21_x.npy'); f=np.load('j21.npy')[:600]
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
    half=205; IM[:]=json.load(open('z20.json')); DIR[0]='ztf20/'
    for sg,am in ((3.,.44),(6.,.2)): q=setup(600,900,half,L=sg,W_=sg); w=np.array([np.median(b[4][b[4]>0]) for b in q]); lim=np.array([25-2.5*np.log10(5/np.sqrt(b)*2*np.pi*sg**2/1.0242) for b in w]); print('5 sigma depth per image, percentiles',np.percentile(lim,[0,50,90,100]).round(2),'dropped',[(b[0]['image'][:30],round(float(l),1)) for b,l in zip(q,lim) if l>np.median(lim)+1.2]); q=[b for b,l in zip(q,lim) if l<=np.median(lim)+1.2]; z=go(q,f,half,amp=am); d=np.array([a[0]['day'] for a in q]); m=np.median(d); t=z(0,0); print('sigma',sg,'halves %.1f %.1f'%(z(0,0,d<m)[0],z(0,0,d>=m)[0]),'best orbit',t[5],{k:round(float(v[0]),3) for k,v in el(f[t[5]][None]).items()}); np.save('r11_%d.npy'%sg,f[t[5]])
