"""p2: fit of the June 23 source with every June 6 / August 8 candidate."""
import itertools
from known_place import get
Z=[58657.37381,292.623265,-39.261563,.1]
A=dict(g2197=(293.1033819,-39.1302338),g2245=(293.1032763,-39.1353843)); B=dict(i2100=(291.1543140,-39.3939920),i2189=(291.1514591,-39.3856113),i2186=(291.1578689,-39.3923203),i2217=(291.1591398,-39.4050616),i2162=(291.1570318,-39.3770825))
for a in A:
    q=get('p2',[Z,[58640.36793,*A[a],.12]]); print(a,'chi2 %.1f'%q[1],{k:round(v,2) for k,v in q[2].items()})
for b in B:
    q=get('p2',[Z,[58703.0391,*B[b],.15]]); print(b,'chi2 %.1f'%q[1],{k:round(v,2) for k,v in q[2].items()})
for a,b in itertools.product(A,B):
    q=get('p2',[Z,[58640.36793,*A[a],.12],[58703.0391,*B[b],.15]]); print(a,b,'chi2 %.1f'%q[1],{k:round(v,2) for k,v in q[2].items()},q[5].round(2).tolist())
