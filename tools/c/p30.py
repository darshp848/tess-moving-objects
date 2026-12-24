import sys,json,numpy as np
sys.path[:0]=['/home/user/work/lead','/home/user/tess-moving-objects/tools/c','/home/user/work']
import link,ephem;from search import known
P=json.load(open('/home/user/tess-moving-objects/results/followup/s0003_1_1_2023_1984_orbit.json'));s=np.array(P['state_bary_icrf_au_aud']);t0=float(P['epoch_jd_tdb'])
def see(ts):
    ob=ephem.tess(ts);te=np.array(ts,float)
    for _ in range(4):
        X=link.propagate(s[:3].copy(),s[3:].copy(),t0,te,link.PT[0],link.PP,link.MASS)[:,:3];D=X-ob;te=ts-np.linalg.norm(D,axis=1)/link.C
    u=D/np.linalg.norm(D,axis=1)[:,None];return np.degrees(np.arctan2(u[:,1],u[:,0]))%360,np.degrees(np.arcsin(u[:,2]))
a=see(np.array([2458395.7186]));print('S3 check: orbit',a,'(TESS line mid 16.94192 -13.06126 is the straight-line value)')
for se,ca,cc in((3,1,1),(30,1,1),(30,1,2)):
    fd=known.field(se,ca,cc);w=known.wcs_of(fd);ts=np.linspace(fd['t0']+.05,fd['t1']-.05,7)+2457000;r,d=see(ts);q=w.all_world2pix(np.c_[r,d],0,quiet=True);v=(q[-1]-q[0])/(ts[-1]-ts[0])
    print(f'S{se} {ca}-{cc}','mid BTJD',round(ts[3]-2457000,2),'RA Dec',round(r[3],4),round(d[3],4),'x y',q[3].round(1),'speed',v.round(2),'ends',q[0].round(),q[-1].round())
