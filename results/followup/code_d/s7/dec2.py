"""Rule 2: two DECam i images, 27 and 28 January 2019.  dec2.py          depth, astrometry, shifted places, injections (nothing printed about the target)
                                                       dec2.py target   the target"""
import sys,csv,json,pickle,numpy as np,warnings; warnings.filterwarnings('ignore')
sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
from search import followup as f; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import median_filter,maximum_filter,gaussian_filter,zoom; from scipy.signal import fftconvolve; from scipy.spatial import cKDTree
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; O=D+'dec/'; T='target' in sys.argv
ID=[('c4d_190127_042247_oo%s_i_vx_21',120.66728,2.81379,120.),('c4d_190128_050202_oo%s_i_v1_37',120.64521,2.81851,114.)]
h,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,6000,-20,40,h=2.); m0=C.T0-2400000.5
cat=[]
for q in 'ab': cat+=[(float(r['ra']),float(r['dec']),float(r['mag_r'] or 'nan'),float(r['mag_z'] or 'nan'),r['type'],float(r['mag_g'] or 'nan')) for r in csv.DictReader(open(O+f'tractor_{q}.csv'))]
cat=np.array([(a,b,c,d,e=='PSF',g) for a,b,c,d,e,g in set(cat)],float)
class Im:
    def __init__(s,name,ra,de,exp):
        a=fits.open(O+name%'i'+'.fits')[0]; s.h=a.header; m=fits.open(O+name%'d'+'.fits')[0].data; w=fits.open(O+name%'w'+'.fits')[0].data.astype(float); W=WCS(a.header); s.ra,s.de=ra,de; X,Y=[int(round(float(v))) for v in W.all_world2pix(ra,de,0)]; H=900; y0,x0=max(0,Y-H),max(0,X-H); sl=np.s_[y0:Y+H,x0:X+H]; d=a.data[sl].astype(float); bad=(m[sl]>0)|~np.isfinite(d)|(w[sl]<=0); s.bad=bad; w=np.where(bad,0,w[sl])
        t=np.where(bad,np.nan,d); med=np.nanmedian(t); sd=1.48*np.nanmedian(abs(t-med)); t=np.where(abs(t-med)>3*sd,np.nan,t); n=50; ny,nx=t.shape[0]//n+1,t.shape[1]//n+1; g=np.array([[np.nanmedian(t[j*n:(j+1)*n,i*n:(i+1)*n]) if np.isfinite(t[j*n:(j+1)*n,i*n:(i+1)*n]).sum()>200 else med for i in range(nx) if i*n<t.shape[1]] for j in range(ny) if j*n<t.shape[0]]); g=median_filter(g,3); b=zoom(np.pad(g,1,mode='edge'),n,order=1)[n:n+t.shape[0],n:n+t.shape[1]]; b=b if b.shape==t.shape else np.full(t.shape,med)
        s.d=np.where(bad,0,d-b); s.w=w; s.sig=a.header['FWHM']/2.355; k=np.arange(-9,10); s.k=np.exp(-(k[:,None]**2+k**2)/2/s.sig**2); s.k/=s.k.sum(); s.W=W; s.x0,s.y0=x0,y0; yy,xx=np.indices(d.shape); r,e=W.all_pix2world(xx+x0,yy+y0,0); s.E=(r-ra)*np.cos(np.radians(de))*3600; s.N=(e-de)*3600; s.zp=a.header['MAGZERO']; s.mjd=a.header['MJD-OBS']+exp/2/86400; s.run()
    def run(s,add=None):
        d=s.d if add is None else s.d+add; a=fftconvolve(d*s.w,s.k,'same'); b=np.maximum(fftconvolve(s.w,s.k**2,'same'),1e-12); good=b>.5*np.median(b[b>1e-9]); q=a/np.sqrt(b)
        if add is None: s.n=1.48*np.median(abs(q[good]-np.median(q[good])))
        s.sn=np.where(good,q/s.n,0); s.fl=np.where(good,a/b,0); s.err=np.where(good,s.n/np.sqrt(b),np.inf); return s.sn
    def peaks(s,t=5.): 
        j,i=np.where((s.sn==maximum_filter(s.sn,5))&(s.sn>=t)); out=[]
        for a,b in zip(j,i):
            if not(1<a<s.sn.shape[0]-2 and 1<b<s.sn.shape[1]-2): continue
            z=s.sn; dy=.5*(z[a+1,b]-z[a-1,b])/max(2*z[a,b]-z[a+1,b]-z[a-1,b],1e-6); dx=.5*(z[a,b+1]-z[a,b-1])/max(2*z[a,b]-z[a,b+1]-z[a,b-1],1e-6); dx,dy=np.clip([dx,dy],-1,1); r,e=s.W.all_pix2world(b+dx+s.x0,a+dy+s.y0,0); fw=s.d[a-3:a+4,b-3:b+4]; out.append((float(r),float(e),float(z[a,b]),float(s.zp-2.5*np.log10(max(s.fl[a,b],1e-9))),float(s.d[a,b]/max(s.fl[a,b]*s.k.max(),1e-9)),a,b))
        return np.array(out)
    def at(s,ra,de,r=.6): 
        X,Y=s.W.all_world2pix(ra,de,0); i,j=int(round(float(X)))-s.x0,int(round(float(Y)))-s.y0; q=int(np.ceil(r/.262))
        if not(q<=j<s.sn.shape[0]-q and q<=i<s.sn.shape[1]-q): return np.nan,np.nan
        z=s.sn[j-q:j+q+1,i-q:i+q+1]; return float(z.max()),float(s.zp-2.5*np.log10(5*np.median(s.err[j-q:j+q+1,i-q:i+q+1])))
I=[Im(*q) for q in ID]; cd=np.cos(np.radians(2.816)); tr=cKDTree(np.c_[cat[:,0]*cd,cat[:,1]]*3600)
P=[]
for s in I:
    p=s.peaks(); d,k=tr.query(np.c_[p[:,0]*cd,p[:,1]]*3600); g=(p[:,2]>20)&(d<1.5)&(cat[k,4]>0)&(cat[k,2]>16.5); dx=(p[g,0]-cat[k[g],0])*cd*3600; dy=(p[g,1]-cat[k[g],1])*3600; off=np.median(dx),np.median(dy); i_=cat[k[g],2]-.6*(cat[k[g],2]-cat[k[g],3]); print('MJD middle',round(s.mjd,5),'day',round(s.mjd-m0,2),'stars',g.sum(),'offset to the catalog',np.round(off,3),'scatter',round(1.48*np.median(abs(dx-off[0])),3),round(1.48*np.median(abs(dy-off[1])),3),'mag minus i from r,z',round(float(np.median(p[g,3]-i_)),2),'noise factor',round(s.n,2),'FWHM"',round(s.sig*2.355*.262,2)); s.off=off; s.dm=float(np.median(p[g,3]-i_)); p[:,0]-=off[0]/3600/cd; p[:,1]-=off[1]/3600; p[:,3]-=s.dm; P.append((p,tr.query(np.c_[p[:,0]*cd,p[:,1]]*3600)[0]))
    e=s.zp-2.5*np.log10(5*s.err)-s.dm; r=np.hypot(s.E,s.N); print('  5 sigma depth i: whole cutout 10/50/90 %',np.percentile(e[np.isfinite(e)],[10,50,90]).round(2),'within 8" of the place 0/50/100 %',np.percentile(e[(r<8)],[0,50,100]).round(2),'masked share there',round(float(s.bad[r<8].mean()),3))
U=[C.at(s.mjd,'decam') for s in I]; o=[f.offsets(u,s.ra,s.de) for u,s in zip(U,I)]; sh=np.c_[o[1][0]-o[0][0],o[1][1]-o[0][1]]+np.array([(I[1].ra-I[0].ra)*cd*3600,(I[1].de-I[0].de)*3600]); print('shift between nights',sh.mean(0).round(2),'spread',sh.std(0).round(2)); ts=cKDTree(sh); cen=[(float(np.median(q[0])),float(np.median(q[1]))) for q in o]; print('centre offsets',np.round(cen,2),'95% radius',[round(float(np.percentile(np.hypot(q[0]-c[0],q[1]-c[1]),95)),1) for q,c in zip(o,cen)])
def trans(j):                                            # sources that are not in the deep catalog and not in the other night
    p,d=P[j]; q=I[1-j]; dq=q.off; v=np.array([q.at(a+dq[0]/3600/cd,b+dq[1]/3600)[0] for a,b in p[:,:2]]); return p[(d>1.)&~(v>=3.5)],(d>1.).sum()
def test(p1,p2,ox=0.,oy=0.,R=10.):
    a=[np.c_[(p[:,0]-s.ra)*cd*3600,(p[:,1]-s.de)*3600] for p,s in zip((p1,p2),I)]; g=[np.where(np.hypot(q[:,0]-c[0]-ox,q[:,1]-c[1]-oy)<R)[0] for q,c in zip(a,cen)]; out=[]
    for i in g[0]:
        for j in g[1]:
            v=np.array([(p2[j,0]-p1[i,0])*cd*3600,(p2[j,1]-p1[i,1])*3600]); m=ts.query(v)[0]
            if m<.5 and abs(p1[i,3]-p2[j,3])<3*1.09*np.hypot(1/p1[i,2],1/p2[j,2])+.1: out.append((i,j,m,v))
    return g,out
t1,n1=trans(0); t2,n2=trans(1); print('peaks',len(P[0][0]),len(P[1][0]),'not in catalog',n1,n2,'and not in the other night',len(t1),len(t2)); rng=np.random.default_rng(3); c=0; n=0; one=[]
while n<2000:
    x,y=rng.uniform(-150,150,2)
    if np.hypot(x,y)<20: continue
    g,q=test(t1,t2,x,y); c+=len(q)>0; one.append((len(g[0]),len(g[1]))); n+=1
print('shifted places: pairs pass at',c,'of',n,'; share with a lone transient',np.mean(np.array(one)>0,0).round(3))
# injections of a moving star at other places through the whole test
def inject(mag,here):
    global rng
    ok=0; m=200 if here else 100; x=y=0.; why={}; base=[s.sn.copy() for s in I]; fl0=[s.fl.copy() for s in I]; dep=[]
    for _ in range(m):
        while not here:
            x,y=rng.uniform(-140,140,2); x=x if x>-110 and x<110 else rng.uniform(-110,110)
            if np.hypot(x,y)>20: break
        k=rng.integers(len(sh)); pk=[]
        for j,s in enumerate(I):
            r,e=s.ra+(o[j][0][k]+x+s.off[0])/3600/cd,s.de+(o[j][1][k]+y+s.off[1])/3600; X,Y=[float(v) for v in s.W.all_world2pix(r,e,0)]; X-=s.x0; Y-=s.y0; a,b=int(round(Y)),int(round(X)); H=40
            if not(H<a<s.d.shape[0]-H and H<b<s.d.shape[1]-H): pk.append(np.zeros((0,7))); continue
            yy,xx=np.mgrid[a-H:a+H+1,b-H:b+H+1]; q=np.s_[a-H:a+H+1,b-H:b+H+1]; G=np.exp(-((yy-Y)**2+(xx-X)**2)/2/s.sig**2)/(2*np.pi*s.sig**2)*10**(.4*(s.zp-mag-s.dm)); z=Im.__new__(Im); z.__dict__.update(s.__dict__); z.d=np.where(s.bad[q],0,s.d[q]+G); z.w=s.w[q]; z.x0=s.x0+b-H; z.y0=s.y0+a-H; A=fftconvolve(z.d*z.w,s.k,'same'); B=np.maximum(fftconvolve(z.w,s.k**2,'same'),1e-12); z.sn=A/np.sqrt(B)/s.n; z.fl=A/B; z.sn[:12]=0; z.sn[-12:]=0; z.sn[:,:12]=0; z.sn[:,-12:]=0; p=z.peaks()
            if len(p): p[:,0]-=s.off[0]/3600/cd; p[:,1]-=s.off[1]/3600; p[:,3]-=s.dm; d=tr.query(np.c_[p[:,0]*cd,p[:,1]]*3600)[0]; v=np.array([I[1-j].at(a_+I[1-j].off[0]/3600/cd,b_+I[1-j].off[1]/3600)[0] for a_,b_ in p[:,:2]]); r_=np.hypot((p[:,0]-s.ra)*cd*3600-o[j][0][k]-x,(p[:,1]-s.de)*3600-o[j][1][k]-y); w_=r_.argmin(); L_='not detected' if r_[w_]>.6 else 'catalog source within 1 arcsec' if d[w_]<=1 else 'source there in the other night' if v[w_]>=3.5 else 'ok'; L_+=' n%d'%(j+1); why[L_]=why.get(L_,0)+1; p=p[(d>1.)&~(v>=3.5)]
            pk.append(p if len(p) else np.zeros((0,7)))
        if len(pk[0]) and len(pk[1]): ok+=any(np.hypot((pk[0][i_,0]-I[0].ra)*cd*3600-o[0][0][k]-x,(pk[0][i_,1]-I[0].de)*3600-o[0][1][k]-y)<.8 for i_,*_ in test(pk[0],pk[1],x,y)[1])
    print('injected at the target' if here else 'injected nearby',mag,'found',ok,'of',m,why,flush=True)
for mag in (21.5,22.0,22.2,22.4,22.6): inject(mag,True)
if not T: [inject(m_,False) for m_ in (21.5,22.0,22.4)]
if T:
    g,q=test(t1,t2); print('TARGET transients within 8":',len(g[0]),len(g[1]),'pairs',len(q))
    for i,j,m,v in q: print('  pair',t1[i][:5].round(5),t2[j][:5].round(5),'miss of shift',round(m,2),'shift',v.round(2),'offsets',[((p[0]-s.ra)*cd*3600,(p[1]-s.de)*3600) for p,s in ((t1[i],I[0]),(t2[j],I[1]))])
    for nm,s,(p,d) in zip('12',I,P):
        r=np.hypot((p[:,0]-s.ra)*cd*3600,(p[:,1]-s.de)*3600); print('night',nm,'all peaks within 10": E N S/N mag sharp dist to catalog'); [print('    ',round((a[0]-s.ra)*cd*3600,2),round((a[1]-s.de)*3600,2),a[2:5].round(2),round(float(e),2)) for a,e in zip(p[r<10],d[r<10])]
        r=np.hypot(s.E,s.N); print('   highest S/N within 8"',round(float(s.sn[r<8].max()),2)); c=np.hypot((cat[:,0]-s.ra)*cd,cat[:,1]-s.de)*3600; print('   catalog sources within 10":',[(round((k[0]-s.ra)*cd*3600,1),round((k[1]-s.de)*3600,1),k[2:4].round(2).tolist()) for k in cat[c<10]])
