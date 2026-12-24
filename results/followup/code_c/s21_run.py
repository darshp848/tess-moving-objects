"""s21_run.py LIST IMAGE...: the image test for entries of a viewer list."""
import json,sys; from s21_img import *
L={r['image']:r for r in json.load(open(S+sys.argv[1]))}
for k in sys.argv[2:]:
    r=L[k]; a,b,c=r['cov']; o=test(k,r['band'],r['ra'],r['dec'],[[a,b],[b,c]],[r['ccd']]); json.dump([dict(d,mjd=r['mjd']) for d in o],open(S+f'res_{k}.json','w'),indent=0); h=fits.open(S+f"ccd/{r['ccd']}.fits")[0].header; print('  header',{q:h.get(q) for q in ('MJD-OBS','DATE-OBS','EXPTIME','FILTER')},'middle used',r['mjd'],flush=True)
