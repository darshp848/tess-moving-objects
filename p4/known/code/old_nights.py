"""Unnumbered objects measured by SDSS (645) on the two SDSS nights of P4: nearest to P4 in the same scan."""
import json,os,numpy as np,core
from obs80 import jdn
o=json.load(open(os.environ['S']+'/known/o_new.json'))['A36']; X=np.array(o['state']); D={}
for l in open(os.environ['S']+'/known/work/old_nights.txt',encoding='latin1'):
    jd=jdn(int(l[15:19]),int(l[20:22]),int(float(l[23:32])))-.5+float(l[23:32])%1; ra=15*(float(l[32:34])+float(l[35:37])/60+float(l[38:44])/3600); de=(-1 if l[44]=='-' else 1)*(float(l[45:47])+float(l[48:50])/60+float(l[51:56])/3600); j=np.array([jd]); d=core.look(X,o['epoch'],core.utc2tdb(j),core.ground(j,'645'),core.P,core.MASS)[0]; D.setdefault(l[15:25],[]).append((float(np.degrees(np.linalg.norm(d/np.linalg.norm(d)-core.unit(ra,de)))),l[5:12],l[25:32],l[65:71].strip()))
out={n:dict(positions=len(v),nearest=[dict(designation=x[1],sep_arcmin=round(x[0]*60,1),mag=x[3]) for x in sorted(v)[:3]]) for n,v in D.items()}; print(out); json.dump(out,open(os.environ['S']+'/known/work/old_nights.json','w'),indent=1)
