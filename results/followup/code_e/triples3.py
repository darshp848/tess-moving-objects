"""p3: July 31 r source with every June 1 / June 7 candidate."""
import itertools
from known_place import get
Z=[58695.10530,287.364351,-39.747070,.1]
A=dict(g2314=(289.2839313,-39.3557756),g2339=(289.3304187,-39.3746051)); B=dict(g2348=(289.1326182,-39.4303672),g2355=(289.1279135,-39.4202099),g2092=(289.1562001,-39.4310435),g2238=(289.1545126,-39.4282616))
def s(t,o): q=get('p3',o); print(t,'chi2 %.1f'%q[1],{k:round(v,2) for k,v in q[2].items()},q[5].round(1).tolist())
s('z',[Z])
for a in A: s(a,[Z,[58635.32196,*A[a],.15]])
for b in B: s(b,[Z,[58641.33146,*B[b],.15]])
for a,b in itertools.product(A,B): s(a+' '+b,[Z,[58635.32196,*A[a],.15],[58641.33146,*B[b],.15]])
