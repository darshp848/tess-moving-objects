S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,re,io,gzip,os,pickle,numpy as np; sys.path.insert(0,S)
import rf; import archives as A
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter,maximum_filter; import warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
os.makedirs(S+'ccd',exist_ok=True)
def ccd(c):
    f=S+f'ccd/{c}.fits'
    if not os.path.exists(f):
        b=A.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{c}',timeout=90).content; open(f,'wb').write(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
    h=fits.open(f)[-1]; return h.data,WCS(h.header)
def lst(ra,de):
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10')).text; return re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t)
def smap(c,ra,de,half=150):
    a,w=ccd(c); x,y=map(float,w.all_world2pix(ra,de,0)); x,y=int(round(x)),int(round(y)); y0,x0=max(0,y-half),max(0,x-half); s=np.array(a[y0:y+half+1,x0:x+half+1],float)
    if min(s.shape)<60: return None
    bad=~np.isfinite(s)|(s==0); s=np.where(bad,0,s-np.median(s[~bad])); G=gaussian_filter(s,1.7); sd=1.48*np.median(abs(G[~bad]-np.median(G[~bad]))); yy,xx=np.indices(s.shape); r,d=w.all_pix2world(xx+x0,yy+y0,0); return G/sd,r,d,s,bad,G,sd
if __name__=='__main__':
    x,C=pickle.load(open(S+'fit3b.pkl','rb')); p=rf.draw(x,C,2000); fur=json.load(open(S+'fur3b.json')); T=sys.argv[1:]
    for r in fur:
        k=r['image'][:17]
        if r['archive']!='decam' or k not in T: continue
        ep=rf.obs(r['mjd']+r['exptime']/2/86400,'decam'); s=rf.sky(p,[ep])[0]; ra0,de0=np.median(s[0]),np.median(s[1]); c=np.cos(np.radians(de0)); cv=np.cov(np.array([(s[0]-ra0)*c,(s[1]-de0)])*3600)+np.eye(2)*.04; L=lst(ra0,de0); L=sorted(set(L)); me=[l for l in L if l[1]==k]
        print('==',k,r['filt'],r['exptime'],'pred',ra0.round(5),de0.round(5),'cov',cv.round(1).tolist(),'exposures listed',len(L),'this one',me,flush=True)
        if not me: continue
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda l:_try(l[0]),L))if 0 else None
        m=smap(me[0][0],ra0,de0)
        if m is None: print('  edge'); continue
        sn,R,D,im,bad,G,sd=m; ot=[]
        for l in L:
            if l[1][4:10]==k[4:10]: continue
            try: q=smap(l[0],ra0,de0); 
            except Exception as e: continue
            if q is not None: ot.append((l[1],q[0],q[1],q[2]))
        ex=(R-ra0)*c*3600; ey=(D-de0)*3600; iv=np.linalg.inv(cv); pk=(sn==maximum_filter(sn,7))&(sn>=5); P_=[]
        for a,b in zip(*np.where(pk)):
            v=[]
            for n_,q,r2,d2 in ot:
                h=np.hypot((r2-R[a,b])*c*3600,(d2-D[a,b])*3600)<.6
                if h.any(): v.append(q[h].max())
            P_.append((ex[a,b],ey[a,b],sn[a,b],max(v) if v else np.nan,len(v),R[a,b],D[a,b],a,b))
        tr=[q for q in P_ if q[4]>=2 and q[3]<3.5]; chi=lambda q,o=(0,0): np.array([q[0]-o[0],q[1]-o[1]])@iv@np.array([q[0]-o[0],q[1]-o[1]])
        inr=[q for q in tr if chi(q)<5.99]; rng=np.random.default_rng(1); cnt=0; n=0; area=np.pi*5.99*np.sqrt(np.linalg.det(cv))
        while n<50:
            o=rng.uniform(-28,28,2)
            if chi((*o,))<20: continue
            n+=1; cnt+=any(chi(q,o)<5.99 for q in tr)
        print('  other nights',len(ot),'peaks S/N>=5:',len(P_),'transient:',len(tr),'in 95%% ellipse (area %.0f sq arcsec): %d; shifted places passing: %d/50'%(area,len(inr),cnt)); 
        for q in sorted(tr,key=chi)[:6]: print('    E %.1f N %.1f chi2 %.1f S/N %.1f, others max %.1f of %d, RA %.5f Dec %.5f'%(q[0],q[1],chi(q),q[2],q[3],q[4],q[5],q[6]))
        al=[q for q in P_ if chi(q)<5.99]; print('    all sources inside:',[(round(q[0],1),round(q[1],1),round(q[2],1),round(q[3],1)) for q in al],flush=True); np.savez(S+'t_'+k,im=im,R=R,D=D,sn=sn)
