import sys,json,collections; from orb import *; import archives as A
X=np.load(sys.argv[1])['X']; el=elements(X[:1]); e1={q:float(el[q][0]) for q in ('a','e','i','node','peri')}; f=np.radians(el['f'][0]); E_=2*np.arctan(np.sqrt((1-e1['e'])/(1+e1['e']))*np.tan(f/2)); e1['M']=float(np.degrees(E_-e1['e']*np.sin(E_))%360); e1['epoch']=T0-2400000.5
print(e1); 
for m in (56500.,58340.,60000.): r,d,_=A.ephem(e1,np.array([m])); print(m,r,d,'own',[v[0,0] for v in sky(X[:1],[m],'geo')])
L=[]
for a in np.arange(float(sys.argv[2]),float(sys.argv[3]),400.):
    try: q=A.exposures(e1,a,min(a+400,float(sys.argv[3]))); L+=list(q); print(a,len(q),flush=True)
    except Exception as e: print(a,'failed',str(e)[:200],flush=True)
print(len(L),collections.Counter(str(x.get('archive')) for x in L)); json.dump(L,open(sys.argv[4],'w'),default=str); print(L[0] if L else '')
