"""All exposures of the NOIRLab Source Catalog DR2 whose center is within 1.15 deg of P4 at their own time, 2012 to 2019."""
import os,json,numpy as np,core
src=open(os.environ['S']+'/known/code/nsc.py').read(); i=src.index('def q('); exec("import requests,time\n"+src[i:src.index("out['exposures']")])
o=json.load(open(os.environ['S']+'/known/o.json'))['A36']; X=np.array(o['state'])
def pl(jd): d=core.look(X,o['epoch'],core.utc2tdb(jd),core.ground(jd,'W84'),core.P,core.MASS); return d/np.linalg.norm(d,axis=1)[:,None]
y=np.arange(2456150.,2458850,20); d=pl(y); ra=np.degrees(np.arctan2(d[:,1],d[:,0]))%360; de=np.degrees(np.arcsin(d[:,2])); print('path',ra.min(),ra.max(),de.min(),de.max(),flush=True)
t=q(f"select instrument,exposure,expnum,mjd,filter,exptime,ra,dec,depth95,nmeas from nsc_dr2.exposure where ra between {ra.min()-1.2} and {ra.max()+1.2} and dec between {de.min()-1.2} and {de.max()+1.2}",280); L=[l.split(',') for l in t.split('\n')[1:]]; print('exposures in the box',len(L),t[:150] if len(L)<3 else '')
j=np.array([float(l[3]) for l in L])+2400000.5; p=pl(j); s=np.degrees(np.linalg.norm(p-core.unit(np.array([float(l[6]) for l in L]),np.array([float(l[7]) for l in L])),axis=1)); R=[]
for k in np.argsort(j):
    if s[k]<1.15: R.append(dict(zip('instrument exposure expnum mjd filter exptime ra dec depth95 nmeas'.split(),L[k]),p4_ra=float(np.degrees(np.arctan2(p[k,1],p[k,0]))%360),p4_dec=float(np.degrees(np.arcsin(p[k,2]))),center_deg=round(float(s[k]),3))); print(R[-1]['exposure'],R[-1]['expnum'],R[-1]['exptime'],R[-1]['depth95'],R[-1]['center_deg'],flush=True)
json.dump(R,open(os.environ['S']+'/known/work/nscexp.json','w'),indent=1)
