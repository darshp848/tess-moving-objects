from orb import *; sys.path.insert(0,'/home/user/tess-moving-objects/tools/b'); import archives as A
x=np.load(sys.argv[1]); lo,hi=float(sys.argv[2]),float(sys.argv[3]); O=orbits(x[None],J0+lo-10,J0+hi+10); out={}
for d in np.arange(lo,hi,200.):
    j=J0+d+100; s,sv=known.sun_state(j); el_=A.state_to_elements(O.at(j)[:,0]-s[0],(O.at(j+.5)[:,0]-O.at(j-.5)[:,0])-sv[0],j-2400000.5)
    try: L=A.exposures(el_,j-2400000.5-100,j-2400000.5+100)
    except Exception as e: print(d,e); continue
    for r in L: r['day']=r['mjd']+2400000.5-J0; out[r['archive']+r['image']]=r
    import collections; print(d,collections.Counter(r['archive'] for r in L),flush=True)
L=sorted(out.values(),key=lambda r:r['mjd']); json.dump(L,open(sys.argv[4],'w'))
for r in L:
    if r['archive']!='ps1': print(round(r['day'],2),Time(r['mjd'],format='mjd').iso[:16],r['archive'],r['image'][:48],r['filt'][:12],r['exptime'],round(r['ra'],3),round(r['dec'],3))
