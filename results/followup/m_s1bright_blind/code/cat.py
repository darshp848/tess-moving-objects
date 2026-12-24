import json,io,numpy as np
from astropy.io import fits
from net import get
L=json.load(open('lists.json')); out={}
for k,q in L.items():
    dr=.045/np.cos(np.radians(q['de'])); b=get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',dict(ralo=f"{q['ra']-dr:.5f}",rahi=f"{q['ra']+dr:.5f}",declo=f"{q['de']-.045:.5f}",dechi=f"{q['de']+.045:.5f}"),timeout=90).content
    t=fits.open(io.BytesIO(b))[1].data; c=t.columns.names
    if k=='c4d_170908_001556': print(c)
    col=['ra','dec','type','pmra','pmdec','ref_cat','ref_epoch','flux_g','flux_r','flux_i','flux_z','gaia_phot_g_mean_mag','shape_r']
    np.savez(f'cat_{k}.npz',**{x:np.array(t[x]) for x in col if x in c}); print(k,len(t),sum(t['type']=='PSF'),sum(np.array(t['ref_cat'])!='') if 'ref_cat' in c else None,flush=True)
