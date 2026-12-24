import json,numpy as np
from tap import tap; from matplotlib.path import Path
pred={431612:(191.482436,25.938527),521402:(193.636634,25.060678),634470:(194.498880,24.819941),634864:(194.478937,24.828013),630796:(194.730723,24.709386)}
L=tap("SELECT exposure,expnum,ccdnum,filter,exptime,fwhm,depth10sig,depth95,ra,dec,vertex_ra1,vertex_ra2,vertex_ra3,vertex_ra4,vertex_dec1,vertex_dec2,vertex_dec3,vertex_dec4 FROM nsc_dr2.chip WHERE ra BETWEEN 190 AND 198 AND dec BETWEEN 22.5 AND 27.5 AND (exposure LIKE 'c4d_150410%' OR exposure LIKE 'c4d_150411%' OR exposure LIKE 'c4d_160229%' OR exposure LIKE 'c4d_170328%' OR exposure LIKE 'c4d_170329%' OR exposure LIKE 'c4d_180213%' OR exposure LIKE 'c4d_180225%' OR exposure LIKE 'c4d_170316%')",t=110)
P={'150410':(191.502071,25.933636),'150411':(191.482436,25.938527),'160229':(193.636634,25.060678),'170316':(194.730723,24.709386),'170328':(194.498880,24.819941),'170329':(194.478937,24.828013),'180213':(196.564367,23.791090),'180225':(196.416538,23.944562)}
from collections import defaultdict; D=defaultdict(list)
for l in L:
    r,d=P[l['exposure'][4:10]]; v=np.array([[float(l[f'vertex_ra{i}']),float(l[f'vertex_dec{i}'])] for i in (1,2,3,4)]); on=Path(v).contains_point((r,d)); c=np.cos(np.radians(d))
    q=(v-[r,d])*[c,1]*3600; 
    m=min(np.hypot(*(a+np.clip(-(a@(b-a))/((b-a)@(b-a)),0,1)*(b-a))) for a,b in zip(q,np.roll(q,-1,0)))
    D[l['exposure']].append((not on,m,l['ccdnum'],l['filter'],l['exptime'],l['fwhm'],l['depth10sig']))
for e in sorted(D): o=min(D[e]); 
for e in sorted(D):
    o=min(D[e]); 
    if o[1]<400 or not o[0]: print(e,len(D[e]),'ON' if not o[0] else 'off by','%.0f arcsec'%o[1],o[2:])
