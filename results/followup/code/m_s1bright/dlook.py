"""dlook.py PRED.json IMAGE...: the written one-exposure test on DECam chips. Writes every source that is absent on other nights, on the whole chip, with a flag for the region."""
import sys,json,re; from orb import *; import dec,det; from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
WIN=dict(g=(19.6,21.9),r=(19.2,21.4),i=(19.0,21.2),z=(19.0,21.2),Y=(19.0,21.2)); CAT={}
def cat(c,thr=8.):
    if c not in CAT:
        a,w,h=dec.load(c); fw=float(h.get('FWHM',4.5)); fw=min(max(fw,3.),9.); bad=~np.isfinite(a)|(a==0); a=np.where(bad,np.nan,a); s=det.flat(a); sn,G,n,s=det.smap(a,w,fw,s); CAT[c]=dict(w=w,sn=sn.astype('f4'),P=det.peaks(sn,G,s,w,thr),n=n,fw=fw,bad=bad,shape=a.shape)
    return CAT[c]
def zp(c,ra,de,band):
    """zero point from the DR10 coadd in a 5 arcmin box"""
    k=cat(c); S=[s for s in det.stars(ra,de,band,size=600) if 16.5<s['mag']<20.5 and s['conc']>.6]; P=k['P']; R=np.array([p['ra'] for p in P]); De=np.array([p['dec'] for p in P]); z=[];o=[];m=[]
    for s in S:
        e,n=det.off(R,De,s['ra'],s['dec']); d=np.hypot(e,n); j=d.argmin()
        if d[j]<1: z.append(s['mag']+2.5*np.log10(P[j]['flux'])); o.append((e[j],n[j])); m.append(P[j]['m2'])
    if len(z)<5: return None
    o=np.array(o); return dict(zp=float(np.median(z)),sd=float(1.48*np.median(abs(np.array(z)-np.median(z)))),n=len(z),dE=float(np.median(o[:,0])),dN=float(np.median(o[:,1])),m2=float(np.median(m)),depth5=float(np.median(z)-2.5*np.log10(5*k['n'])))
def zpc(c,r0,d0,b):
    k=cat(c); H,W=k['shape']; x,y=k['w'].all_world2pix(r0,d0,0); ra,de=k['w'].all_pix2world(min(max(float(x),700),W-700),min(max(float(y),700),H-700),0); return zp(c,float(ra),float(de),b)
def seen(c,ra,de):
    k=cat(c); x,y=k['w'].all_world2pix(ra,de,0); x,y=int(round(float(x))),int(round(float(y))); H,W=k['shape']
    if not(8<x<W-9 and 8<y<H-9) or k['bad'][y-4:y+5,x-4:x+5].any(): return None
    return float(k['sn'][y-4:y+5,x-4:x+5].max())
def run(q,nother=4):
    cv=np.array(q['cov']); iv=np.linalg.inv(cv); w_,v=np.linalg.eigh(cv); L=2.4477*w_[1]**.5; r0,d0=q['ra'],q['dec']; im=q['image']; b=q['band']; cd=np.cos(np.radians(d0))
    print(datetime.now(timezone.utc).strftime('%H:%M:%S'),im,b,'MJD %.5f place %.5f %.5f region %.1f x %.1f'%(q['mjd'],r0,d0,2.4477*w_[0]**.5,L),flush=True); mine={}; others={}
    for f in np.linspace(-1,1,max(2,min(7,int(2*L/250)+2))):
        e,n=f*L*v[:,1]; ra,de=r0+e/3600/cd,d0+n/3600
        for c,e_ in dec.exps(ra,de):
            if e_==im: mine[c]=mine.get(c,0)+1
            elif e_[4:10]!=im[4:10] and abs(int(e_[4:6])*365+int(e_[6:8])*30+int(e_[8:10])-(int(im[4:6])*365+int(im[6:8])*30+int(im[8:10])))>=1: others.setdefault(e_,{})[c]=others.get(e_,{}).get(c,0)+1
    if not mine: print('  on no chip of the DR10 list'); return dict(image=im,ncand=0,cands=[],chips=[],q=q)
    # other nights: the exposures that cover the most points
    o=sorted(others,key=lambda e_:-sum(others[e_].values()))[:nother]; oc=[c for e_ in o for c in others[e_]]
    with ThreadPoolExecutor(3) as ex: list(ex.map(dec.load,list(mine)+oc))
    out=[]; area=0; rng=np.random.default_rng(2); T=rng.normal(size=(4000,2)); T=T[(T**2).sum(1)<5.99]; good=0
    for c in mine:
        k=cat(c); z=zpc(c,r0,d0,b); print('  chip',c,'fwhm %.2f arcsec'%(k['fw']*.262),{a_:round(x,3) for a_,x in (z or {}).items()})
        if z is None: continue
        pts=T@np.linalg.cholesky(cv).T; good+=np.mean([seen(c,r0+x/3600/cd,d0+y/3600) is not None for x,y in pts[:400]]); nin=0; nw=0
        for p in k['P']:
            m=z['zp']-2.5*np.log10(p['flux']); 
            if not WIN[b][0]-.0<=m<=WIN[b][1]+1.0: continue
            e,n=det.off(p['ra']-z['dE']/3600/cd,p['dec']-z['dN']/3600,r0,d0); chi=float(np.array([e,n])@iv@np.array([e,n])); r_=p['m2']/z['m2']; 
            if seen(c,p['ra'],p['dec']) is None: continue
            ov=[]
            for q_ in oc:
                s=seen(q_,p['ra'],p['dec'])
                if s is not None: ov.append(round(s,1))
                if s is not None and s>=3.5: break
            nw+=1; nin+=chi<5.99
            if len(ov)>=2 and max(ov)<3.5: out.append(dict(ra=float(p['ra']-z['dE']/3600/cd),dec=float(p['dec']-z['dN']/3600),E=float(e),N=float(n),chi2=chi,sn=p['sn'],mag=float(m),width=float(r_),others=ov,chip=c,inside=bool(chi<5.99),win=bool(m<=WIN[b][1]),wid=bool(.6<r_<1.6),x=p['x'],y=p['y']))
        print('   sources in magnitude range on the chip',nw,'in the region',nin)
    c1=[p for p in out if p['wid'] and p['win']]; print('  region on good pixels: %.0f%%'%(100*good),'; other-night exposures used:',o); print('  absent on other nights, point-like, in window: whole chips',len(c1),'| inside region',sum(p['inside'] for p in c1),'| (also fainter by up to 1 mag or odd width:',len(out),'/',sum(p['inside'] for p in out),')')
    for p in sorted(out,key=lambda p:p['chi2']):
        if p['inside']: print('   IN RA %.5f Dec %.5f E %.1f N %.1f chi2 %.1f S/N %.0f %s %.2f width %.2f others %s %s'%(p['ra'],p['dec'],p['E'],p['N'],p['chi2'],p['sn'],b,p['mag'],p['width'],p['others'],'' if p['wid'] and p['win'] else '(fails width or magnitude)'))
    return dict(image=im,q=q,good=good,chips=list(mine),others=o,cands=out)
if __name__=='__main__':
    J={q['image']:q for q in json.load(open(sys.argv[1]))}
    for im in sys.argv[2:]:
        CAT.clear()
        try: r=run(J[im])
        except Exception as e: print('  FAILED',im,type(e).__name__,str(e)[:200]); continue
        json.dump(r,open(D+f'out/dl_{im}.json','w'),indent=0,default=float)
