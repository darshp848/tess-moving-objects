import sys,pickle,json,numpy as np; S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad'; sys.path[:0]=['/home/user/tess-moving-objects',S+'/tools/b']
from search import orbit,known; import archives as A; from collections import Counter
h,P=pickle.load(open(S+'/j3.pkl','rb')); el=P['el']; mj0=2457000+P['t0']-2400000.5; T0=mj0+2400000.5
qs=np.argsort(el['e']); sel=[qs[int(len(qs)*f)] for f in (.05,.25,.5,.75,.95)]; out={}
for j in sel:
    e=A.state_to_elements(P['helio'][j,:3],P['helio'][j,3:],P['jd'][j]-2400000.5)
    for a,b in ((-2600,-1300),(-1300,0),(0,1300),(1300,2400)):
        try:
            for x in A.exposures(e,mj0+a,mj0+b): out[(x['archive'],x['image'])]=x
        except Exception as ex: print('fail',a,type(ex).__name__,str(ex)[:80],flush=True)
R=sorted(out.values(),key=lambda r:r['mjd']); O=orbit.Orbits(P['bary'],P['jd'],T0-2700,T0+2500,h=4.)
for r in R:
    jd=r['mjd']+2400000.5+(r['exptime']/2+69)/86400; ob=known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU; u,d,_=O.seen(jd,ob); ra,de=known.unit2sky(u); r['pra'],r['pdec']=float(np.median(ra)),float(np.median(de)); r['len'],r['wid']=[60*v for v in orbit.region(u)]; r['day']=r['mjd']-mj0
json.dump(R,open(S+'/j3_ssois.json','w')); print(Counter(r['archive'] for r in R))
for a in ('decam','hsc','ps1','cfht','skymapper'):
    for r in R:
        if r['archive']==a and r['len']<60: print(a,r['image'][:44],round(r['day']),r['filt'][:12],r['exptime'],round(r['pra'],3),round(r['pdec'],3),'region %.1fx%.2f'%(r['len'],r['wid']))
