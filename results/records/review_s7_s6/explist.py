import numpy as np, sys, re, os, json, time, requests
sys.path.insert(0,'/home/user/review7'); import orb
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
name=sys.argv[1]; S=np.load(name+'_state.npy'); t0,s=S[0],S[1:]
V='https://www.legacysurvey.org/viewer/'; UA={'User-Agent':'research-script/1.0'}
mj=np.arange(56200,60700,15.); extra=[float(x) for x in sys.argv[2:]]; mj=np.r_[mj,extra]
jd,ob=orb.obs_pos(mj,'W84'); P=orb.Prop(s,t0,jd.min(),jd.max()); ra,de,_=orb.radec(P,jd,ob)
def q(a):
    i,layer=a; f='lst/%s_%s_%d.txt'%(name,layer,i)
    if os.path.exists(f): return open(f).read()
    for k in range(3):
        try:
            r=requests.get(V+'exposures/',params=dict(ra='%.5f'%ra[i],dec='%.5f'%de[i],layer=layer),headers=UA,timeout=60)
            if r.status_code==200: open(f,'w').write(r.text); return r.text
            if r.status_code==500: open(f,'w').write('HTTP 500'); return 'HTTP 500'
        except Exception as e: pass
        time.sleep(2+3*k)
    return None
os.makedirs('lst',exist_ok=True); out={}; bad=0
for layer in ('ls-dr11','ls-dr10'):
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(q,[(i,layer) for i in range(len(mj))]))
    for i,t in enumerate(R):
        if t is None: bad+=1; continue
        for c,e,f in re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})_\w+?_(\w+?)_'%layer,t,re.S):
            out.setdefault(e,dict(filt=f,ccds={}))['ccds'].setdefault(layer,set()).add(c)
print('queries without answer',bad,'HTTP 500 (read as no exposure):',sum(1 for f in os.listdir('lst') if f.startswith(name) and open('lst/'+f).read()=='HTTP 500'),'exposures listed',len(out))
# which exposures hold the object at their own time
E_=sorted(out); m=np.array([Time('20%s-%s-%sT%s:%s:%s'%(e[4:6],e[6:8],e[8:10],e[11:13],e[13:15],e[15:17]),scale='utc').mjd for e in E_])
jd2,ob2=orb.obs_pos(m,'W84'); P=orb.Prop(s,t0,jd2.min(),jd2.max()); r2,d2,_=orb.radec(P,jd2,ob2)
res=[]
for e,mm,a,d in zip(E_,m,r2,d2): res.append(dict(exp=e,mjd=float(mm),ra=float(a),dec=float(d),filt=out[e]['filt'],ccds={k:sorted(v) for k,v in out[e]['ccds'].items()}))
json.dump(res,open(name+'_explist.json','w'),indent=0); print(len(res),'written; by year',np.unique([e[4:6] for e in E_],return_counts=True))
