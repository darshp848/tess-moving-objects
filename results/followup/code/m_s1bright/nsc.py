"""NSC DR2 single-epoch measurements at the ten places (forced list): one retry of the Data Lab TAP."""
import requests,json; from orb import *
R=json.load(open(D+'out/cenF.json'))
for r in R[4:5]+R[:1]:
    q=f"SELECT measid,exposure,ra,dec,mjd,filter,mag_auto,magerr_auto,fwhm FROM nsc_dr2.meas WHERE ra BETWEEN {float(r['ra'])-.0008:.6f} AND {float(r['ra'])+.0008:.6f} AND dec BETWEEN {float(r['dec'])-.0006:.6f} AND {float(r['dec'])+.0006:.6f}"
    try: x=requests.post('https://datalab.noirlab.edu/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=(10,60),headers={'User-Agent':'python-requests'}); print(r['image'],x.status_code,x.text[:600].replace('\n',' | '))
    except Exception as e: print(r['image'],'failed',type(e).__name__)
