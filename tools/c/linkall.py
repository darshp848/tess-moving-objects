"""Link all saved peaks (z >= 6.5 after cuts) between fields of different sectors; reversed peaks turned round give the chance rate.
linkall.py OUT.json NAME [NAME ...]  (results of any part, small data in data/small)"""
import sys,json,itertools,glob,time,re,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c']
import link,ephem;from from_peak import Small,convert;from search import geom,cuts
L='/home/user/work/lead/data/small/';R='/home/user/tess-moving-objects/results/part-c/'
from link import model,PT,PP,MASS
def peaks(n,m,d):
    F=Small(L+n,m);r=json.load(open(R+n+('' if m=='fast' else '_slow')+'.json'));o=[]
    for h in r['peaks'][d]:
        if h['z']<6.5 or not cuts.good(h,mode=m) or not(0<h['x']<2048 and 0<h['y']<2048 or h['z']>7): continue
        T=geom.Tile(F.w,h['tx']+128,h['ty']+128,F.t,F.obs,F.tref);q=T.path(h['delta'],h['va'],h['vb'])+[h['x'],h['y']]
        t=convert(F,dict(h,ends=q[[0,-1]].tolist()));t['known']=[k['name'] for k in (h.get('known') or [])];t['mode']=m;o.append(t)
    return o
def cand(A,B):
    """pairs whose place agrees within 3 deg and rate within 25% for some starting orbit"""
    out=[];tb=np.array([(b['line']['start']+b['line']['stop'])/2 for b in B]);ub=np.array([link.unit(b['line']['ra'],b['line']['dec']) for b in B]);rb=np.array([[b['line']['rate_ra'],b['line']['rate_dec']] for b in B])
    t=float(tb.mean());ts=np.array([t-5,t,t+5]);ob=ephem.tess(ts)
    for i,a in enumerate(A):
        D=link.Data([a]);U=[]
        for p in link.starts(D):
            if link.elements(D,p)['e']<1.1: U.append(model(p,D.F,D.o0,D.t0,ts,ob,PT[0],PP,MASS))
        if not U: continue
        U=np.array(U);sep=np.degrees(np.arccos(np.clip(U[:,1]@ub.T,-1,1)))
        for j in np.where(sep.min(0)<3)[0]:
            f=link.frame_at(B[j]['line']['ra'],B[j]['line']['dec']);k=sep[:,j]<4;v=(U[k,2]-U[k,0])@f[:2].T*link.AS/10
            if (np.hypot(*(v-rb[j]).T)<.25*np.hypot(*rb[j])+5).any(): out.append((i,j))
    return out
if __name__=='__main__':
    N=sys.argv[2:];t0=time.time();res=dict(forward=[],chance=[],pairs=dict(forward=0,chance=0),tested=dict(forward=0,chance=0))
    P={(n,m,d):peaks(n,m,d) for n in N for m in('fast','slow') for d in('fwd','rev')}
    for a,b in itertools.combinations(sorted(N),2):
        if a[:5]==b[:5]: continue
        for d,k in(('fwd','forward'),('rev','chance')):
            A=P[a,'fast',d]+P[a,'slow',d];B=P[b,'fast',d]+P[b,'slow',d]
            if d=='fwd': A=[x for x in A if not x['known']];B=[x for x in B if not x['known']]
            res['pairs'][k]+=len(A)*len(B)
            if not A or not B: continue
            for i,j in cand(A,B):
                res['tested'][k]+=1;f=link.fit([A[i],B[j]])
                if link.verdict(f)=='LINK':
                    q=dict(p1=A[i]['id'],p2=B[j]['id'],za=A[i]['z'],zb=B[j]['z'],mode=A[i]['mode']+'/'+B[j]['mode'],**{x:round(f[x],3) for x in('chi2','prob','r','a','e','i')});res[k].append(q);print(k,q,flush=True)
        print(a,b,'done',round(time.time()-t0),'s',res['pairs'],res['tested'],flush=True)
        json.dump(res,open(sys.argv[1],'w'),indent=1)
