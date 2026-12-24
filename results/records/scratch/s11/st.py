from env import *
from search import followup as f
import warnings,requests,time; warnings.filterwarnings('ignore')
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
cache=SC/'ccd'; ALL={}
def snr(ch):
    if ch in ALL: return ALL[ch]
    try:
        a,w=f.ccd_image(ch,'ls-dr10',cache); a=np.array(a,float); bad=~np.isfinite(a)|(a==0); a=np.where(bad,0,a-np.median(a[~bad])); G=gaussian_filter(a,1.7); sd=1.48*np.median(np.abs(G[~bad]-np.median(G[~bad]))); s=(G/sd).astype('f4'); s[gaussian_filter(bad.astype('f4'),2)>.05]=np.nan; ALL[ch]=(s,w)
    except Exception as e: ALL[ch]=None
    return ALL[ch]
for ref in ('190227_092325','190215_074213','190715_015718','190715_015919','190814_002000'):
    J=json.load(open(SC/f'dg_{ref}.json')); D_=J['det']; ra=np.array([d['ra'] for d in D_]); de=np.array([d['dec'] for d in D_]); c=np.cos(np.radians(J['de0']))
    tr=[]; 
    from astropy.table import Table; import io
    def box(q):
        for _ in range(5):
            try: return Table.read(io.BytesIO(requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=q[0],rahi=q[0]+.1,declo=q[1],dechi=q[1]+.1),timeout=(15,120)).content))
            except Exception as e: err=str(e)[:60]; time.sleep(3)
        print('catalog box failed',q,err); return []
    B=[(lo,d_) for lo in np.arange(ra.min()-.003,ra.max()+.003,.1) for d_ in np.arange(de.min()-.003,de.max()+.003,.1)]
    with ThreadPoolExecutor(4) as p:
        for T_ in p.map(box,B):
            if len(T_): tr+=[(a,b_,f_,'') for a,b_,f_ in zip(T_['ra'],T_['dec'],T_['flux_'+J['filt']])]
    tr_=np.array([(a,b,x) for a,b,x,_ in tr],float) if tr else np.zeros((0,3)); print(ref,'catalog rows',len(tr_),end=' ')
    if len(tr_):
        dd,ii=cKDTree(np.c_[(tr_[:,0]-J['ra0'])*c,tr_[:,1]]).query(np.c_[(ra-J['ra0'])*c,de]); dd*=3600; fl=tr_[ii,2]; sn=np.array([d['sn'] for d in D_]); g=(dd<.4)&(fl>5)&(fl<60); k=np.median(fl[g]/sn[g]) if g.sum()>5 else np.nan; print('flux per S/N',k,'n',g.sum(),end=' ')
        for d,a,b in zip(D_,dd,fl): d['cat_sep']=float(a); d['cat_flux']=float(b); d['mag']=float(22.5-2.5*np.log10(max(k*d['sn'],1e-9)))
    # other nights
    n_ok=np.zeros(len(D_),int); mx=np.full(len(D_),-9.); used=0
    from collections import OrderedDict
    order=list(OrderedDict.fromkeys(x[0] for x in sorted(J['near'],key=lambda x:x[1])))[:40]
    keep={c_ for r_ in ('190227_092325','190215_074213','190715_015718','190715_015919','190814_002000') for c_ in json.load(open(SC/f'dg_{r_}.json'))['chips']}
    def fetch(ch):
        try: f.ccd_image(ch,'ls-dr10',cache)
        except Exception: pass
    ex=ThreadPoolExecutor(3); fu={c_:ex.submit(fetch,c_) for c_ in order[:22]}
    for ch in order[:22]:
        fu[ch].result(); 
        if (n_ok>=4).mean()>.98: break
        q=snr(ch)
        if ch not in keep: (cache/f'{ch}.fits').unlink(missing_ok=True)
        if q is None: continue
        s,w=q; x,y=w.all_world2pix(ra,de,0); hit=np.zeros(len(D_),bool); H,W=s.shape; ok=(x>3)&(x<W-4)&(y>3)&(y<H-4)
        if (ok&(n_ok<4)).sum()<3: ALL.pop(ch); continue
        used+=1; ix,iy=np.rint(x[ok]).astype(int),np.rint(y[ok]).astype(int); v=np.nanmax([s[iy+j,ix+i] for i in (-3,-2,-1,0,1,2,3) for j in (-3,-2,-1,0,1,2,3) if i*i+j*j<=10],0); good=np.isfinite(v); idx=np.where(ok)[0][good]; n_ok[idx]+=1; mx[idx]=np.maximum(mx[idx],v[good]); ALL.pop(ch)
    ex.shutdown(cancel_futures=True)
    for d,a,b in zip(D_,n_ok,mx): d['n_other']=int(a); d['max_other']=float(b)
    json.dump(J,open(SC/f'dg_{ref}.json','w')); s=[d for d in D_ if d['n_other']>=2 and d['max_other']<3.5]; print('other images used',used,'det',len(D_),'not on other nights',len(s),'covered>=2',np.mean(n_ok>=2),flush=True)
    for d in sorted(s,key=lambda d:-d['sn'])[:14]: print('   ',{k:(round(v,4) if isinstance(v,float) else v) for k,v in d.items()},flush=True)
