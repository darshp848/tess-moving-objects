"""Source lists for rule 3 from Data Lab: NSC DR2 measurements and Legacy DR10 sources around the regions of October and November 2018."""
import sys,time; sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
import requests; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
D=Path('/home/user/data/fu/s0007_1_3_slow_1666_1976/dec')
def tap(q,fn):
    fn=D/fn
    if fn.exists(): return fn.name,'have'
    for k in range(5):
        try:
            r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,MAXREC=2000000),timeout=(15,170))
            if r.ok and not r.text.lstrip().startswith('<'): fn.write_text(r.text); return fn.name,r.text.count('\n')
            e=r.text[-300:]
        except requests.RequestException as x: e=str(x)[:100]
        time.sleep(3+3*k)
    return fn.name,'failed',e
J=[]
ex=['c4d_181017_073736_ooi_g_ls9','c4d_181017_084624_ooi_z_ls9','c4d_181103_073354_ooi_z_ls9','c4d_181104_061929_ooi_r_ls9']
J.append((f"SELECT exposure,ccdnum,mjd,filter,zpterm,depth95,vertex_ra1,vertex_ra2,vertex_ra3,vertex_ra4,vertex_dec1,vertex_dec2,vertex_dec3,vertex_dec4 FROM nsc_dr2.chip WHERE exposure IN ({','.join(repr(e) for e in ex)})",'chips.csv'))
for i in range(10):
    for j in range(5):
        a,b=121.55+i*.1,2.55+j*.18; w=f"ra BETWEEN {a:.2f} AND {a+.1:.2f} AND dec BETWEEN {b:.2f} AND {b+.18:.2f}"
        J.append((f"SELECT ra,dec,mjd,filter,exposure,ccdnum,mag_auto,magerr_auto,mag_aper2,magerr_aper2,fwhm,class_star,flags,raerr,decerr FROM nsc_dr2.meas WHERE {w}",f'meas_{i}_{j}.csv')); J.append((f"SELECT ra,dec,type,snr_g,snr_r,snr_z,mag_g,mag_r,mag_z FROM ls_dr10.tractor WHERE {w}",f'ls_{i}_{j}.csv'))
(D/'chips.csv').unlink(missing_ok=True)
with ThreadPoolExecutor(4) as p:
    for r in p.map(lambda a:tap(*a),J): print(*r,flush=True)
