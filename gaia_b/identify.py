"""Name the tracks of the survey share: small bodies first, then moons of the giant planets. Tracks that match nothing are only
counted. usage: GAIA_WORK=work identify.py ACODE work trackdir S out.json [min visits]"""
import sys,os,glob,json,pickle,importlib.util,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import link as B
from tracklets import frame
from both import ok
from kcat import Known
from scan import ecl
from moons import Moons
A,W,TR,S,OUT=sys.argv[1:6];sys.path.append(A)
os.environ['NUMBA_CACHE_DIR']=''
sp=importlib.util.spec_from_file_location('alink',A+'/link.py')
import geom as M
K=Known(S+'/dl/kcat.npz')
g={k:np.memmap(f'{W}/idx/{k}.bin',t,'r') for k,t in(('tid',np.int64),('ra',np.float32),('dec',np.float32),('g',np.int16))};off=np.load(f'{W}/idx/off.npy');cache={}
def rows(t):
    o=[]
    for x in t:
        r=((int(x)>>17)*204800)//21600000000000
        for rr in (r,r-1,r+1):
            a,b=off[rr],off[rr+1]
            if a==b: continue
            if rr not in cache:
                if len(cache)>400: cache.clear()
                v=np.array(g['tid'][a:b]);q=np.argsort(v);cache[rr]=(v[q],q)
            v,q=cache[rr];i=np.searchsorted(v,x)
            if i<len(v) and v[i]==x: o.append(a+q[i]);break
        else: o.append(-1)
    return np.array(o)
T=[]
for f in sorted(glob.glob(TR+'/tracks_*.npz')):
    z=np.load(f)
    for i in range(len(z['n'])):
        t=z['tid'][i];T.append((int(z['n'][i]),float(z['chi'][i]/max(2*z['n'][i]-6,1)),float(z['s'][i]),t[t>0]))
T.sort(key=lambda a:-a[0]);used=set();res=[]
for n,c,s,t in T:
    q=set(t.tolist())
    if len(q&used)>=.5*len(q): continue
    used|=q;res.append((n,c,s,t))
print('tracks',len(T),'after merging',len(res))
MV=int(sys.argv[6]) if len(sys.argv)>6 else 5;Mo=Moons(S+'/dl/moons.npz');kn=[];mo=[];un=[]
for n,c,s,t in res:
    if n<8 or c>=1.8: continue
    r=rows(t);r=r[r>=0];jd=M.tid_time(g['tid'][r])+M.T0;q=np.sort(jd);v=1+int((np.diff(q)>.6).sum())
    if v<MV or np.ptp(q)<60: continue
    ra,dec=g['ra'][r].astype(float),g['dec'][r].astype(float);U,_=frame(dict(ra=ra,dec=dec,obs=np.zeros((len(ra),3))));Ro=np.ascontiguousarray((M._E@M.gaia_pos(jd-M.T0).T).T);k=np.argsort(jd)[np.linspace(0,len(jd)-1,min(6,len(jd))).astype(int)]
    nm,o,i=K.match(jd[k],np.ascontiguousarray(U[k]),Ro[k]);G=round(float(21-np.median(g['g'][r])/64),2)
    if o<30: kn.append((str(nm),v,n,G,round(o,2),i));continue
    m,o2=Mo.match(jd[k],U[k],Ro[k])
    if o2<3: mo.append((m,v,n,G,round(o2,2)));continue
    j=len(jd)//2;un.append((v,n,round(c,2),round(s,1),round(o),str(m)+' '+str(round(o2)) if o2<600 else '',t.tolist()))
R=lambda i,j:float(np.linalg.norm(K.tab[i,j,:3]));far=[(a[0],round(R(a[5],K.tab.shape[1]//2),1))+a[1:5] for a in kn if R(a[5],K.tab.shape[1]//2)>6.2]
print('pass visits, detections, chi2, arc:',len(kn)+len(mo)+len(un),'| small bodies',len(set(a[0] for a in kn)),'in',len(kn),'tracks | moons',mo);print('not matched (counts only): number',len(un));print('  nearest small body, arcsec, sorted:',sorted(a[4] for a in un));print('  near a moon:',[a[5] for a in un if a[5]]);print('beyond 6.2 au in 2017 (name, r, visits, detections, G, offset):');[print('  ',a) for a in sorted(far,key=lambda a:a[1])]
json.dump(dict(known=[a[:5] for a in kn],moons=mo,unmatched=un),open(OUT,'w'),default=float)
