import sys,json,numpy as np; sys.path.insert(0,'/home/user/data/fu/review_s7/code'); import rorb as R
from scipy.stats import chi2 as CH
J=json.load(open('/home/user/tess-moving-objects/results/followup/s7_1_3_1666_1977_orbit.json')); P=J['positions']; jd0=J['epoch_jd_tdb']; s0=np.array(J['barycentric_icrf_state'])
mjd=np.array([p['mjd_utc_middle'] for p in P]); ra=np.array([p['ra'] for p in P]); de=np.array([p['dec'] for p in P]); sg=np.array([p['sigma_arcsec'] for p in P])
if len(sys.argv)>1:   # my own measured places replace the worker's where I have them
    for l in open(sys.argv[1]):
        m,a,d,tn=map(float,l.split()[:4]); k=np.argmin(abs(mjd-m)); assert abs(mjd[k]-m)<0.003; ra[k],de[k]=a,d
        if 'times' in sys.argv: mjd[k]=tn
    print('USING THE REVIEWER\'S OWN PLACES from',sys.argv[1])
o=np.argsort(mjd); mjd,ra,de,sg=mjd[o],ra[o],de[o],sg[o]; lab=['2015-01-10 z','2015-03-08 VR','2017-11-13 r','2017-11-13 g','2018-10-17 g','2018-10-17 z','2018-11-03 z','2018-11-04 r','2019-01-27 i','2019-01-28 i','2024-01-30 z']
st=s0*np.r_[1.002,0.998,1.01,1.03,0.97,1.02]; sc=np.r_[np.ones(3)*1e-4,np.ones(3)*1e-7]
def xy(s): r,d,_=R.predict(s,jd0,mjd); return np.c_[(r-ra)*np.cos(np.radians(de))*3600,(d-de)*3600]   # predicted minus observed, E and N
def sub(mask,label,quiet=False):
    s,c,chi,_=R.fit(st,jd0,mjd[mask],ra[mask],de[mask],sg[mask]); p0=xy(s); Jm=np.array([(xy(s+np.eye(6)[k]*sc[k])-p0)/sc[k] for k in range(6)])   # 6 x n x 2
    el=R.elements(s,jd0); dof=2*mask.sum()-6
    if not quiet: print(f'\n== fit to {label}: {mask.sum()} places, chi2 {chi:.2f} for {dof} degrees of freedom; a {el["a"]:.3f} e {el["e"]:.4f} i {el["i"]:.3f} node {el["node"]:.3f} peri {el["peri"]:.2f} r {el["r"]:.3f}')
    out=[]
    for k in np.where(~mask)[0]:
        A=Jm[:,k,:].T; C=A@c@A.T; l,v=np.linalg.eigh(C); major=v[:,1]; minor=v[:,0]; miss=-p0[k]    # observed minus predicted
        al,cr=miss@major,miss@minor; sa,scr=np.sqrt(l[1]+sg[k]**2),np.sqrt(l[0]+sg[k]**2); c2=(al/sa)**2+(cr/scr)**2
        out.append((k,np.hypot(*miss),al,sa,cr,scr,c2))
        print(f'   predict {lab[k]:14s}: miss {np.hypot(*miss):7.2f}" = along the long axis {al:+8.2f}" ({al/sa:+.2f} sigma, sigma {sa:.2f}"), across {cr:+6.2f}" ({cr/scr:+.2f} sigma, sigma {scr:.2f}")  chi2 {c2:.2f} p {CH.sf(c2,2):.2f}')
    return s,c,chi,out
allm=np.ones(len(mjd),bool); s,c,chi,_=sub(allm,'all 11'); print('   chi2 probability for all 11: %.3f'%CH.sf(chi,16)); r=xy(s)
for k in range(len(mjd)): print(f'      residual {lab[k]:14s} E {-r[k,0]:+.3f} N {-r[k,1]:+.3f}  (sigma {sg[k]})')
sub((mjd>58400)&(mjd<58600),'17 Oct 2018 to 28 Jan 2019 only')
sub((mjd>58000)&(mjd<58600),'Nov 2017 to Jan 2019')
sub(mjd<58600,'2015 to 2019')
sub(mjd>58000,'2017 to 2024')
sub(mjd>57050,'all but 10 Jan 2015'); sub(abs(mjd-57089.145)>1,'all but 8 Mar 2015'); sub((mjd<58500)|(mjd>58600),'all but January 2019 (the first source)')
print('\nleave one night out:')
for n in sorted(set(np.floor(mjd-0.5))): sub(np.floor(mjd-0.5)!=n,'',quiet=True)
