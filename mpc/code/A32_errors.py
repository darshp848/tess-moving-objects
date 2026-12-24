"""Kept list and errors per axis -> final.json (read by A32_orbit.py)."""
import json,numpy as np
M=json.load(open('meas.json')); E={}
for i,m in M.items():
  d=abs(m['dcr']['shift'])/2 if m['band'] in 'gr' and m['airmass']>1.2 else 0.; ed=(0.,0.)
  if m['edge']<30: b=m['box']; ed=(abs(b['5'][0]-b['12'][0])/2,abs(b['5'][1]-b['12'][1])/2)
  pa=np.radians(m['dcr']['pa']); E[i]=[float(np.sqrt(m['cent_E']**2+m['tie_E']**2+(d*np.sin(pa))**2+.02**2+ed[0]**2)),float(np.sqrt(m['cent_N']**2+m['tie_N']**2+(d*np.cos(pa))**2+.02**2+ed[1]**2))]
A=[i for i in M]; x18='c4d_180505_025518'; jz='c4d_190129_090510'; jl='c4d_190712_000349'
K=[i for i in A if i not in (x18,jz)]
S={'reported without 12 July 2019':[i for i in K if i!=jl],'reported plus 5 May 2018':[i for i in A if i!=jz],'reported plus 5 May 2018, without 12 July 2019':[i for i in A if i not in(jz,jl)],'all eight':A}
json.dump(dict(err=E,kept=K,sets=S,mag_ok={}),open('final.json','w'),indent=1); print({k:np.round(v,3).tolist() for k,v in E.items()})
