"""Rule R4: Legacy Surveys DR10 catalog sources within 4 arcsec of each measured place."""
import glob; from m24 import *; O={}
for p in sorted(glob.glob(W+'res/*.json')):
    o=json.load(open(p))
    if 'ra' not in o: continue
    try: t=fits.getdata(f.ls(o['ra'],o['dec'],.01))
    except Exception as e: O[o['image']]=dict(error=repr(e)[:80]); print(o['image'],O[o['image']],flush=True); continue
    cd=np.cos(np.radians(o['dec'])); d=np.hypot((t['ra']-o['ra'])*cd,t['dec']-o['dec'])*3600; O[o['image']]=dict(n=len(t),near=[dict(d=round(float(d[j]),2),type=str(t['type'][j]),**{b:(round(22.5-2.5*float(np.log10(t['flux_'+b][j])),2) if t['flux_'+b][j]>0 else None) for b in 'griz' if 'flux_'+b in t.names},nobs={b:int(t['nobs_'+b][j]) for b in 'griz' if 'nobs_'+b in t.names}) for j in np.argsort(d) if d[j]<4]); print(o['image'],o['filt'],'%.2f'%o['mag_rough'],O[o['image']],flush=True)
json.dump(O,open(W+'blend.json','w'),indent=1)
