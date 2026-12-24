import sys,re,csv,io,json,collections; sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
import numpy as np,pickle
import archives as A
from search import followup as f, orbit
h,S=pickle.load(open('orbit.pkl','rb')); C=f.Cloud(S,300,-220,220); m0=C.T0-2400000.5; el=S['el']
seen={}
for k in range(0,len(el['a']),len(el['a'])//10):
    X=S['helio'][k]; e=A.state_to_elements(X[:3],X[3:],S['jd'][k]-2400000.5)
    try: r=A.exposures(e,m0-90,m0+90)
    except Exception as q: print('ssois',str(q)[:80]); continue
    for x in r: seen[x['archive'],x['image']]=x
print('SSOIS +-90 d, 10 orbits:',collections.Counter(k[0] for k in seen)); 
for k,x in sorted(seen.items(),key=lambda q:q[1]['mjd']):
    if k[0]!='ztf': print(k,round(x['mjd']-m0,2),x['filt'],x['exptime'],x['ra'],x['dec'])
rows=set()
for d in range(-60,61,10):
    ra,de,L,W=C.middle(m0+d)
    try: s=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS=f'{ra:.5f},{de:.5f}',SIZE='0.25'),timeout=90).text
    except Exception as q: print('datalab',d,str(q)[:80]); continue
    n=re.findall(r'(?:c4d|k4m|ksb)_\d{6}_\d{6}',s); rows|=set(n); print('datalab day',d,'region',round(L,1),'exposures any date',len(set(n)),sorted(x for x in set(n) if x[4:8] in('1810','1811','1812','1901','1902')))
