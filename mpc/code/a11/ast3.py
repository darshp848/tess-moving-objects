from ast2 import *; import os
n='c4d_140813_095040'
j=[]
for k in range(12):
    j=sky_b(n,dict(LIST)[n])
    if j: break
    time.sleep(8)
c=sorted([q for q in j if 16.5<float(q['VMag (mag)'])<21.8 and float(list(q.values())[6])<1.],key=lambda q:float(q['VMag (mag)'])); print(len(j),len(c),flush=True); J=[]
for q in c:
    if len(J)>=5: break
    try: num=q.get('Num'); h=places((str(num)+';') if num else 'DES='+q['Name']+';',[K[n]['mjd_mid']],'1,3')[0]; ra,de,vE,vN=map(float,h[3:7]); L=[e for e in f.list_exposures(ra,de,('ls-dr11','ls-dr10')) if e['name']==n]
    except Exception as e: print(repr(e)[:100]); continue
    if not L: continue
    f.ccd(L[0]['lay'],L[0]['id']); f.gaia(ra,de); J.append((n,'%s %s'%(num,q['Name']),L[0],ra,de,vE,vN,float(q['VMag (mag)']))); print(J[-1][1],L[0]['id'],flush=True)
O=[meas(a) for a in J]; json.dump(O,open(S+'a11/ast3.json','w'),indent=1,default=float); [print({k:(round(float(v),3) if isinstance(v,(float,np.floating)) else v) for k,v in o.items()}) for o in O]
