"""Test of rule 3 in one DECam image (Legacy Surveys viewer CCD files). From the S3 slow follow-up (tst.py, runt.py); star catalogue from the viewer."""
import s30_orb as orb,sys,re,json,os,gzip,numpy as np,archives as A,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter,maximum_filter
from scipy.optimize import least_squares; from concurrent.futures import ThreadPoolExecutor
S=orb.W
def ccd(c):
    f=S+f'ccd/{c}.fits'
    if not os.path.exists(f):
        b=A.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{c}',timeout=120).content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
        open(f+'.t','wb').write(b); os.rename(f+'.t',f)
    h=fits.open(f)[-1]; return np.array(h.data,'f4'),WCS(h.header)
def lst(ra,de):
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10')).text
    out=[]
    for m in re.finditer(r'CCD\s*<a[^>]*?/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?observed',t,re.S):
        k=re.search(r'c4d_\d{6}_\d{6}',m.group(0)); b=re.search(r'decam\s+(\w)\s+\d+',re.sub('<[^>]*>',' ',m.group(0)));
        if k: out.append((m.group(1),k.group(0),b.group(1) if b else '?'))
    return sorted(set(out))
def bgsub(a,n=128):
    bad=~np.isfinite(a)|(a==0); a=np.where(bad,np.nan,a); b=np.zeros_like(a)
    for y in range(0,a.shape[0],n):
        for x in range(0,a.shape[1],n):
            q=a[y:y+n,x:x+n]; b[y:y+n,x:x+n]=np.nanmedian(q) if np.isfinite(q).any() else 0
    return np.where(bad,0,a-b),bad
_m={}
def snmap(c):
    if c not in _m:
        if len(_m)>5: _m.clip if 0 else _m.pop(next(iter(_m)))
        a,w=ccd(c); a,bad=bgsub(a); G=gaussian_filter(a,1.7); sd=1.48*np.median(abs(G[~bad])); G[bad]=0; _m[c]=((G/sd).astype('f4'),w,a.astype('f4'),bad,sd)
    return _m[c]
def fitpsf(a,x,y,n=10,sx=None):
    X,Y=int(round(x)),int(round(y)); s=a[Y-n:Y+n+1,X-n:X+n+1].astype(float) if min(X,Y)>=n else np.zeros(0)
    if s.shape!=(2*n+1,2*n+1): return None
    yy,xx=np.mgrid[-n:n+1,-n:n+1]; e=1.48*np.median(abs(s-np.median(s)))
    if e==0: return None
    m=lambda p:p[0]*(1+((xx-p[1])**2+(yy-p[2])**2)/p[3]**2/3)**-3+p[4]
    q=[max(s[n-1:n+2,n-1:n+2].max()-np.median(s),e),x-X,y-Y,2.2,np.median(s)]
    r=least_squares(lambda p:((m(p)-s)/np.sqrt(e**2+np.maximum(s-np.median(s),0)*.25)).ravel(),q,x_scale=np.maximum(np.abs(q),.3),loss='soft_l1')
    return X+r.x[1],Y+r.x[2],abs(r.x[3]),r.x[0],np.sqrt(np.diag(np.linalg.pinv(r.jac.T@r.jac)))
import sys,json,csv,io,requests,time,numpy as np
def cat(ra,de,dr=.09,dd=.06):
    f=S+f'cat_{ra:.3f}_{de:.3f}.fits'
    if not os.path.exists(f): b=A.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',dict(ralo=f'{ra-dr:.5f}',rahi=f'{ra+dr:.5f}',declo=f'{de-dd:.5f}',dechi=f'{de+dd:.5f}'),timeout=120).content; open(f,'wb').write(b)
    from astropy.table import Table; t=Table.read(f); t['type']=[str(x).strip() for x in t['type']]; return t
def calib(c,band,ra,de):
    G,w,a,bad,sd=snmap(c); K=cat(ra,de); f=K['flux_'+band]; ok=(K['type']=='PSF')&(f>8)&(f<400); st=[]
    for r in K[ok][:250]:
        x,y=map(float,w.all_world2pix(r['ra'],r['dec'],0))
        if 15<x<a.shape[1]-15 and 15<y<a.shape[0]-15:
            q=fitpsf(a,x,y)
            if q and q[3]/q[4][0]>10 and 1<q[2]<5: st.append((q[2],r['flux_'+band]/G[int(round(q[1])),int(round(q[0]))],q[0]-x,q[1]-y))
    st=np.array(st); return dict(width=float(np.median(st[:,0])),nmgy_per_sn=float(np.median(st[:,1])),n=len(st),dx=float(np.median(st[:,2])),dy=float(np.median(st[:,3])),depth=float(22.5-2.5*np.log10(5*np.median(st[:,1]))))
def test(k,band,ra,de,cv,chips,nshift=50,verbose=True,extra=()):
    cv=np.array(cv)+np.eye(2)*.04; iv=np.linalg.inv(cv); c=np.cos(np.radians(de)); out=[]
    for ch in chips:
        G,w,a,bad,sd=snmap(ch); cal=calib(ch,band,ra,de); print('==',k,ch,band,{q:round(v,3) for q,v in cal.items()},flush=True)
        ny,nx=G.shape; pk=(G==maximum_filter(G,7))&(G>=5); yy,xx=np.where(pk); rr,dd=w.all_pix2world(xx-cal['dx'],yy-cal['dy'],0); E=(rr-ra)*c*3600; N=(dd-de)*3600
        chi=lambda e,n,o=(0,0):iv[0,0]*(e-o[0])**2+2*iv[0,1]*(e-o[0])*(n-o[1])+iv[1,1]*(n-o[1])**2
        L=[l for l in lst(ra,de) if l[1][4:10]!=k[4:10]]; prio=sorted(L,key=lambda l:(l[2]!=band,-{'g':2,'r':3,'i':4,'z':1}.get(l[2],0))); ot=[]
        # up to 12 other-night images: same band first
        tmp=[]
        for l in prio[:16]:
            try: g,w2,a2,b2,s2=snmap(l[0]); tmp.append((l,g.copy(),w2,b2.copy()))
            except Exception as x: print('  other image failed',l,repr(x)[:80])
            if len(tmp)>=12: break
            _m.clear()
        def others(r0,d0):
            v=[]
            for l,g,w2,b2 in tmp:
                x,y=map(float,w2.all_world2pix(r0,d0,0)); X,Y=int(round(x)),int(round(y))
                if 3<=X<g.shape[1]-3 and 3<=Y<g.shape[0]-3 and not b2[Y,X]:
                    s=g[Y-2:Y+3,X-2:X+3]; v.append((l[1],l[2],float(s.max()),float(g[Y,X]),float(g[Y-1:Y+2,X-1:X+2].max())))
            return v
        inside=lambda o:np.where(chi(E,N,o)<5.99)[0]
        def judge(j):
            v=others(rr[j],dd[j]); mx=max([q[2] for q in v],default=np.nan); q=fitpsf(a,xx[j],yy[j]); wd=q[2]/cal['width'] if q else np.nan; mean=sum(z[3] for z in v)/np.sqrt(max(len(v),1))
            return dict(image=k,chip=ch,band=band,E=float(E[j]),N=float(N[j]),chi2=float(chi(E[j],N[j])),sn=float(G[yy[j],xx[j]]),nother=len(v),other_max=mx,other_max1=max([q[4] for q in v],default=np.nan),others=[[q[0],q[1],round(q[2],1),round(q[4],1)] for q in v],other_mean_sn=mean,width=float(wd),mag=float(22.5-2.5*np.log10(G[yy[j],xx[j]]*cal['nmgy_per_sn'])),x=int(xx[j]),y=int(yy[j]),ra=float(w.all_pix2world(q[0]-cal['dx'],q[1]-cal['dy'],0)[0]) if q else float(rr[j]),dec=float(w.all_pix2world(q[0]-cal['dx'],q[1]-cal['dy'],0)[1]) if q else float(dd[j]),ok=bool(len(v)>=3 and mx<3.5 and mean<3.5 and .75<wd<1.35))
        # share of region on good pixels
        gx=np.random.default_rng(0).multivariate_normal([0,0],cv,3000); X,Y=w.all_world2pix(ra+gx[:,0]/c/3600,de+gx[:,1]/3600,0); X=np.round(X).astype(int);Y=np.round(Y).astype(int); on=(X>=0)&(X<nx)&(Y>=0)&(Y<ny); g_=np.zeros(len(X),bool); g_[on]=~bad[Y[on],X[on]]; print('  share of cloud on good pixels %.2f'%g_.mean(),'other-night images',[(t[0][1],t[0][2]) for t in tmp])
        J=[judge(j) for j in inside((0,0))]; out+=[dict(d,**{'depth':cal['depth']}) for d in J]
        print('  sources S/N>=5 in the 95%% region: %d, passing: %d'%(len(J),sum(d['ok'] for d in J)))
        for d in sorted(J,key=lambda d:(not d['ok'],d['other_max'])): 
            if d['ok'] or d['other_max']<6: print('   ',('PASS' if d['ok'] else 'no  '),'E %.1f N %.1f chi2 %.2f S/N %.1f mag %.2f width %.2f others max %.1f mean %.1f of %d  %.6f %.6f'%tuple(d[q] for q in ('E','N','chi2','sn','mag','width','other_max','other_mean_sn','nother','ra','dec')),'within 1 px %.1f'%d['other_max1'],flush=True)
        # control
        cs=np.sqrt(np.diag(cv)); rng=np.random.default_rng(1); cnt=n=ns=0; memo={}; tries=0; corners=w.all_pix2world([20,nx-20],[20,ny-20],0); 
        while n<nshift and tries<20000:
            tries+=1; X,Y=rng.uniform(20,nx-20),rng.uniform(20,ny-20); r0,d0=w.all_pix2world(X,Y,0); o=((r0-ra)*c*3600,(d0-de)*3600)
            if chi(*o)<24 or np.hypot(*o)>500: continue
            n+=1; f=False
            for j in inside(o):
                if j not in memo: memo[j]=judge(j)['ok']
                f|=memo[j]; ns+=memo[j]
            cnt+=f
        print('  control: %d of %d shifted places hold a passing source (%d in all)'%(cnt,n,ns),flush=True)
    return out
if __name__=='__main__':
    k,b=sys.argv[1:3]; ra,de,a_,b_,c_=map(float,sys.argv[3:8]); L=lst(ra,de); me=sys.argv[8:] or [l[0] for l in L if l[1]==k]; print('exposures at this place',len(L),L[:3],'chip',me)
    r=test(k,b,ra,de,[[a_,b_],[b_,c_]],me); json.dump(r,open(S+f'res_{k}.json','w'),indent=0)
