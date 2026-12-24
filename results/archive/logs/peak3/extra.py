import sys,json,pickle,numpy as np,requests,io,time,math; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import night,ps1night
P='./'; A=json.load(open('r_ps1.json')); ok={'2010-02-21','2011-03-25','2012-03-14','2012-04-01','2014-05-05'}; V=[]; ex=[]; names=[]
rng=np.random.default_rng(8); sh=[(0,0)]
while len(sh)<1001:
    t,R=rng.uniform(0,2*np.pi),math.sqrt(rng.uniform(8**2,40**2)); sh.append((R*math.cos(t),R*math.sin(t)))
for o in A:
    if not o.get('n_used') or o['night'][:10] in ok: continue
    st,_=pickle.load(open('st_ps1_%s.pkl'%o['night'][:10],'rb')); z=(st['Z']-o['noise_zero'])/o['noise_scale']; n=st['n']; v=[]
    for e,q in sh:
        i,j=int(round(e/.25))+n,int(round(q/.25))+n; v.append(z[j,i] if st['den'][j,i]>.5*st['den'][n,n] else np.nan)
    V.append(v); ex.append(o['expected']); names.append(o['night'][:10])
V=np.array(V); ex=np.array(ex); V=np.where(abs(V)>8,np.nan,V); w=ex[:,None]*np.isfinite(V); S=np.nansum(np.where(np.isfinite(V),V,0)*w,0)/np.sqrt((w**2).sum(0)); print(len(names),'faint nights; sum at the place %.1f, expected %.1f; 1000 shifted: sd %.2f, highest %.1f, above 5: %d'%(S[0],math.sqrt((ex**2).sum()),np.nanstd(S[1:]),np.nanmax(S[1:]),(S[1:]>5).sum()))
json.dump(dict(nights=names,sn=float(S[0]),expected=float(math.sqrt((ex**2).sum())),shifted=1000,shifted_sd=float(np.nanstd(S[1:])),shifted_max=float(np.nanmax(S[1:]))),open('faint_sum.json','w'))
D={}
for n in sorted({e['night'] for e in ps1night.E}):
    e=[x for x in ps1night.E if x['night']==n]; r,d=e[len(e)//2]['ra'],e[len(e)//2]['dec']
    try:
        t=requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv',params=dict(ra=r,dec=d,radius=1.5/3600,pagesize=200,columns='[objID,obsTime,filterID,ra,dec,psfFlux,psfFluxErr,infoFlag]'),timeout=60); L=[x for x in t.text.strip().split('\n')[1:] if x]; D[n]=L; print(n,t.status_code,len(L),L[:8] if t.status_code==200 else t.text[:100],flush=True)
    except Exception as x: print(n,type(x).__name__,flush=True)
json.dump(D,open('ps1det.json','w'))
