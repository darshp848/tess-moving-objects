"""Collects places from dec/NO.json near an orbit through OBS into a second OBS file. mkobs.py NO OBS.json OUT.json"""
import sys,json,os,numpy as np,cloud,orbfit
no,a,b=sys.argv[1:4]; O=[tuple(o) for o in json.load(open(a))]; C=cloud.Cloud(no,n=4000,span=80); f=orbfit.fit(C,O); J=json.load(open(os.environ['OPEN_WORK']+f'/dec/{no}.json')); out=[]
for e in J['exposures']:
    for s in e['sources']:
        p=orbfit.where(f,[s['mjd']],['decam'],n=300)[0]
        if p[2]>3: continue
        r=np.hypot((s['ra']-p[0])*np.cos(np.radians(p[1])),s['dec']-p[1])*3600
        if r<max(1.,3*p[2]) and all(v<4 for _,v in s['other']) and .6<(s.get('width') or 9)<1.6: out.append([s['mjd'],s['ra'],s['dec'],round(max(.12,1.2/s['sn']*.9),2),'decam']); print(e['image'][:22],e['filt'],round(s['mjd'],6),round(s['ra'],6),round(s['dec'],6),'S/N',s['sn'],s['magpk'],'off %.2f sigma %.2f'%(r,p[2]),s['width'],s['other'])
json.dump(out,open(b,'w')); g=orbfit.fit(C,[tuple(o) for o in out],f['p']); print('joint chi2 %.1f p %.3f'%(g['chi'],g['prob']),g['el'],g['res'])
