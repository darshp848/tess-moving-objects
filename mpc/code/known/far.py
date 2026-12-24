"""JPL sb_ident at each night: all Centaurs and trans-Neptunian objects within 1 degree of the place, and all comets, seen from W84. This class filter answers in 3 s; the full asteroid list takes minutes."""
import json,sys; sys.argv=[sys.argv[0],sys.argv[1],(sys.argv+[''])[2],'far']; import re
src=open('jpl.py').read().split('out=json')[0]; exec(src)
out=json.load(open(S+f'known/far_{k}.json')) if sys.argv[2] else []
out=[r for r in out if r['night'] not in T]
for nt,(m,ra,de,n) in sorted(T.items()):
    row=dict(night=nt,mjd=m)
    for kind,ex in (('far',{'sb-class':'CEN,TNO'}),('comet',{'sb-kind':'c'})):
        q={'mpc-code':'W84','obs-time':Time(m,format='mjd').strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':hm(ra/15),'fov-dec-center':('M' if de<0 else '')+hm(abs(de)),'fov-ra-hwidth':'%.4f'%(1/np.cos(np.radians(de))),'fov-dec-hwidth':'1.0','two-pass':'true','suppress-first-pass':'true',**ex}
        r=ask('https://ssd-api.jpl.nasa.gov/sb_ident.api',q,60)
        if isinstance(r,(tuple,str)): row[kind]='no answer '+str(r)[:80]; continue
        j=r.json(); d=j.get('data_second_pass'); row[kind]=sorted([(float(v[5]),v[0].strip(),v[6],v[7],v[8]) for v in d])[:3] if d else ('0' if j.get('warning')=='no matching records' or j.get('n_second_pass')==0 else 'no list '+str(j)[:200]); row[kind+'_n']=len(d or [])
    out.append(row); print(json.dumps(row)[:330],flush=True); json.dump(out,open(S+f'known/far_{k}.json','w'),indent=1)
