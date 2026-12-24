"""look.py CLOUD IMAGE [half size deg]: the written test on one SkyMapper image. Prints the predicted place first."""
import sys,json,requests,io; from orb import *; import det,smcut; from fit2 import region; from astropy.io.votable import parse_single_table; from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
def imgs(ra,de,band):
    q=requests.get('https://api.skymapper.nci.org.au/public/siap/dr4/query',params=dict(POS=f'{ra:.5f},{de:.5f}',SIZE='0.01',FORMAT='image/fits',INTERSECT='CENTER',BAND=band,RESPONSEFORMAT='VOTABLE'),timeout=(10,120),headers={'User-Agent':'python-requests'}); t=parse_single_table(io.BytesIO(q.content)).to_table(); return [{k:str(z[k]) for k in t.colnames} for z in t if str(z['band'])==band and str(z['image_type'])=='main']
def look(cl,im,size=.1,reg=None,nshift=80,verbose=True,thr=5.):
    z=[q for q in json.load(open(D+'out/sm_all.json')) if q['unique_image_id']==im][0]; mj=float(z['mjd_obs'])+float(z['exptime'])/172800; b=z['band']
    if reg is None:
        X=np.load(D+f'out/{cl}.npz')['X']; r0,d0,sd,pa,cv=region(X,mj,'skymapper'); cv=cv*2.25+np.eye(2)
    else: r0,d0,cv=reg
    w_=np.linalg.eigvalsh(cv); print(datetime.now(timezone.utc).strftime('%H:%M:%S'),im,b,'MJD %.5f'%mj,'orbit',cl,'place %.5f %.5f'%(r0,d0),'95%% region %.1f x %.1f arcsec'%tuple(2.4477*np.sqrt(w_)),flush=True); iv=np.linalg.inv(cv)
    a,w,h=smcut.get(im,r0,d0,size); C=det.calib(a,w,r0,d0,b,size=min(int(size*3600/.5)+40,1000)); print('  cutout',a.shape,{k:round(v,3) for k,v in C.items()})
    sn,G,n,s=det.smap(a,w,C['fwhm']); P=det.peaks(sn,G,s,w,thr)
    O=[q for q in imgs(r0,d0,b) if abs(float(q['mjd_obs'])-mj)>.5]; O=sorted(O,key=lambda q:abs(float(q['mjd_obs'])-mj)); oth=[]
    def one(q):
        try: a2,w2,_=smcut.get(q['unique_image_id'],r0,d0,size); return q['unique_image_id'],det.smap(a2,w2,C['fwhm'])[0],w2
        except Exception as e: return None
    with ThreadPoolExecutor(3) as ex: oth=[o for o in ex.map(one,O[:14]) if o]
    cs=min(int(size*3600/.5)+40,1000); ca,cw,cb=det.coadd(r0,d0,cs); st=[]
    for bb in ('r','i'):
        m=ca[(cb or 'griz').index(bb)].astype(float)
        if m.any(): sn2,G2,n2,s2=det.smap(m,cw,3.); st+=[(p['ra'],p['dec'],22.5-2.5*np.log10(p['flux'])) for p in det.peaks(sn2,G2,s2,cw,5.) if p['flux']>0]
    st=np.array(st); T=[]
    for p in P:
        p['ra']-=C['dE']/3600/np.cos(np.radians(d0)); p['dec']-=C['dN']/3600; p['E'],p['N']=[float(v) for v in det.off(p['ra'],p['dec'],r0,d0)]; p['mag']=C['zp']-2.5*np.log10(p['flux']); v=[]
        for i_,m,w2 in oth:
            x,y=w2.all_world2pix(p['ra'],p['dec'],0); x,y=int(round(float(x))),int(round(float(y)))
            if 2<x<m.shape[1]-3 and 2<y<m.shape[0]-3: v.append(float(m[y-2:y+3,x-2:x+3].max()))
        e,n_=det.off(st[:,0],st[:,1],p['ra'],p['dec']); dd=np.hypot(e,n_); near=[round(float(x),1) for x in st[(dd<1.5),2]]; p['oth']=[round(x,1) for x in v]; p['coadd']=near
        p['width']=p['m2']/C['m2']; p['ok']=bool(v and max(v)<3.5 and not any(x<22 for x in near)); 
    chi=lambda e,n_:iv[0,0]*e*e+2*iv[0,1]*e*n_+iv[1,1]*n_*n_
    ins=[p for p in P if chi(p['E'],p['N'])<5.99]; good=[p for p in ins if p['ok']]
    print('  other nights',len(oth),'peaks S/N>=%g in the cutout:'%thr,len(P),'not in other nights or coadd:',sum(p['ok'] for p in P),'| inside region: all',len(ins),'passing',len(good))
    for p in sorted(ins,key=lambda p:-p['sn'])[:8]: print('   inside: RA %.5f Dec %.5f E %.2f N %.2f S/N %.1f mag %.2f width %.2f ok %s others %s coadd %s'%(p['ra'],p['dec'],p['E'],p['N'],p['sn'],p['mag'],p['width'],p['ok'],p['oth'],p['coadd']))
    rng=np.random.default_rng(1); hw=size*1800-2.4477*np.sqrt(w_[1])-5; c=0; N=0; far=2*2.4477*np.sqrt(w_)
    for _ in range(20000):
        o=rng.uniform(-hw,hw,2) if hw>5 else rng.uniform(-60,60,2)
        if chi(*o)<4*5.99: continue
        N+=1; c+=any(p['ok'] and chi(p['E']-o[0],p['N']-o[1])<5.99 for p in P)
        if N>=nshift: break
    print('  shifted regions passing: %d of %d'%(c,N)); x,y=w.all_world2pix(r0,d0,0); x,y=int(x),int(y); print('  best S/N in the region at any level: %.1f'%max([float(sn[j,i]) for j in range(max(0,y-60),min(sn.shape[0],y+61)) for i in range(max(0,x-60),min(sn.shape[1],x+61)) if chi(*[float(v) for v in det.off(*[float(q) for q in w.all_pix2world(i,j,0)],r0,d0)])<5.99] or [np.nan]) if w_[1]<400 else '')
    return dict(image=im,mjd=mj,band=b,place=(float(r0),float(d0)),cal=C,good=good,inside=ins,other=[p for p in P if p['ok'] and p not in ins],shift=[c,N],nother=len(oth))
if __name__=='__main__':
    for im in sys.argv[3:]: q=look(sys.argv[1],im,float(sys.argv[2])); json.dump(q,open(D+f'out/look_{im}.json','w'),indent=0,default=float)
