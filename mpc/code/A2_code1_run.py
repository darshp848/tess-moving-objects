import sys; sys.path.insert(0,'/tmp/w/A2_c1/code')
import json,time,A2_code1 as C, numpy as np
T=dict(D18a=('D0',9.6792,23.0458,lambda:C.load_decam_viewer('767967-N1')),D18b=('D1',8.3891,22.4083,lambda:C.load_decam_viewer('783054-N19')),D18c=('D1',8.3268,22.3673,lambda:C.load_decam_viewer('783549-S30')),
D23=('D3',26.0895,17.8428,lambda:C.load_noirlab('c4d_231025_031208_ooi_i_v1_ext2.fits.fz')),D24=('D4',28.7929,16.6084,lambda:C.load_noirlab('c4d_241109_023556_ooi_i_v1_ext51.fits.fz')))
for b in 'griz': T['S0'+b]=('S0',327.6190,24.2829,lambda b=b:C.load_sdss(8116,3,35,b)); T['S1'+b]=('S1',327.5677,23.5986,lambda b=b:C.load_sdss(8142,1,33,b))
import csv
for r in csv.DictReader(open('/home/user/tess-moving-objects/mpc/inputs/A2_exposures.csv')):
    if 'wrp' in r['image']:
        n=r['image']; k={'1924.043':'a','1924.036':'c','1925.045':'d','1928.038':'e','1927.033':'f','1927.024':'g','1927.015':'h'}[n[:8]]
        T[n]=(k,float(r['ra_approx']),float(r['dec_approx']),lambda n=n,r=r:C.load_ps1(n,float(r['ra_approx']),float(r['dec_approx'])))
def go(n):
    k,ra,de,f=T[n]; t=time.time(); im=f(); C.prepare(im,k,ra,de); o=C.measure(im,ra,de); o['zp']=C.zeropoint(im,k)
    if 'tmid' in im: im['mid']=im['tmid'](o['y']); im['start']=im['mid']-im['exptime']/2/86400
    im['start'].precision=im['mid'].precision=3
    o.update(name=n,key=k,stn=im['stn'],band=im['band'],chip=im['chip'],start=im['start'].isot,mid=im['mid'].isot,exptime=im['exptime'],fwhm=im['fwhm_fit']*im['scale'],npsf=im['npsf'],n_gaia=im['n_gaia'],g_rms=im['g_rms'].tolist(),tie=im['tie'].tolist(),order=im['order'],loo=im['loo'],corr=im['corr'](o['x'],o['y']).tolist(),sec=time.time()-t)
    H=int(6/im['scale']); q=C.stamp(im,o['x'],o['y'],H)
    if q: np.save(f'/tmp/w/A2_c1/s/{n}.npy',np.where(q[1],np.nan,q[0])/np.median(q[2]))
    json.dump(o,open(f'/tmp/w/A2_c1/s/{n}.json','w'),default=float); return o,im
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: o,_=go(n)
        except Exception as e:
            import traceback; traceback.print_exc(); continue
        print(n,json.dumps({k:(round(v,4) if isinstance(v,float) and k not in('ra_deg','dec_deg') else v) for k,v in o.items()},default=lambda v:round(float(v),4)),flush=True)
