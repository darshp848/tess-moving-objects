"""Fetch MPC observations (public API, one request at a time) for a fixed random sample of known objects."""
import pandas as pd,numpy as np,json,os,subprocess,time,sys
from eph import *
d=pd.read_csv('/home/user/w/sb/sbdb.csv',low_memory=False); d['y']=pd.to_numeric(d.first_obs.str[:4],errors='coerce')
for c in 'H e a q i om w ma epoch'.split(): d[c]=pd.to_numeric(d[c],errors='coerce')
d=d.dropna(subset=['H','a','ma']); d=d[(d.e<1)&(d.condition_code.astype(str).str[0].isin(list('0123')))]
t=d[(d['class']=='TJN')&d.H.between(12.6,14.0)&(d.y<2010)].sample(320,random_state=1); t['grp']='TJN'
o=d[(d.q>5.0)&(d['class'].isin(['CEN','TNO','OMB','PAR']))&(d.y<2016)].copy()
jd=2455197.5+np.arange(0,6200,30.)
keep=[]
for k,r in o.iterrows():
    ra,dec,V,el,elo,rr,D=obs(helio(r.a,r.e,r.i,r.om,r.w,r.ma,r.epoch,jd),jd,r.H); m=(elo>150)&(V>19)&(V<20.8)&(rr<30.5)&(rr>5.4)
    if m.sum()>=3: keep.append(k)
o=o.loc[keep]; o['grp']='CEN'; print(len(t),len(o),flush=True)
s=pd.concat([o,t]); s.to_csv('../sample.csv',index=False)
for n,(k,r) in enumerate(s.iterrows()):
    f=f"../obs/{str(r.pdes).replace(' ','_')}.txt"
    if os.path.exists(f): continue
    for a in range(3):
        p=subprocess.run(['curl','-s','-m','60','-A','generic-client','-X','GET','-H','Content-Type: application/json','-d',json.dumps({'desigs':[str(r.pdes)],'output_format':['OBS80']}),'https://data.minorplanetcenter.net/api/get-obs'],capture_output=True,text=True)
        try: x=json.loads(p.stdout)[0]['OBS80']; break
        except Exception as e: x=None; time.sleep(5)
    if x: open(f,'w').write(x)
    else: print('fail',r.pdes,p.stdout[:100],flush=True)
    if n%50==0: print(n,flush=True)
    time.sleep(.15)
print('done')
