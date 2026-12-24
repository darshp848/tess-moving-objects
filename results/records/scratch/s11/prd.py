from env import *
from search import followup as f
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,1500,-100,115); mj0=C.T0-2400000.5
for n,m,site in (('DECam 190215 g',58529.3215,'decam'),('DECam 190227 i',58541.3918,'decam'),('OmegaCAM 0313 r',58555.3917,None),('OmegaCAM 0317 g',58559.3707,None),('OmegaCAM 0318 g',58560.3894,None),('OmegaCAM 0408 u',58581.3467,None),('DECam 190715 z',58679.082,'decam'),('DECam 190814 z',58709.0148,'decam')):
    U=C.at(m,site); ra,de,L,W=C.middle(m,site); V=C.at(m+1/24,site); E,N=f.offsets(U,ra,de); E2,N2=f.offsets(V,ra,de); print(f'{n} MJD {m} RA {ra:.4f} Dec {de:.4f} 95% region {L:.1f} x {W:.1f} arcmin; E {np.percentile(E,2.5):.0f}..{np.percentile(E,97.5):.0f} N {np.percentile(N,2.5):.0f}..{np.percentile(N,97.5):.0f} arcsec; motion {np.median(E2-E):.1f} {np.median(N2-N):.1f} arcsec/h')
