from common import *
import collections
Q=json.load(open(D+'sia_all.json')); E={}
for q in Q:
    if q.get('prodtype')=='image': E[q['obs_id'],q['proctype']]=(q['date_obs'][:16],q['obs_bandpass'],q['instrument_name'],float(q['s_ra']),float(q['s_dec']),q['project_code'],q['object'][:18])
c=collections.Counter((v[0][:7],v[2],v[1],k[1]) for k,v in E.items())
for k,v in sorted(c.items()): print(k,v,end='; ')
print()
m0=58609.85
for k,v in sorted(E.items(),key=lambda t:t[1]):
    if '2018-06'<v[0]<'2020-08' and k[1]=='InstCal': print(k[0],v)
