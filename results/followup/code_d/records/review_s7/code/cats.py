import requests,csv,io,numpy as np,time
P=[l.split() for l in open('/home/user/data/fu/review_s7/mypos.txt')]; lab=['2015-01-10','2015-03-08','2017-11-13 r','2017-11-13 g','2018-10-17 g','2018-10-17 z','2018-11-03','2018-11-04','2019-01-27','2019-01-28','2024-01-30']
def tap(q):
    for k in range(3):
        try:
            r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),headers={'User-Agent':'python-requests'},timeout=(10,90))
            if r.status_code==200 and not r.text.lstrip().startswith('<'): return list(csv.DictReader(io.StringIO(r.text)))
        except Exception as e: pass
        time.sleep(2)
    return None
for (mw,ra,de,t),L in zip(P,lab):
    ra,de=float(ra),float(de); c=np.cos(np.radians(de)); R=3/3600; box=f"ra BETWEEN {ra-R/c} AND {ra+R/c} AND dec BETWEEN {de-R} AND {de+R}"
    sep=lambda r: np.hypot((float(r['ra'])-ra)*c,float(r['dec'])-de)*3600
    m=tap(f"SELECT exposure,filter,mjd,ra,dec,mag_auto,magerr_auto,fwhm,class_star FROM nsc_dr2.meas WHERE {box}")
    o=tap(f"SELECT id,ra,dec,ndet,nphot,mjd,deltamjd,gmag,rmag,imag,zmag,class_star,pmra,pmdec FROM nsc_dr2.object WHERE {box}")
    l=tap(f"SELECT ra,dec,type,mag_g,mag_r,mag_i,mag_z,nobs_g,nobs_r,nobs_i,nobs_z,snr_g,snr_r,snr_i,snr_z FROM ls_dr10.tractor WHERE {box}")
    print(f'\n== {L}  {ra:.6f} {de:+.6f}')
    for name,T in (('NSC DR2 single-image measurements within 3"',m),('NSC DR2 objects within 3"',o),('Legacy DR10 catalog within 3"',l)):
        if T is None: print('  ',name,': no answer'); continue
        print('  ',name,':',len(T))
        for r in sorted(T,key=sep): print('      %.2f"'%sep(r),{k:(v[:9] if k not in('exposure','id') else v) for k,v in r.items() if k not in ('ra','dec')})
