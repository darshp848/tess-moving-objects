from env import *
import requests,io,warnings; warnings.filterwarnings('ignore')
from search import followup as f
from astropy.table import Table
from astropy.io import fits
from scipy.ndimage import gaussian_filter,maximum_filter,map_coordinates
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,1500,-100,115); PX=.5
def info(ch): h_=fits.open(SC/'ccd'/f'{ch}.fits')[-1].header; return {k:h_.get(k) for k in ('FILTER','MJD-OBS','MJD_OBS','EXPTIME','FWHM','BAND')}
for ref,band in (('190227_092325','i'),('190215_074213','g')):
    J=json.load(open(SC/f'dg_{ref}.json')); m=J['mjd']; U=C.at(m,'decam'); ra0,de0=J['ra0'],J['de0']; E,N=f.offsets(U,ra0,de0); c=np.cos(np.radians(de0))
    x0,x1,y0,y1=E.min()-60,E.max()+60,N.min()-60,N.max()+60; gx=np.arange(x0,x1,PX); gy=np.arange(y0,y1,PX); GX,GY=np.meshgrid(gx,gy); RA=ra0+GX/3600/c; DE=de0+GY/3600; print(ref,band,GX.shape,info(J['chips'][0]),flush=True)
    T=[]
    B=[(a,b) for a in np.arange(RA.min(),RA.max(),.08) for b in np.arange(DE.min(),DE.max(),.08)]
    def box(q):
        for _ in range(5):
            try: x=Table.read(io.BytesIO(requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=q[0],rahi=q[0]+.08,declo=q[1],dechi=q[1]+.08),timeout=120).content)); return np.c_[x['ra'],x['dec'],np.max([np.array(x['flux_'+k],float) for k in 'griz'],0)]
            except Exception: pass
        print('box failed',q); return np.zeros((0,3))
    with ThreadPoolExecutor(4) as p: T=np.concatenate(list(p.map(box,B)))
    T=T[T[:,2]>.25]; mask=np.zeros(GX.shape,bool); mg=22.5-2.5*np.log10(T[:,2]); rad=np.clip(1.1+.55*np.maximum(0,21.5-mg)**1.15,1.1,60)
    for a,b,r in zip((T[:,0]-ra0)*c*3600,(T[:,1]-de0)*3600,rad):
        i0,i1=np.searchsorted(gx,(a-r,a+r)); j0,j1=np.searchsorted(gy,(b-r,b+r))
        if i0<i1 and j0<j1: mask[j0:j1,i0:i1]|=(GX[j0:j1,i0:i1]-a)**2+(GY[j0:j1,i0:i1]-b)**2<r*r
    print('  sources',len(T),'masked',mask.mean().round(2),flush=True)
    def grid(ch):
        a,w=f.ccd_image(ch,'ls-dr10',SC/'ccd'); a=np.array(a,float); bad=~np.isfinite(a)|(a==0); a=np.where(bad,0,a-np.median(a[~bad])); x,y=w.all_world2pix(RA,DE,0); H,W=a.shape; ok=(x>20)&(x<W-21)&(y>20)&(y<H-21); b=gaussian_filter(np.where(bad,0,a),1.); wt=gaussian_filter((~bad).astype(float),1.); v=np.where(ok,map_coordinates(b,[np.clip(y,0,H-1),np.clip(x,0,W-1)],order=1),0); g=ok&(map_coordinates(wt,[np.clip(y,0,H-1),np.clip(x,0,W-1)],order=1)>.98); s=1.48*np.median(np.abs(v[g&~mask])) if g.sum()>1000 else np.inf; return v,g,s
    def smooth(v,g,sig,s):
        k=g&~mask&(np.abs(v)<6*s); A=gaussian_filter(np.where(k,v,0),sig/PX); D_=gaussian_filter(k.astype(float),sig/PX); back=gaussian_filter(np.where(k,v,0),20/PX)/np.maximum(gaussian_filter(k.astype(float),20/PX),.05); return np.where(D_>.35,A/np.maximum(D_,.1)-back,np.nan)
    def comb(chs):
        V=np.zeros(GX.shape); GG=np.zeros(GX.shape,bool); s=1
        for ch in chs:
            v,g,s=grid(ch); V=np.where(g&~GG,v,V); GG|=g
        return V,GG,s
    V,GG,s=comb(J['chips'])
    import re
    ot={}; gd=np.array([[E.min(),N.max()],[np.median(E),np.median(N)],[E.max(),N.min()],[np.percentile(E,20),np.percentile(N,75)],[np.percentile(E,80),np.percentile(N,25)]])
    for e_,n_ in gd:
        try: t_=known.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra0+e_/3600/c:.5f}',dec=f'{de0+n_/3600:.5f}',layer='ls-dr10'),tries=4).text
        except Exception: continue
        for ch,ex_,r_,fl_ in re.findall(r'/viewer/ccd/ls-dr10/([\w-]+)\.xhtml.*?, ([\d.]+) sec.*?(c4d_\d{6}_\d{6})_\w+?_(\w)_',t_,re.S):
            if fl_==band and r_[4:10]!=ref[:6] and float(ex_)>=50: ot.setdefault(r_,set()).add(ch)
    print('  other nights, same filter',{k:len(v) for k,v in ot.items()},flush=True); use=[]
    for r_,chs in sorted(ot.items(),key=lambda q:-len(q[1])):
        if len(use)>=5: break
        try: v,g,s2=comb(sorted(chs))
        except Exception as ex_: print(r_,str(ex_)[:60]); continue
        if (g&GG).mean()>.1: use.append((r_,v,g,s2)); print('   other',r_,'overlap',(g&GG).mean().round(2),flush=True)
        for ch in chs: (SC/'ccd'/f'{ch}.fits').unlink(missing_ok=True)
    for sig in (1.5,3.):
        M=smooth(V,GG,sig,s); O=[smooth(v,g,sig,s2) for _,v,g,s2 in use]; O=np.array([np.where(np.isfinite(o),o,np.nan) for o in O]); mo=np.nanmedian(O,0) if len(O) else np.zeros(M.shape); mo=np.where(np.isfinite(mo),mo,0); n_o=np.isfinite(O).sum(0) if len(O) else 0*M
        nz=lambda q:1.48*np.nanmedian(np.abs(q-np.nanmedian(q))); O=np.array([o/nz(o) for o in O]); Dm=M.copy(); Dm[~GG]=np.nan; sd=1.48*np.nanmedian(np.abs(Dm-np.nanmedian(Dm))); z=np.nan_to_num((Dm-np.nanmedian(Dm))/sd,nan=-9); pk=(z==maximum_filter(z,int(3*sig/PX)))&(z>3.8); jy,jx=np.where(pk); e,n=gx[jx],gy[jy]; q=cKDTree(np.c_[E,N]).query(np.c_[e,n])[0]
        kf_=np.median([d['mag']+2.5*np.log10(1) for d in J['det'][:1]]) if 0 else 0
        fl=z[jy,jx]*sd*4*np.pi*(sig/PX)**2*(PX/.262)**2      # flux in image units for a source as wide as the kernel
        o=np.argsort(-z[jy,jx]); ref_=np.array([np.nanmax([-9]+[o_[a_,b_] for o_ in O])<3 for a_,b_ in zip(jy,jx)]); print('  passing anywhere z>=4.5',int((ref_&(z[jy,jx]>=4.5)).sum()),'z>=5',int((ref_&(z[jy,jx]>=5)).sum()),'area share of region',round(float((cKDTree(np.c_[E,N]).query(np.c_[GX[::8,::8].ravel(),GY[::8,::8].ravel()])[0]<8).mean()),2)); print('  sigma',sig,'peaks',len(o),'in region',(q<8).sum(),'highest',np.round(z[jy,jx][o][:5],1)); [print('     EN',round(e[i]),round(n[i]),'RA',round(ra0+e[i]/3600/c,5),round(de0+n[i]/3600,5),'z',round(z[jy[i],jx[i]],1),'near',round(q[i]),'others',int(n_o[jy[i],jx[i]]),'other z',np.round([o_[jy[i],jx[i]] for o_ in O],1),'flux',round(fl[i],1)) for i in o if z[jy[i],jx[i]]>=4.5 and q[i]<10 and np.nanmax([-9]+[o_[jy[i],jx[i]] for o_ in O])<3]
        np.savez_compressed(SC/f'ext_{band}_{sig}.npz',z=z.astype('f4'),gx=gx,gy=gy)
