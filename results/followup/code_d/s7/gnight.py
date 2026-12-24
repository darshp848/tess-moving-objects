from check import *
import csv,glob
o,s=pickle.load(open(D+'fit1.pkl','rb')); ra,de=121.900961,3.108127
for n_,rf in f.legacy_at(ra,de):
    try: m=smap(n_,ra,de,150)
    except Exception as e: print(rf,str(e)[:60]); continue
    if m is None: print(rf,'edge'); continue
    r=np.hypot((m[1]-ra),(m[2]-de))*3600; k=np.where(r<1.,m[0],-99).argmax(); j=np.unravel_index(k,r.shape); print(rf,n_,'S/N within 1" %.1f at %.2f", at the place %.1f'%(m[0][j],r[j],m[0][np.unravel_index(r.argmin(),r.shape)]),'bad',int(m[4][r<1.5].sum())); 
    if m[0][j]>5: a,b=j; print(np.round(m[3][a-5:a+6,b-5:b+6]/(1.48*np.median(abs(m[3]-np.median(m[3]))))).astype(int))
for fn in glob.glob(D+'dec/ls_*.csv'):
    for r in csv.DictReader(open(fn)):
        d=np.hypot(float(r['ra'])-ra,float(r['dec'])-de)*3600
        if d<3: print('Legacy source at %.2f"'%d,r)
for fn in glob.glob(D+'dec/meas_*.csv'):
    for r in csv.DictReader(open(fn)):
        d=np.hypot(float(r['ra'])-ra,float(r['dec'])-de)*3600
        if d<2: print('NSC at %.2f"'%d,r['exposure'],r['mag_auto'],r['magerr_auto'],r['fwhm'])
