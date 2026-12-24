"""Every object of the MPC and JPL lists near a ground place: knownat.py MJD RA DEC [radius arcsec]. Observer: Cerro Tololo."""
import sys; sys.path[:0]=['/home/user/tess-moving-objects/tools/d','/home/user/tess-moving-objects/results/followup/code_d/s11R']
import numpy as np, known as K, importlib.util as iu
from kernels import observe
from astropy.time import Time; import astropy.units as u; from astropy.coordinates import EarthLocation
kk=K.Known('/home/user/data')
def near(mjd,ra,de,rad=120.):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; e=(kk.spk[0,3].compute(jd)+kk.spk[3,399].compute(jd))/149597870.7+EarthLocation.from_geodetic(-70.8065*u.deg,-30.169*u.deg,2207*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au); k,S=kk.grid(jd); o=[observe(S,j-kk.z['tj'][k],kk.sun(j),e) for j in (jd,)][0]; s=K.ang(o[:,:3],K.vec(ra,de))*3600; i=np.where(s<rad)[0]; i=i[np.argsort(s[i])]
    r,d=K.radec(o[i,:3])
    return [(str(kk.z['name'][j]),'V',round(float(v),1),'sep "',round(float(s[j]),1),'dE',round(float((a-ra)*np.cos(np.radians(de))*3600),1),'dN',round(float((b-de)*3600),1),'delta',round(float(o[j,3]),2),'U',str(kk.z['U'][j])) for j,v,a,b in zip(i,kk.mag(o[i],i,mjd+2400000.5-2457000),r,d)]
if __name__=='__main__':
    a=[float(x) for x in sys.argv[1:]]; print('grid date distance',round(float(np.abs(kk.z['tj']-a[0]-2400000.5).min()),1),'d'); [print(x) for x in near(*a)]
