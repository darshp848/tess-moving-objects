"""s48_pl.py CHAIN IMAGE...: place (mid-exposure = file time is the start of the exposure (MJD-OBS in the header of 2019-10-09), so plus half the exposure) and covariance for DECam images."""
import s48_orb as orb,sys,numpy as np; mj=lambda k:orb.Time(f"20{k[4:6]}-{k[6:8]}-{k[8:10]}T{k[11:13]}:{k[13:15]}:{k[15:17]}").mjd
def place(C,k):
    s=orb.sky(C,[orb.obs(mj(k)+45/86400,'decam')])[0]; m=np.median(s,1); X=np.stack([(s[0]-m[0])*np.cos(np.radians(m[1])),s[1]-m[1]])*3600; return m,np.cov(X)
if __name__=='__main__':
    ch=np.load(orb.W+sys.argv[1]); C=ch[::max(1,len(ch)//1500)]
    for k in sys.argv[2:]: m,V=place(C,k); print(k,'RA %.6f Dec %.6f'%tuple(m),'cov E,N (arcsec^2) %.3f %.3f %.3f'%(V[0,0],V[0,1],V[1,1]))
