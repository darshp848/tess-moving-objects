"""Shift of the mean Gaia star between 2016.0 and the exposure, next to my correction of the header solution (arcsec)."""
import sys,json,numpy as np; from phot import *; W=sys.argv[1]
for n,e,c,ra,de in(("c4d_230717_093619",1222547,"S2",351.2611,-24.15609),("c4d_240824_092036",1320912,"S19",353.60735,-23.79685),("c4d_190127_023608",816182,"N3",140.80983,-9.23611),("c4d_210131_023612",961871,"N2",61.76948,.88268)):
    g=rd(f"{W}/cat/{n}_gaia.csv"); k=Chip(W,e,c,g,[],ra,de,np.random.default_rng(1)); yr=(k.mid-57388.5)/365.25; b=[r for r in g if 15.5<r["phot_g_mean_mag"]<20.3 and np.isfinite(r["pmra"])]
    print(n,"mean/median star shift RA %.3f/%.3f Dec %.3f/%.3f"%tuple(f([r[q] for r in b])*yr/1000 for q in("pmra","pmdec") for f in(np.mean,np.median)),"my correction to the header RA %.3f Dec %.3f"%(k.cr[0],k.cd[0]))
