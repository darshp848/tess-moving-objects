import sys,json,pickle,numpy as np,time; sys.path.insert(0,'/home/user/tess-moving-objects'); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
sys.path.insert(0,'/home/user/tess-moving-objects/tools/b')
from search import followup as f,orbit,known; import ztf_stack as Z; from concurrent.futures import ThreadPoolExecutor; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u, os
# one cutout per image (65 arcsec half width) at the middle of the TESS region; cached, resumable
h,P=pickle.load(open(S+'j4b.pkl','rb')); C=f.Cloud(P,300,-650,1950,h=8.); R=json.load(open(S+'p4_ztf.json')); H=65; fn=S+'p4_cut.npz'; done=dict(np.load(fn,allow_pickle=True)) if os.path.exists(fn) else {}
R=sorted(R,key=lambda r:-r['maglim']); R=[r for r in R if r['maglim']>20.3][:int(sys.argv[1])]; todo=[r for r in R if r['image'] not in done]; t0=time.time()
def one(r):
    t=r['mjd']+r['exptime']/2/86400; ra,de,_,_=C.middle(t,'ztf')
    try: a,b=Z.load(r,ra,de,H)
    except Exception as e: return r,None
    s=a/np.sqrt(np.maximum(b,1e-12)); g=b>.3*np.median(b[b>0]) if (b>0).any() else b>0
    if g.mean()<.3: return r,None
    n=1.48*np.median(abs(s[g])); 
    if not .6<n<1.6: return r,None
    m=abs(s)>8*n; return r,np.array([np.where(m,0,a/n**2),np.where(m,0,b/n**2)],'f4'),(t,ra,de)
with ThreadPoolExecutor(5) as ex:
    for i,q in enumerate(ex.map(one,todo)):
        done[q[0]['image']]=np.array([0]) if q[1] is None else q[1]
        if q[1] is not None: done['m_'+q[0]['image']]=np.array(q[2])
        if time.time()-t0>float(sys.argv[2]): break
np.savez(fn,**done); print('cutouts',sum(k.startswith('m_') for k in done),'of',len(R),round(time.time()-t0),'s')
