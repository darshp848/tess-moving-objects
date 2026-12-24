"""Cut the records to sparse arcs (fixed seed), get JPL's places for every date used. Writes cases.json."""
import json,random,datetime as D,urllib.request,urllib.parse,time,numpy as np
T=lambda s:D.datetime.fromisoformat(s.rstrip('Z')); d=json.load(open('objects.json')); R=random.Random(4711)
g=lambda o,*k:next((o[q] for q in k if o.get(q) not in(None,'')),None)
def hz(des,ts,c='W84'):
    out=[]
    for i in range(0,len(ts),45):
        jd=[2451544.5+(T(t)-D.datetime(2000,1,1)).total_seconds()/86400 for t in ts[i:i+45]]
        p=dict(format='text',COMMAND=f"'{des};'" if des.isdigit() else f"'DES={des};'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER=f"'{c}@399'",TLIST=' '.join(f"'{j:.8f}'" for j in jd),TLIST_TYPE="'JD'",TIME_TYPE="'UT'",QUANTITIES="'1,36'",ANG_FORMAT="'DEG'",CSV_FORMAT="'YES'",EXTRA_PREC="'YES'")
        for a in range(4):
            try: s=urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(p),timeout=60).read().decode(); s.index('$$SOE'); break
            except Exception as e: time.sleep(4); 
        L=[l.split(',') for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]; assert len(L)==len(jd),(des,len(L),len(jd))
        out+=[[float(l[3]),float(l[4]),float(l[5]),float(l[6])] for l in L]
    return out
F=['2027-01-01T00:00:00','2027-04-01T00:00:00','2027-07-01T00:00:00']; C=[]
for des,v in d.items():
    O=sorted([dict(t=g(o,'obstime','obsTime'),ra=float(o['ra']),de=float(o['dec']),s=[float(g(o,'rmsra','rmsRA') or .1),float(g(o,'rmsdec','rmsDec') or .1)]) for o in v['obs']],key=lambda o:o['t'])
    ts=[o['t'] for o in O]+F; J=hz(des,ts)
    for o,j in zip(O,J): o['jpl']=j[:2]; o['u']=j[2:]
    fut=[dict(t=t,jpl=j[:2],u=j[2:]) for t,j in zip(F,J[len(O):])]
    N={}
    for i,o in enumerate(O): N.setdefault(o['t'][:10],[]).append(i)
    K=sorted(N); y=lambda k:T(k).timestamp()/3.15576e7
    for arc,(n,lo,hi) in dict(L=(8,4.5,8.),M=(6,1.5,2.6),S=(5,.8,2.2)).items():
        got=set()
        for rep in range(2):
            for _ in range(4000):
                a=R.choice(K); W=[k for k in K if 0<=y(k)-y(a)<=hi]
                if len(W)<n: continue
                s=tuple(sorted(R.sample(W,n))); L=y(s[-1])-y(s[0])
                seas=sorted(y(k) for k in s); ns=1+sum(b-a_>.35 for a_,b in zip(seas,seas[1:]))
                if L<lo or s in got or (arc=='S' and ns!=2) or ns<2: continue
                got.add(s); use=[i for k in s for i in sorted(R.sample(N[k],min(len(N[k]),R.choice([1,2]))))]
                rest=[i for k in K if k not in s for i in N[k][:1]]; rest=sorted(R.sample(rest,min(12,len(rest))))
                C.append(dict(id=f'{des.replace(" ","")}_{arc}{rep}',des=des,arc=arc,years=round(L,2),nights=n,use=[O[i] for i in use],left=[O[i] for i in rest],fut=fut)); break
    print(des,[c['id']+f" {c['years']}" for c in C if c['des']==des],'max JPL 3s',max(max(j[2:]) for j in J),flush=True); time.sleep(.5)
json.dump(C,open('cases.json','w')); print(len(C))
