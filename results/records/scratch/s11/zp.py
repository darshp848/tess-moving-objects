import ap; ap.MK=(1.,1.25)
from mf import *
R=json.load(open(SC/'dec_all.json')); h,S=pickle.load(open(SC/'orbit_g3.pkl','rb')); C=f.Cloud(S,300,-1010,-700,h=4.)
for r in R:
    if r['ref'][4:10] in ('160824','160825','170406','170407'):
        ra,de,_,_=C.middle(r['mjd'],'decam'); ims=decam(r['ref'],ra,de); F=Frame(ims,ra,de,r['band']); print(r['ref'],r['band'],r['exp'],'chips',len(ims),'zp',round(float(F.zp)),'stars',F.nz,'sky',round(F.sb,2),'good',round(F.good.mean(),2),'pixel at place',[[round(float(v)) for v in w.all_world2pix(ra,de,0)] for a,w in ims],'brightest DR10 within 25"',[ (round(float(np.hypot((x[0]-ra)*np.cos(np.radians(de)),x[1]-de)*3600),1),round(22.5-2.5*np.log10(max(x[2:6].max(),1e-3)),1)) for x in F.T if np.hypot((x[0]-ra)*np.cos(np.radians(de)),x[1]-de)*3600<25 and x[2:6].max()>40][:6],flush=True)
