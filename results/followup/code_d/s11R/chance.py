"""Known objects within 5 deg of the place on 27 April 2019: how many are bright enough and move like Peak R? Gives the chance of an unrelated asteroid."""
from knownat import *
def pos(mjd):
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; e=(kk.spk[0,3].compute(jd)+kk.spk[3,399].compute(jd))/149597870.7+EarthLocation.from_geodetic(-70.8065*u.deg,-30.169*u.deg,2207*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au); k,S=kk.grid(jd); return observe(S[I],jd-kk.z['tj'][k],kk.sun(jd),e)
I=np.arange(len(kk.z['a'])); a=pos(58600.267); I=np.where(K.ang(a[:,:3],K.vec(219.0068,-37.5347))<5)[0]; a=pos(58600.267); b=pos(58600.267+1/24); V=kk.mag(a,I,58600.267+2400000.5-2457000); r0,d0=K.radec(a[:,:3]); r1,d1=K.radec(b[:,:3]); x=(r1-r0)*np.cos(np.radians(d0))*3600; y=(d1-d0)*3600; A=np.pi*25
for lim in (21.5,22.0,22.7,23.5):
    g=V<lim; n=g.sum(); s=(np.hypot(x-(-14.65),y-1.8)<2)&g; w=(np.hypot(x,y)<20)&g; print('V <',lim,'known objects per deg2',round(n/A,2),'slower than 20"/h',int(w.sum()),'within 2"/h of ours',int(s.sum()),[(str(kk.z['name'][i]),round(float(v),1),round(float(dl),1)) for i,v,dl in zip(I[s],V[s],a[s,3])][:5])
