import pandas as pd,numpy as np
s=pd.read_pickle('ssosrc.pkl');print(s[s.number_mp==0].denomination.sample(8,random_state=1).tolist())
o=pd.read_csv('/home/user/tess-moving-objects/gaia/c/DETECTION-COUNTS.csv');o=o[(o.kind=='distant')&(o.detected>=3)&(o.detected>4*o.chance_expected)].copy()
import re
o['num']=o.full_name.str.extract(r'^(\d+) ')[0].fillna(0).astype(int);o['prov']=o.full_name.str.extract(r'\((?:A/)?([^()]+)\)$')[0].str.lower().str.replace(' ','')
nums=set(s.number_mp)-{0};den=set(s.denomination.str.lower().str.replace(' ','').str.replace('_',''))
o['official']=[(n in nums and n>0) or (p in den) for n,p in zip(o.num,o.prov)]
print(len(o),o.official.sum());print(o[~o.official][['spkid','full_name','class','transits_expected','detected','G_med','V_med','r_min','orbit_ok_frac']].to_string());o.to_pickle('list.pkl')
