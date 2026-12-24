"""Distances and absolute magnitudes by date; GCT and Sky-Hunt lists by plane. extra.py ORBIT.json GCT.csv SKYHUNT.csv"""
from lib import *
x,c,ep=load(sys.argv[1]); X=np.vstack([x,x]); O=orbit.Orbits(X,np.full(2,ep),2454900.,2461500.,h=8.)
for n,m,v in (('CFHT r',55178.77,23.15),('CFHT z',55178.77,22.75),('ZTF r 18/19',58425,22.0),('ZTF r 19/20',58780,22.07),('ZTF r 20',58910,21.92),('ZTF r 20/21',59230,21.94),('ZTF r 21/22',59525,22.25),('CFHT u',59202.5,23.8),('today',61398.7,None)):
    j,o=observer(m); U,d,r=O.seen(float(j),o); s=known.sun_state(float(j))[0][0]; so=np.linalg.norm(o-s); a=np.degrees(np.arccos((r[0]**2+d[0]**2-so**2)/(2*r[0]*d[0]))); print(n,m,'r %.2f delta %.2f phase %.1f'%(r[0],d[0],a),'' if v is None else 'mag %.2f reduced to 1 au, no phase term: %.2f'%(v,v-5*np.log10(r[0]*d[0])))
D=draw(x,c,3); h=known.sun_state(ep); el={k:float(v[0]) for k,v in orbit.elements(D[:,:3]-h[0][0],D[:,3:]-h[1][0]).items()}; pole=lambda i,O:np.array([np.sin(np.radians(i))*np.sin(np.radians(O)),-np.sin(np.radians(i))*np.cos(np.radians(O)),np.cos(np.radians(i))]); p0=pole(el['i'],el['node'])
for f in sys.argv[2:]:
    q=[]
    for r in csv.DictReader(open(f)):
        try: q.append((round(float(np.degrees(np.arccos(min(1,pole(float(r['i_deg']),float(r['node_deg']))@p0)))),2),r.get('id') or r.get('name'),r['a_au'],r['e'],r['i_deg'],r['node_deg'],r['peri_deg']))
        except (ValueError,KeyError): pass
    print(os.path.basename(f),len(q),'orbits; nearest planes',sorted(q)[:4])
