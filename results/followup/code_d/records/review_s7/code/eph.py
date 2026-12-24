import sys,numpy as np; sys.path.insert(0,'/home/user/data/fu/review_s7/code'); import rorb as R, json
J=json.load(open('/home/user/tess-moving-objects/results/followup/s7_1_3_1666_1977_orbit.json')); JD0=J['epoch_jd_tdb']
def state():
    P=J['positions']; mjd=np.array([p['mjd_utc_middle'] for p in P]); ra=np.array([p['ra'] for p in P]); de=np.array([p['dec'] for p in P]); sg=np.array([p['sigma_arcsec'] for p in P])
    s0=np.array(J['barycentric_icrf_state'])*np.r_[1.002,0.998,1.01,1.03,0.97,1.02]; s,c,chi,_=R.fit(s0,JD0,mjd,ra,de,sg); return s,c,chi
if __name__=='__main__':
    s,c,chi=state(); np.save('/home/user/data/fu/review_s7/fit_all.npy',np.r_[s,c.ravel()]); print(chi,s)
    mj=np.arange(56000,61410,1.0); sol=R.integ(s,JD0,mj+2400000.5); ra,de,d=R.predict(s,JD0,mj,'geo',sol); np.save('/home/user/data/fu/review_s7/eph_geo.npy',np.c_[mj,ra,de,d]); print('done')
