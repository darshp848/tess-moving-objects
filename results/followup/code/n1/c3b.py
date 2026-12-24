"""Rule C3 (b): BASS and MzLS exposures of the Legacy Surveys at the places of n1_orbit4. c3b.py WORK LIST.json"""
import re; from tie import *; from search import followup as f; from collections import OrderedDict
W=sys.argv[1]; of=R+'n1_orbit4.json'; x,c,ep=load(of); L=json.load(open(sys.argv[2]))[0]; refs_=OrderedDict((r['ref'],r) for r in L); EXPM=dict(r=22.2,g=22.8,z=21.9); out=[]
for ref,q in refs_.items():
    try:
        r,d=sky(x[None],ep,[q['mjd']+q.get('exp',120)/2/86400],'kpno',8.); ra,de=float(r[0,0]),float(d[0,0]); near=[v for v in f.legacy_at(ra,de,'ls-dr9-north') if v[1]==ref]
        if not near: continue
        name=near[0][0]; A,w=f.ccd_image(name,'ls-dr9-north',W+'/ccd'); A=A.astype(float); fh=fits.open(f'{W}/ccd/{name}.fits'); h=fh[-1].header; px,py=map(float,w.all_world2pix(ra,de,0)); H=700; y0,x0=max(0,int(py)-H),max(0,int(px)-H); s=A[y0:int(py)+H,x0:int(px)+H]+1000.; s[A[y0:int(py)+H,x0:int(px)+H]==0]=np.nan; w2=w.deepcopy(); w2.wcs.crpix-=[x0,y0]; cat=refs(ra,de,260,'ls-dr9-north',W,21.5); s=np.where(np.isfinite(s),s,0.); t=tie(s,w2,cat,span=40)
        if t is None: out.append(dict(ref=ref,ccd=name,note='no tie',place=[ra,de])); print(out[-1],flush=True); continue
        SN,F,nz,D,ok=smap(s,w2,t['sig']); pix=float(np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600)
        band=str(h.get('FILTER') or '?').strip()[:1].lower()
        X,Y=t['f'](*w2.all_world2pix(ra,de,0)); X,Y=float(X),float(Y); yy,xx=np.indices(SN.shape); g=((xx-X)**2+(yy-Y)**2<=(1/pix)**2)&ok
        if not g.any(): out.append(dict(ref=ref,ccd=name,note='masked or edge')); print(out[-1],flush=True); continue
        k=np.unravel_index(np.where(g,SN,-9).argmax(),SN.shape)
        pf=lambda l,m_,h_:.5*(l-h_)/(l-2*m_+h_); ky,kx=k[0]+pf(SN[k[0]-1,k[1]],SN[k],SN[k[0]+1,k[1]]),k[1]+pf(SN[k[0],k[1]-1],SN[k],SN[k[0],k[1]+1]); hx,hy=w2.all_world2pix(ra,de,0); mr,md=[float(v) for v in w2.all_pix2world(kx-(X-hx),ky-(Y-hy),0)]; oE,oN=off(mr,md,ra,de)
        C=lsraw(ra,de,260,'ls-dr9-north',W); mags={}; ce,cn=off(C['ra'],C['dec'],ra,de); sep=np.hypot(ce,cn)
        # zero point for each band from the catalogue; the band with the least scatter is the band of the image
        st=[]; gx,gy=t['f'](*w2.all_world2pix(C['ra'],C['dec'],0)); 
        for b in 'grz':
            m=22.5-2.5*np.log10(np.maximum(C['flux_'+b],1e-3)); u_=np.array([str(v).strip()=='PSF' for v in C['type']])&(m>16.5)&(m<20.5)&(gx>30)&(gx<s.shape[1]-30)&(gy>30)&(gy<s.shape[0]-30); fl=F[np.rint(gy[u_]).astype(int),np.rint(gx[u_]).astype(int)]; z=m[u_][fl>0]+2.5*np.log10(fl[fl>0]); mags[b]=(1.48*np.median(abs(z-np.median(z))) if len(z)>4 else 9,float(np.median(z)) if len(z) else np.nan)
        b=band if band in 'grz' else min(mags,key=lambda v:mags[v][0]); zp=mags[b][1]; dep=float(zp-2.5*np.log10(5*nz)); rng=np.random.default_rng(13); sh=[]
        for _ in range(50): a=rng.uniform(0,2*np.pi); v=rng.uniform(15,60)/pix; sh.append(np.where((xx-X-v*np.cos(a))**2+(yy-Y-v*np.sin(a))**2<=(1/pix)**2,SN,-9).max())
        o=dict(ref=ref,ccd=name,band=b,utc=Time(q['mjd'],format='mjd').iso[:19],place=[round(ra,5),round(de,5)],sn=round(float(SN[k]),2),mjd=q['mjd']+q.get('exp',120)/2/86400,ra=round(mr,6),dec=round(md,6),dE=round(float(oE),2),dN=round(float(oN),2),mag=round(float(zp-2.5*np.log10(max(F[k],1e-9))),2),depth5=round(dep,2),counts=bool(dep>=EXPM[b]+.3),nearest_cat=round(float(sep.min()),1),ties=t['n'],shifted_ge5=int(sum(v>=5 for v in sh))); out.append(o); print(o,flush=True)
        os.makedirs(W+'/st',exist_ok=True); np.savez(f'{W}/st/{ref}.npz',d=D[max(0,int(Y)-40):int(Y)+41,max(0,int(X)-40):int(X)+41],pix=pix)
    except Exception as e: out.append(dict(ref=ref,note=f'{type(e).__name__} {str(e)[:80]}')); print(out[-1],flush=True)
json.dump(out,open(W+'/c3b.json','w'),indent=1)
