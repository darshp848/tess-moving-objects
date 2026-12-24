"""SkyMapper DR4 image list (metadata only) at the predicted places."""
import sys,requests,io,json,warnings; warnings.filterwarnings('ignore'); from orb import *; from astropy.io.votable import parse_single_table
X=np.load(sys.argv[1])['X'][:200]; a,b,st=map(float,sys.argv[2:5]); out={}
for mj in np.arange(a+st/2,b,st):
    r,d=sky(X,[mj],'skymapper'); r,d=np.median(r),np.median(d); t0,t1=mj-st/2,mj+st/2
    q=requests.get('https://api.skymapper.nci.org.au/public/siap/dr4/query',params=dict(POS=f'{r:.5f},{d:.5f}',SIZE='0.02',FORMAT='image/fits',INTERSECT='COVERS',MJD_START=t0,MJD_END=t1,RESPONSEFORMAT='VOTABLE'),timeout=(10,120),headers={'User-Agent':'python-requests'})
    try: t=parse_single_table(io.BytesIO(q.content)).to_table()
    except Exception as e: print(mj,q.status_code,q.text[:200]); continue
    n=0
    for z in t:
        z={k:str(z[k]) for k in t.colnames}; m=float(z.get('mjd_obs',z.get('date','0')) or 0)
        if t0<=m<=t1: out[z.get('unique_image_id',str(len(out)))]=z; n+=1
    print(round(mj,1),round(r,4),round(d,4),len(t),n)
if out: print(list(out.values())[0])
json.dump(list(out.values()),open(sys.argv[5],'w'),indent=0)
for z in sorted(out.values(),key=lambda z:float(z['mjd_obs'])): print({k:v for k,v in z.items() if k in('unique_image_id','band','filter','exptime','mjd_obs','image_type','mean_fwhm','zpapprox')})
