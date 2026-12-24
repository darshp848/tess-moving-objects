"""s21_near.py CHAIN : known objects by elements (MPCORB) near the fitted orbit, and JPL sb_ident at the path on five dates."""
import s21_orb as orb,sys,gzip,json,requests,numpy as np
P=np.load(orb.W+sys.argv[1])[::5]
def ecl(p):
    s=orb.state(p); i=int(round(orb.T0-orb.TG[0])); from archives import state_to_elements
    return state_to_elements(s[:3]-orb.PG[i,0],s[3:]-(orb.PG[i+1,0]-orb.PG[i-1,0])/2,orb.T0-2400000.5-1/p[4]/orb.link.C)
if __name__=='__main__':
    L=[ecl(p) for p in P[:300]]; E={k:np.array([l[k] for l in L]) for k in L[0]}
    for k,v in E.items(): print(k,'%.4f +- %.4f'%(np.median(v),v.std()))
    m={k:float(np.median(v)) for k,v in E.items()}; f=sys.argv[2]; rows=[]
    pole=lambda i,O:np.array([np.sin(i)*np.sin(O),-np.sin(i)*np.cos(O),np.cos(i)]); h=pole(*np.radians([m['i'],m['node']]))
    with gzip.open(f,'rt',encoding='latin1') as g:
        for l in g:
            try: w,O,i,e,a=[float(l[p:q]) for p,q in ((37,46),(48,57),(59,68),(70,79),(92,103))]
            except ValueError: continue
            if a*(1+e)<8: continue
            d=np.degrees(np.arccos(np.clip(h@pole(*np.radians([i,O])),-1,1))); rows.append((d,l[166:194].strip(),a,e,i,O,w,l[8:13],a*(1-e)))
    rows.sort(); print(len(rows),'orbits; nearest orbit planes (deg, name, a e i node peri H q):')
    for r in rows[:15]: print(r)
