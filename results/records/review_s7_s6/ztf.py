"""Reviewer's ZTF stack. python ztf.py NAME STATEFILE mjd0 mjd1 step_days TAG  (lists, downloads, measures)"""
import numpy as np, sys, os, io, json, time, csv, requests, warnings
sys.path.insert(0,'/home/user/review7'); import orb
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
name,sf,m0,m1,step,tag=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
S=np.load(sf); t0,s=S[0],S[1:]; UA={'User-Agent':'research-script/1.0'}; D='ztf/%s_%s/'%(name,tag); os.makedirs(D,exist_ok=True)
def place(mjd):
    mjd=np.atleast_1d(mjd); jd,ob=orb.obs_pos(mjd,'I41'); P=orb.Prop(s,t0,jd.min()-2,jd.max()+2); return orb.radec(P,jd,ob)[:2]
def get(url,params=None,timeout=90):
    for k in range(3):
        try:
            r=requests.get(url,params=params,headers=UA,timeout=(10,timeout))
            if r.status_code==200: return r
            if r.status_code in(400,404): return None
        except Exception: pass
        time.sleep(2+4*k)
    return None
lf=D+'list.json'
if not os.path.exists(lf):
    q=np.arange(m0,m1+step,step); ra,de=place(q); rows={}
    BOX=float(os.environ.get('ZBOX','0'))
    def one(i):
        p=dict(POS='%.5f,%.5f'%(ra[i],de[i]),ct='csv')
        if BOX>0: p.update(SIZE='%.2f'%BOX,INTERSECT='OVERLAPS',WHERE='obsjd>%.2f AND obsjd<%.2f'%(q[i]-step/2+2400000.5-0.01,q[i]+step/2+2400000.5+0.01))
        r=get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',p,timeout=240); return (i,r.text if r is not None else None)
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,range(len(q))))
    bad=0; cand=[]
    for i,t in R:
        if t is None: bad+=1; continue
        for r in csv.DictReader(io.StringIO(t)):
            try: mj=float(r['obsjd'])-2400000.5
            except Exception: continue
            if abs(mj-q[i])<=step/2+0.01 and m0<=mj<=m1: cand.append(r)
    if BOX>0 and cand:
        mjc=np.array([float(r['obsjd'])-2400000.5 for r in cand]); pa,pd=place(mjc)
        for r,a_,d_ in zip(cand,pa,pd):
            try:
                xs=np.array([float(r['ra%d'%k]) for k in (1,2,3,4)]); ys=np.array([float(r['dec%d'%k]) for k in (1,2,3,4)]); cx=(xs-a_)*np.cos(np.radians(d_)); cy=ys-d_
                cr=[cx[k]*cy[(k+1)%4]-cx[(k+1)%4]*cy[k] for k in range(4)]
                if all(c>0 for c in cr) or all(c<0 for c in cr): rows[r['filefracday']+'_'+r['ccdid']+'_'+r['qid']]={k:r[k] for k in ('obsjd','filefracday','field','ccdid','qid','filtercode','maglimit','seeing','exptime','magzp','infobits') if k in r}
            except Exception: pass
    else:
        for r in cand: rows[r['filefracday']+'_'+r['ccdid']+'_'+r['qid']]={k:r[k] for k in ('obsjd','filefracday','field','ccdid','qid','filtercode','maglimit','seeing','exptime','magzp','infobits') if k in r}
    L=sorted(rows.values(),key=lambda r:float(r['obsjd'])); json.dump(dict(rows=L,queries=len(q),noanswer=bad),open(lf,'w')); print('listed',len(L),'queries',len(q),'no answer',bad,flush=True)
J=json.load(open(lf)); L=[r for r in J['rows'] if float(r['maglimit'] or 0)>=19.5 and r['filtercode'] in('zg','zr','zi')]
ZM=int(os.environ.get('ZMAX','0'))
if ZM and len(L)>ZM: L=sorted(sorted(L,key=lambda r:-float(r['maglimit']))[:ZM],key=lambda r:float(r['obsjd']))
mj=np.array([float(r['obsjd'])-2400000.5+float(r['exptime'])/172800 for r in L]); print('kept',len(L),'listed',len(J['rows']),'depth 19.5 or deeper',len(L),flush=True)
if len(L)==0: sys.exit()
ra,de=place(mj); rb,db=place(mj-1.0); ra2,de2=place(mj+1.0)
def dl(i):
    r=L[i]; f=D+'%s_c%02d_q%s.fits'%(r['filefracday'],int(r['ccdid']),r['qid'])
    if os.path.exists(f): return f
    if os.path.exists(f+'.none'): return None
    ff=r['filefracday']; u='https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/ztf_%s_%06d_%s_c%02d_o_q%s_scimrefdiffimg.fits.fz'%(ff[:4],ff[4:8],ff[8:],ff,int(r['field']),r['filtercode'],int(r['ccdid']),r['qid'])
    g=get(u,dict(center='%.6f,%.6f'%(ra[i],de[i]),size='240arcsec',gzip='false'))
    if g is None or len(g.content)<5000: open(f+'.none','w').write(''); return None
    open(f,'wb').write(g.content); return f
with ThreadPoolExecutor(4) as ex: F=list(ex.map(dl,range(len(L))))
print('cutouts',sum(f is not None for f in F),'of',len(L),flush=True)
H=110; maps=[];W=[];meta=[]; pre=[];post=[]; drop=dict(nofile=0,partial=0,noise=0)
for i,f in enumerate(F):
    if f is None: drop['nofile']+=1; continue
    try:
        h=fits.open(f); hd=[x for x in h if x.data is not None][0]; a=np.array(hd.data,float); w=WCS(hd.header)
    except Exception: drop['nofile']+=1; continue
    x,y=map(float,w.all_world2pix(ra[i],de[i],0)); xi,yi=int(round(x)),int(round(y))
    if not(H<=xi<a.shape[1]-H and H<=yi<a.shape[0]-H): drop['partial']+=1; continue
    c=a[yi-H:yi+H+1,xi-H:xi+H+1]; bad=~np.isfinite(c)
    if bad.mean()>0.2 or bad[H-7:H+8,H-7:H+8].any(): drop['partial']+=1; continue
    see=float(L[i]['seeing'] or 2.2); sg=max(see,1.2)/2.355/1.012; c=np.where(bad,0,c-np.median(c[~bad])); G=gaussian_filter(c,sg); sd=1.4826*np.median(np.abs(G[~bad]-np.median(G[~bad])))
    zp=float(hd.header.get('MAGZP') or L[i].get('magzp') or 0)
    if zp<20 or sd<=0: drop['noise']+=1; continue
    sc=10**(-0.4*(zp-25))*4*np.pi*sg**2; flux=G*sc; err=sd*sc; lim=25-2.5*np.log10(5*err)
    if abs(lim-float(L[i]['maglimit']))>1.2: drop['noise']+=1; continue
    # residues of bright stars: mask places above 7 sigma, grown by 3 px (does not know the target)
    from scipy.ndimage import binary_dilation
    mk=binary_dilation(np.abs(G/sd)>7,iterations=3)|bad; flux=np.where(mk,np.nan,flux)
    maps.append(flux); W.append(1/err**2); meta.append(dict(L[i],mjd=float(mj[i]),err=float(err),sn_centre=float(flux[H,H]/err) if np.isfinite(flux[H,H]) else None))
    def off(r2,d2):
        xx,yy=map(float,w.all_world2pix(r2,d2,0)); xx,yy=int(round(xx))-(xi-H),int(round(yy))-(yi-H)
        if 3<=xx<G.shape[1]-3 and 3<=yy<G.shape[0]-3:
            v=(G*sc)[yy,xx]; return v if (not bad[yy,xx]) and abs(v/err)<7 else np.nan
        return np.nan
    pre.append(off(rb[i],db[i])); post.append(off(ra2[i],de2[i]))
maps=np.array(maps); W=np.array(W); pre=np.array(pre); post=np.array(post); print('used',len(maps),'dropped',drop,flush=True)
def stack(sel):
    w=W[sel].copy(); 
    for _ in range(20):
        cap=0.05*w.sum(); 
        if (w<=cap*1.0001).all(): break
        w=np.minimum(w,cap)
    m=maps[sel]; ok=np.isfinite(m); num=np.nansum(m*w[:,None,None],0); den=(ok*w[:,None,None]).sum(0); var=(ok*(w**2/W[sel])[:,None,None]).sum(0)
    return num/np.sqrt(var),num/den,w
def report(lbl,sel):
    if sel.sum()<5: print(lbl,'fewer than 5 images'); return None
    snm,fl,w=stack(sel); yy,xx=np.indices(snm.shape); r=np.hypot(xx-H,yy-H); ctl=snm[(r>=15)&(r<=100)&np.isfinite(snm)]
    pk=np.unravel_index(np.nanargmax(np.where(r<=5,snm,-9)),snm.shape); 
    def side(v):
        ok=np.isfinite(v[sel]); ww=w[ok]; vv=v[sel][ok]; return float((vv*ww).sum()/np.sqrt((ww**2/W[sel][ok]).sum())) if ok.sum()>3 else None
    filt=np.array([m_['filtercode'] for m_ in meta])[sel]; mags={}
    for fc in ('zg','zr','zi'):
        k=np.where(sel)[0][filt==fc]
        if len(k)>3:
            v=maps[k,H,H]; ok=np.isfinite(v); fm=(v[ok]*W[k][ok]).sum()/W[k][ok].sum(); mags[fc]=(int(ok.sum()),round(float(25-2.5*np.log10(fm)),2) if fm>0 else None,round(float(fm*np.sqrt(W[k][ok].sum())),1))
    pos=np.mean(maps[sel][:,H,H][np.isfinite(maps[sel][:,H,H])]>0)
    res=dict(label=lbl,images=int(sel.sum()),nights=int(len(set(int(m_['mjd']) for m_,q in zip(meta,sel) if q))),sn_exact=float(snm[H,H]),peak_within5=float(snm[pk]),peak_offset_arcsec=float(r[pk]*1.012),controls=int(len(ctl)),control_max=float(ctl.max()),control_rms=float(ctl.std()),controls_above=int((ctl>=snm[H,H]).sum()),day_before=side(pre),day_after=side(post),mags=mags,share_positive=float(pos),best_single=float(np.nanmax([m_['sn_centre'] or -9 for m_,q in zip(meta,sel) if q])))
    print(json.dumps({k:(round(v,2) if isinstance(v,float) else v) for k,v in res.items()}),flush=True); return res,snm
out=[]; allsel=np.ones(len(maps),bool); r=report('all',allsel)
if r: out.append(r[0]); np.save(D+'stackmap.npy',r[1])
mjm=np.array([m_['mjd'] for m_ in meta]); seas=np.floor((mjm-58300)/365.25).astype(int)
for sn_ in np.unique(seas):
    r=report('season %d-%02d'%(2018+sn_,(19+sn_)%100),seas==sn_)
    if r: out.append(r[0])
json.dump(dict(results=out,drop=drop,meta=meta),open('%s_ztf_%s.json'%(name,tag),'w'))
