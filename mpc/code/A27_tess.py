import json,numpy as np,orbit as O; orb=O.orb
d=json.load(open('aux/tk.json')); h=min(d['fwd'],key=lambda h:abs(h['x']-2022.9)+abs(h.get('y',1983.5)-1983.5)); print({k:v for k,v in h.items() if k!='track'}.__str__()[:400]); t=h['track']; print({k:np.round(v[:3],4).tolist() for k,v in t.items() if isinstance(v,list)},len(t['btjd']))
r=orb.tess_obs(t); jd=np.array([a[0] for a in r]); P=np.array([a[1] for a in r]); ra=np.array(t['ra']); de=np.array(t['dec']); out={}
B=json.load(open('out/build.js')); old=json.load(open(O.R+'r/s0003_1_1_2023_1984_orbit.json'))
for nm,X in (('mine',B['X']),('older',old['state_bary_icrf_au_aud'])):
  a,b,_=orb.Traj(np.array(X),O.JD0,jd.min()-40,jd.max()+40).sky(jd,P); dx=(ra-a[:,0])*np.cos(np.radians(de))*3600; dy=(de-b[:,0])*3600; x=jd-jd.mean(); px=np.polyfit(x,dx,1); py=np.polyfit(x,dy,1); print(nm,'TESS minus orbit, middle E %.1f N %.1f arcsec; rate %.2f %.2f arcsec/day'%(px[1],py[1],px[0],py[0])); out[nm]=dict(mid=[px[1],py[1]],rate=[px[0],py[0]])
json.dump(out,open('out/tess.js','w'))
