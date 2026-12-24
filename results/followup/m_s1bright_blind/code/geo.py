import pandas as pd,numpy as np
d=pd.read_csv('places.csv'); im=list(d[d.set==0].image); r0=d[d.set==0].set_index('image')
for s in range(25):
    q=d[d.set==s].set_index('image'); c=np.cos(np.radians(-41.6))
    print(s,((q.ra_deg-r0.ra_deg)*c*3600).round(1).unique(),((q.dec_deg-r0.dec_deg)*3600).round(1).unique())
g=d.groupby('image')
print(g.ra_deg.agg(['min','max']),g.dec_deg.agg(['min','max']))
