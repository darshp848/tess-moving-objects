# elements and position on several dates against MPCORB, JPL comets, supplement
from orb import *; sys.path.insert(0,'/home/user/tess-moving-objects/tools/b'); import archives as A, gzip, math
f=np.load('j21.npy'); e=el(f); X0=np.load('j21_x.npy'); print({k:'%.4f +- %.4f'%(np.median(v),v.std()) for k,v in e.items()})
R=[]; num=lambda s: float(s) if s.strip() else np.nan
import datetime
def ep(s):
    c=lambda a:int(a) if a.isdigit() else ord(a)-55
    return Time(f'{c(s[0])}{s[1:3]}-{c(s[3]):02d}-{c(s[4]):02d}').mjd
C0={}; raw=gzip.open(known.CACHE/'MPCORB.DAT.gz','rt',errors='replace').read().split('\n'); i0=[i for i,l in enumerate(raw) if l.startswith('-----')][0]+1; tot=0
for l in raw[i0:]:
    if len(l)<160: continue
    tot+=1
    try: a_=float(l[92:103]); e_=float(l[70:79])
    except ValueError: continue
    if a_*(1+e_)<6.5 or a_*(1-e_)>9.5: continue
    k=l[20:25]; C0.setdefault(k,ep(k)); R.append((l[166:194].strip(),a_,e_,num(l[59:68]),num(l[48:57]),num(l[37:46]),num(l[26:35]),C0[k],l[8:13]))
n1=len(R); c=json.load(open(known.CACHE/'comets.json')); 
for r in c['data']:
    d=dict(zip(c['fields'],r)); 
    try: q,e_=float(d['q']),float(d['e']); tp=float(d['tp'])-2400000.5
    except (TypeError,ValueError): continue
    if e_>=1: e_=.99999
    a_=q/(1-e_); 
    if q>9.5 or a_*(1+e_)<6.5: continue
    R.append((d['full_name'].strip(),a_,e_,float(d['i']),float(d['om']),float(d['w']),0.,tp,'comet'))
n2=len(R)-n1
for q in json.load(open('../sd/supp.json')):
    if q.get('M') is None or q.get('epoch') is None or q.get('node') is None or not 0<=q['e']<1 or q['a']*(1+q['e'])<6.5 or q['a']*(1-q['e'])>9.5: continue
    R.append((q['name'],q['a'],q['e'],q['i'],q['node'],q['peri'],q['M'],q['epoch']-2400000.5,q['src'][:12]))
print('MPCORB lines',tot,'checked',n1,'comets',n2,'supplement',len(R)-n1-n2)
DT=[J0-2400000.5+d for d in (0,1125,1160,2950)]; me=[sky(X0[None],[obs(m,'geo')],4.)[0][:,0] for m in DT]; S=[]
for r in R:
    v=[]
    for m,p in zip(DT,me):
        try: q=A.ephem(dict(zip(('a','e','i','node','peri','M','epoch'),r[1:8])),[m]); u=known.sky2unit(np.array([q[0][0]]),np.array([q[1][0]]))[:,0]; w_=known.sky2unit(np.array([p[0]]),np.array([p[1]]))[:,0]; v.append(math.degrees(math.acos(min(1,u@w_))))
        except Exception: v.append(999)
    S.append(v)
S=np.array(S); print('dates',[Time(m,format='mjd').iso[:10] for m in DT],'our places',[tuple(p.round(3)) for p in me])
for j in range(4): o=np.argsort(S[:,j])[:4]; print(Time(DT[j],format='mjd').iso[:10],[(R[i][0],S[i].round(1).tolist(),'a %.1f e %.2f i %.1f'%R[i][1:4]) for i in o])
o=np.argsort(S.max(1))[:6]; print('smallest worst distance over the dates',[(R[i][0],S[i].round(1).tolist()) for i in o])
h=lambda i,n:np.array([np.sin(np.radians(i))*np.sin(np.radians(n)),-np.sin(np.radians(i))*np.cos(np.radians(n)),np.cos(np.radians(i))]); p=h(12.445,56.645); D=sorted((abs(r[1]/8.795-1)*3+abs(r[2]-.177)*3+np.degrees(np.arccos(min(1,h(r[3],r[4])@p)))/3,r[0],r[1:6]) for r in R)[:5]; print('nearest in elements',D)
