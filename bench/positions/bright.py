#!/usr/bin/env python3
"""Shared lean east: bright asteroids. usage: bright.py WORKDIR OUT.json. Rules in README, section Bright asteroids."""
import os; os.environ['OMP_NUM_THREADS']='1'
import sys,json,csv,glob,numpy as np; from astropy.io import fits; from astropy.time import Time
W=sys.argv[1]; T={}; rob=lambda v:1.4826*np.median(abs(v-np.median(v)))
for f in glob.glob(W+'/hzb/*.json'):
    for a in json.load(open(f))['got']: T[f"{a['num']}_{a['exp']}"]=a
O=json.load(open(W+'/outb.json')); R=[]; left=[]
for l in csv.DictReader(open(W+'/listb.csv')):
    k=l['id']; a=T[k]; c=json.load(open(f'{W}/s/a24/res/{k}.json')) if os.path.exists(f'{W}/s/a24/res/{k}.json') else {}; o=O[k]; cd=np.cos(np.radians(a['dec'])); f=f"{W}/cat/ls_{a['exp']}_{a['num']}.fits"; why=[]
    d=fits.getdata(f,1) if os.path.exists(f) else None
    if d is None: why.append('no catalog')
    elif len(d):
        s=np.hypot((d['ra']-a['ra'])*cd,d['dec']-a['dec'])*3600; m=22.5-2.5*np.log10(np.maximum(d['flux_'+a['band']],1e-3))
        if ((s<2)&(m<a['V']+2.5)).any(): why.append('blend')
    if 'ra' not in c: why.append('C1: '+str(c.get('fail','no result')))
    elif c['flag_px']: why.append('masked pixel')
    if 'ra' not in o: why.append('outside: '+o['fail'])
    elif o['flags']&4: why.append('saturated')
    if why: left.append(dict(id=k,V=a['V'],why=why)); continue
    lat=np.radians(-30.1697); H=np.radians(Time(a['mjdmid'],format='mjd').sidereal_time('mean',longitude=-70.80642).deg-a['ra']); H=(H+np.pi)%(2*np.pi)-np.pi; dd=np.radians(a['dec']); par=np.arctan2(np.sin(H),np.tan(lat)*np.cos(dd)-np.sin(dd)*np.cos(H)); z=np.arccos(np.sin(lat)*np.sin(dd)+np.cos(lat)*np.cos(dd)*np.cos(H)); off=lambda r,q:[(r-a['ra'])*cd*3600,(q-a['dec'])*3600]
    R.append(dict(id=k,image=l['image'],band=a['band'],V=a['V'],exp=a['exp'],jpl1s=[a['s3ra']/3,a['s3de']/3],rate=[a['rra'],a['rde']],ha=float(np.degrees(H)),par=float(par),tanz=float(np.tan(z)),C1=off(c['ra'],c['dec']),eC1=c['rms'],OUT=off(o['ra'],o['dec']),eOUT=np.hypot(o['err'],.02).tolist()))
ex=np.array([r['exp'] for r in R]); U=np.unique(ex); rng=np.random.default_rng(5); boot=[np.concatenate([np.where(ex==u)[0] for u in rng.choice(U,len(U))]) for _ in range(4000)]
J=dict(images=len(R),exposures=len(U),left_out=left,V=[min(r['V'] for r in R),max(r['V'] for r in R)],jpl_1sigma_median=float(np.median([r['jpl1s'] for r in R])),codes={})
for c in('C1','OUT'):
    D=np.array([r[c] for r in R]); E=np.hypot([r['e'+c] for r in R],[r['jpl1s'] for r in R]); w=1/E**2; v=np.array([r['rate'] for r in R]); q={}
    def wm(x,w,sel=None):
        s=np.ones(len(x),bool) if sel is None else sel
        if s.sum()<2: return None
        return [round(float((x[s]*w[s]).sum()/w[s].sum()),4),round(float(w[s].sum()**-.5),4),int(s.sum())]
    for n,nm in((0,'east'),(1,'north')):
        b=np.std([(D[i,n]*w[i,n]).sum()/w[i,n].sum() for i in boot]); m=wm(D[:,n],w[:,n]); e=max(m[1],b); q[nm]=dict(mean=m[0],formal=m[1],bootstrap=round(float(b),4),error=round(float(e),4),sigma=round(float(m[0]/e),2),median=round(float(np.median(D[:,n])),4),scatter=round(float(rob(D[:,n])),4))
    e=q['east']; far=abs(e['mean']-.021)/np.hypot(e['error'],.005); q['sigma_from_0.021']=round(float(far),2); q['verdict']='shared' if e['sigma']>3 and far<2 else 'not shared' if abs(e['sigma'])<2 and e['mean']<.021 and far>2 else 'undecided'
    x=D[:,0]; ww=w[:,0]; ha=np.array([r['ha'] for r in R]); q['east_by_motion']=dict(eastward=wm(x,ww,v[:,0]>0),westward=wm(x,ww,v[:,0]<=0)); q['east_by_hour_angle']=dict(east_of_meridian=wm(x,ww,ha<0),west_of_meridian=wm(x,ww,ha>=0))
    s=np.hypot(*v.T); al=(D*v).sum(1)/s; wa=1/(E**2).mean(1); q['clock_fit_s']=[round(float((al*s*wa).sum()/(s*s*wa).sum()*3600),1),round(float((s*s*wa).sum()**-.5*3600),1)]
    p=np.array([r['par'] for r in R]); tz=np.array([r['tanz'] for r in R]); zz=D[:,0]*np.sin(p)+D[:,1]*np.cos(p); bd=np.array([r['band'] for r in R]); q['toward_zenith_per_tanz']={b:(None if (bd==b).sum()<2 else [round(float((zz*tz*wa)[bd==b].sum()/(tz*tz*wa)[bd==b].sum()),4),round(float((tz*tz*wa)[bd==b].sum()**-.5),4),int((bd==b).sum())]) for b in 'griz'}; q['east_by_band']={b:wm(x,ww,bd==b) for b in 'griz'}; J['codes'][c]=q
J['objects']=R; json.dump(J,open(sys.argv[2],'w'),indent=1); print(json.dumps({k:v for k,v in J.items() if k!='objects'},indent=1))
