"""KNOWN-OBJECTS.csv: known objects at 5.4-30.5 au whose best predicted magnitude 2014-2020 passes the cut; detection counts are added by counts.py"""
import pandas as pd,numpy as np
d=pd.read_csv('sb/sel0.csv',low_memory=False);d=d[d.rmin.notna()]
com=d.M1.notna()|d.full_name.str.contains('/|^ *[0-9]+P',regex=True)&d.H.isna()
d['kind']=np.where(com,'comet',np.where(d['class']=='TJN','trojan','distant'))
d['V']=d[['Vbest','Vtot']].min(axis=1)
o=d[((d.kind=='distant')&(d.V<22))|((d.kind=='comet')&(d.V<21.8))|((d.kind=='trojan')&(d.V<21.6))].copy()
o['full_name']=o.full_name.str.strip()
o=o.rename(columns=dict(V='Vbest_pred',rmin='rmin_2014_20'))[['spkid','full_name','kind','class','H','a','e','i','q','rmin_2014_20','Vbest_pred','condition_code','data_arc','first_obs']].sort_values(['kind','Vbest_pred'])
for c in('a','e','i','q','rmin_2014_20','Vbest_pred'):o[c]=o[c].astype(float).round(4)
o.to_csv('../tess-moving-objects/gaia/c/KNOWN-OBJECTS.csv',index=False);print(o.groupby('kind').size(),(o.first_obs>'2020').groupby(o.kind).sum())
print(o[o.kind=='distant'].head(12).to_string())
