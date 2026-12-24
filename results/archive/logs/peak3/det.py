import sys,json,math,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import night,fit
J=json.load(open('joint.json')); D=json.load(open('ps1det.json')); E=json.load(open('/home/user/tess-moving-objects/results/archive/peak3/places.json')); out=[]
# chance: random catalogue density is judged from the same nights at 1.5"; time of each detection (TAI) must match one of the listed images
for n,L in D.items():
    for l in L:
        p=l.strip().split(','); tai=2400000.5+float(p[1]); jd=tai-34/86400; r=fit.resid(np.array(J['state']),J['epoch'],[dict(jd=jd,ra=float(p[3]),dec=float(p[4]),site='F51')])[0]; r0=fit.resid(np.array(json.load(open('/home/user/tess-moving-objects/results/archive/peak3_orbit.json'))['state']),J['epoch'],[dict(jd=jd,ra=float(p[3]),dec=float(p[4]),site='F51')])[0]; im=min(E,key=lambda e:abs(e['jd_mid']-jd)); f=float(p[5]); s=float(p[6]); m=8.9-2.5*math.log10(f); q=dict(night=n,image=im['image'],dt_s=round((im['jd_mid']-jd)*86400,1),filt=' grizy'[int(p[2])],sn=round(f/s,1),mag=round(m,2),mag_err=round(1.0857*s/f,2),ra_deg=float(p[3]),dec_deg=float(p[4]),pred_E=round(r0[0],2),pred_N=round(r0[1],2),joint_E=round(r[0],2),joint_N=round(r[1],2)); out.append(q); print(q)
json.dump(out,open('ps1det_out.json','w'))
