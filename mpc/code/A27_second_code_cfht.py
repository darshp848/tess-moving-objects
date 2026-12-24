"""CFHT MegaCam chips with the A27 code: same functions, pixel scale 0.185 arcsec, no mask file"""
import sys, re; src=open('./second/A27.py').read()
src=src.split("if __name__=='__main__':")[0].replace('sc=.263','sc=.1865').replace('*.263','*.1865').replace('R=8 ','R=10 ').replace('RF=6.5','RF=8.0').replace('(peak<25000)','(peak<40000)').replace('peak<28000','peak<45000')
exec(src)
QC=True; PICK={'cfht_2165634':(1872.53,3025.26)}   # brighter of two; same sky place and brightness as the only detection in 2165635
def load(chip):
    with fits.open(S+'img/'+chip+'.fits') as h: ph=h[0].header.copy(); d=h[0].data.astype(np.float32)
    bad=~np.isfinite(d)|(d<=0)|(d>55000); bad[:,:33]=True; bad[:,2079:]=True; bad[4611:]=True; q=np.where(bad,1,0).astype(np.int16); d[bad]=0
    b=sep.Background(d.copy(order='C'),mask=bad,bw=64,bh=64,fw=3,fh=3); rms=b.rms()
    ph['GAINA']=1.6612; ph['RADESYS']='ICRS'
    a,z=ph['SHUTOPEN'],ph['SHUTCLOS']; ph['UTC0']=ph['DATE-OBS']+'T'+ph['UTC-OBS']; ph['DATE-OBS']=a; ph['EXPTIME0']=ph['EXPTIME']; ph['EXPTIME']=(Time(z)-Time(a)).sec; ph['MJD-END']=Time(z).mjd; ph['OPENSHUT']=a
    return ph,ph.copy(),d-b.back(),q,bad,rms
if __name__=='__main__':
    for n in sys.argv[1:]:
        chip='cfht_'+n; r=measure(chip,chip,'gri',16.071,-13.896); h=fits.getheader(S+'img/'+chip+'.fits')
        r['time_fields']={k:h[k] for k in('DATE-OBS','UTC-OBS','MJD-OBS','SHUTOPEN','SHUTCLOS','UTCEND','MJDEND','EXPTIME')}
        r['time_check']='utc_mid is the middle of SHUTOPEN and SHUTCLOS; UTC-OBS+EXPTIME/2 = '+(Time(h['DATE-OBS']+'T'+h['UTC-OBS'])+TimeDelta(h['EXPTIME']/2,format='sec')).isot
        json.dump(r,open(W+chip+'.res.json','w'),indent=1); print(json.dumps(r),flush=True)
