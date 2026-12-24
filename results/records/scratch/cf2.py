import re; S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
src=open(S+'cf1.py').read().split('# Gaia stars')[0]; import sys; exec(src)
import collections
from scipy.ndimage import maximum_filter,binary_dilation,median_filter
M=[m for m in json.load(open(S+'cfht_meta.json')) if m['on']>.5]; N=collections.defaultdict(list)
for m in M: N[int(m['day'])].append(m)
PX=.2; HW=int(sys.argv[2]) if len(sys.argv)>2 else 500       # grid half width, px of 0.2 arcsec
files={}
def load(m):
    k=m['id']
    if k not in files:
        x=[q for q in fits.open(S+f'cfht/{k}.fits') if q.header.get('EXTNAME')==m['ext'] and q.data is not None][0]; files[k]=(x.data.astype('f4'),WCS(x.header))
    return files[k]
def grid(ra0,de0): n=np.arange(-HW,HW+1)*PX/3600; E,Nn=np.meshgrid(n,n); return ra0+E/np.cos(np.radians(de0)),de0+Nn
def res(m,R,D):
    A,w=load(m); X,Y=w.all_world2pix(R,D,0); X=X+m['off'][0]; Y=Y+m['off'][1]; ny,nx=A.shape; bad=(X<4)|(X>nx-5)|(Y<4)|(Y>ny-5); y0,y1,x0,x1=[int(np.clip(v,0,l)) for v,l in ((Y.min()-8,ny),(Y.max()+9,ny),(X.min()-8,nx),(X.max()+9,nx))]
    if bad.all() or y1-y0<20 or x1-x0<20: return None
    B=A[y0:y1,x0:x1]; Z=map_coordinates(B,[Y-y0,X-x0],order=3,mode='nearest').astype('f4'); Z[bad]=np.nan; Z-=np.nanmedian(Z); g=np.where(np.isfinite(Z),Z,0); 
    return Z*10**(-.4*(m['zp']-24.4))/m['exp']*300        # counts of a 300 s exposure at zero point 24.4
if __name__=='__main__':
    allr={}
    for d,ms in sorted(N.items()):
        t0=np.mean([m['mjd'] for m in ms]); c0=cloud(t0); ra0,de0=np.median(c0[0]),np.median(c0[1]); R,D=grid(ra0,de0); oth=[res(m,R,D) for q,mm in N.items() if q!=d for m in mm]; oth=[o for o in oth if o is not None and np.isfinite(o).mean()>.3]
        T=np.nanmedian(oth,0) if len(oth)>2 else np.zeros_like(R); I=[];W=[];ids=[]
        for m in ms:
            c=cloud(m['mjd']); dr,dd=np.median(c[0]-c0[0]),np.median(c[1]-c0[1]); Z=res(m,R+dr,D+dd); T1=map_coordinates(np.nan_to_num(T),np.mgrid[-HW:HW+1,-HW:HW+1]+np.array([dd*3600/PX,dr*3600*np.cos(np.radians(de0))/PX])[:,None,None]+HW,order=1); F=Z-T1; sg=m['fwhm']/PX/2.355
            sd=1.48*np.nanmedian(abs(F-np.nanmedian(F))); ts=1.48*np.nanmedian(abs(T-np.nanmedian(T))); mk=binary_dilation(gaussian_filter(T1,1.5)>4*ts*.3,iterations=2)|~np.isfinite(F); F=np.where(mk,0,F-np.nanmedian(F)); v=np.where(mk,0,1/sd**2)
            K=4*np.pi*sg**2; psi=gaussian_filter(F*v,sg)*1.0; phi=gaussian_filter(v,sg)/K/1.0; I.append(psi); W.append(phi); ids.append(m['id'])      # psi/sqrt(phi) = S/N
        I=np.array(I); W=np.array(W); s1=I/np.sqrt(np.maximum(W,1e-12)); nm=np.array([1.48*np.median(abs(a[b>.3*b.max()])) for a,b in zip(s1,W)]); s1=np.where(W>.3*W.max((1,2),keepdims=True),s1/nm[:,None,None],0); md=np.median(s1,0); cr=np.array([binary_dilation(q-md>4.5,iterations=2) for q in s1]); I=np.where(cr,0,I); W=np.where(cr,0,W); sn=(I/nm[:,None,None]).sum(0)/np.sqrt(np.maximum((W).sum(0),1e-12)); good=W.sum(0)>.3*np.median(W.sum(0)); sn=np.where(good,sn,0); sn/=1.48*np.median(abs(sn[good])); flux=I.sum(0)/np.maximum(W.sum(0),1e-12)
        ex=(c0[0]-ra0)*np.cos(np.radians(de0))*3600/PX; ey=(c0[1]-de0)*3600/PX; reg=np.zeros(R.shape,bool); reg[np.clip(np.rint(ey+HW).astype(int),0,2*HW),np.clip(np.rint(ex+HW).astype(int),0,2*HW)]=1; reg=binary_dilation(reg,iterations=10)
        pk=(sn==maximum_filter(sn,9))&(sn>4.5); yy,xx=np.where(pk); o=np.argsort(-sn[yy,xx])
        lim=24.4+2.5*np.log10(300)-2.5*np.log10(5*1/np.sqrt(np.median(W.sum(0)[good]))/1.0)
        print(f'night {d} exposures {len(ms)} others {len(oth)} good area {good.mean():.2f} region {reg.sum()*PX**2/3600:.2f} sq arcmin, unmasked {good[reg].mean():.2f}; 5 sigma u {lim:.2f}; peaks>5 in box {(sn[pk]>5).sum()}, in region {(sn[pk&reg]>5).sum()}, expected by area {(sn[pk]>5).sum()*reg.sum()/good.sum():.2f}',flush=True); L=[]
        for a in o:
            y,x=yy[a],xx[a]
            if reg[y,x]: L.append(dict(sn=float(sn[y,x]),ra=float(R[y,x]),dec=float(D[y,x]),dx=float((x-HW)*PX),dy=float((y-HW)*PX),u=float(24.4+2.5*np.log10(300)-2.5*np.log10(flux[y,x])),single=s1[:,y,x].round(1).tolist()))
        for q in L[:8]: print('    S/N %.1f  dx %.1f dy %.1f  RA %.5f Dec %.5f u %.2f singles %s'%(q['sn'],q['dx'],q['dy'],q['ra'],q['dec'],q['u'],q['single']))
        allr[d]=dict(mjd=t0,ra0=ra0,de0=de0,L=L); np.savez_compressed(S+f'cf_{d}.npz',sn=sn.astype('f4'),T=T.astype('f4'),reg=reg,s1=s1.astype('f2'),phi=(W.sum(0)).astype('f4'),fl=flux.astype('f4'))
    json.dump(allr,open(S+'cf2.json','w'))
