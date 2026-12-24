import requests,csv,io,numpy as np,time
P=[l.split() for l in open('/home/user/data/fu/review_s7/mypos.txt')]; lab=['2015-01-10','2015-03-08','2017-11-13 r','2017-11-13 g','2018-10-17 g','2018-10-17 z','2018-11-03','2018-11-04','2019-01-27','2019-01-28','2024-01-30']
def tap(q):
    try:
        r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),headers={'User-Agent':'python-requests'},timeout=(10,40))
        if r.status_code==200 and not r.text.lstrip().startswith('<'): return list(csv.DictReader(io.StringIO(r.text)))
    except Exception as e: pass
    return None
for (mw,ra,de,t),L in zip(P,lab):
    ra,de=float(ra),float(de); c=np.cos(np.radians(de)); sep=lambda r: np.hypot((float(r['ra'])-ra)*c,float(r['dec'])-de)*3600
    m=tap(f"SELECT exposure,filter,mjd,ra,dec,mag_auto,magerr_auto,fwhm,class_star FROM nsc_dr2.meas WHERE q3c_radial_query(ra,dec,{ra},{de},{3/3600})")
    o=tap(f"SELECT id,ra,dec,ndet,mjd,deltamjd,gmag,rmag,imag,zmag,class_star FROM nsc_dr2.object WHERE q3c_radial_query(ra,dec,{ra},{de},{3/3600})")
    print(f'== {L}',flush=True)
    for name,T in (('meas',m),('object',o)):
        if T is None: print('   NSC DR2',name,': no answer',flush=True); continue
        print('   NSC DR2',name,'within 3":',len(T),' '.join('[%.2f" %s]'%(sep(r),','.join(f'{k}={v[:8] if k not in ("exposure","id") else v[:20]}' for k,v in r.items() if k in ('exposure','filter','mag_auto','magerr_auto','class_star','ndet','deltamjd','rmag','zmag','gmag','imag'))) for r in sorted(T,key=sep)),flush=True)
