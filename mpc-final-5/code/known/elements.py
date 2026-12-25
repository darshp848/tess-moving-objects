"""Size, shape and plane of A36 against every listed orbit, whatever its date. elements.py ORB.json MPC_DIR V4_CATALOGUE GIORGI_S1 OUT.json
Near: a within 3 %, e within 0.05, tilt within 0.5 deg, node within 1.5 deg (node only where the list gives one). Control: 136199 Eris' own row must match itself, and a planted row with our numbers moved by 0.3 au and 0.01 in e must be found."""
import sys,gzip,json,csv,numpy as np
o=json.load(open(sys.argv[1]))['A36']['el']; M=sys.argv[2]; out={}
def near(L,o,node=True):
    V=np.array([[np.nan if x is None else x for x in r[1:5]] for r in L],float); m=(abs(V[:,0]/o['a']-1)<.03)&(abs(V[:,1]-o['e'])<.05)&(abs(V[:,2]-o['i'])<.5)
    if node: m&=~(abs((V[:,3]-o['node']+180)%360-180)>1.5)
    return [L[k] for k in np.flatnonzero(m)]
def run(name,L,node=True):
    P=L+[('PLANTED',o['a']+.3,o['e']+.01,o['i']+.02,(o['node']+.3) if node else None)]; f=near(P,o,node); a=near(L,o,False); out[name]=dict(orbits=len(L),match=[x for x in f if x[0]!='PLANTED'],planted_found=any(x[0]=='PLANTED' for x in f),same_a_e_tilt_any_node=a); print(name,json.dumps(out[name])[:1500])
def mpc(f):
    L=[]
    for l in (gzip.open(f,'rt',encoding='latin1') if f.endswith('gz') else open(f,encoding='latin1')):
        try: L.append((l[166:194].strip() or l[:7],float(l[92:103]),float(l[70:79]),float(l[59:68]),float(l[48:57]),l[117:136].strip()))
        except ValueError: pass
    return L
for f in ('MPCORB.DAT.gz','DAILY.DAT','Distant.txt','Unusual.txt','NEA.txt'): run(f,mpc(M+'/'+f))
L=[]
for l in open(M+'/AllCometEls.txt',encoding='latin1'):
    try: q,e=float(l[30:39]),float(l[41:49]); L.append((l[102:158].strip(),q/(1-e) if e<1 else None,e,float(l[71:79]),float(l[61:69])))
    except ValueError: pass
run('AllCometEls.txt',L)
f=lambda s: float(s) if s.strip() else None; L=[]
for l in open(sys.argv[3]):
    if l[:3]=='GCT': L.append((l[:7]+' '+l[7:46].strip(),f(l[79:86]),f(l[95:101]),f(l[110:117]),None,'arc '+l[54:58]))
run('OrbitSift version 4 table (no node given)',L,False); print('gct i 30.5 to 31.6:',[x for x in L if x[3] and abs(x[3]-31.06)<.55]); out['gct_same_tilt']=[x for x in L if x[3] and abs(x[3]-31.06)<.55]
g=lambda s: float(s) if s not in ('',None) else None
run('Giorgi S1',[(r['catalogue_name'],g(r['a_au']),g(r['e']),g(r['i_deg']),g(r['node_deg'])) for r in csv.DictReader(open(sys.argv[4],encoding='utf8'))])
json.dump(out,open(sys.argv[5],'w'),indent=1)
