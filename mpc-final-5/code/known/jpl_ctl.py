"""Controls and distant bodies at JPL. jpl_ctl.py POS HZ OUT mode    mode a: first pass of all kinds at the place of asteroid 81298 (must come back). mode b: two-pass TNO+CEN at Eris (must come back) and within 1 deg of our place; comets within 1 deg."""
import sys,json,time
src=open(sys.path[0]+'/jpl_first.py').read(); a=sys.argv[1:]; sys.argv=['x',a[0],a[4],a[2]]; exec(src.split('\nfor n in IDX:')[0]); H=json.load(open(a[1])); mode=a[3]; res={}
def two(u,s,ra,de,hw,**x):
    r1,d1=sx(ra,de); r=get('https://ssd-api.jpl.nasa.gov/sb_ident.api',{'mpc-code':s,'obs-time':u[:19].replace('T','_'),'mag-required':'false','two-pass':'true','suppress-first-pass':'true','fov-ra-center':r1,'fov-dec-center':d1,'fov-ra-hwidth':hw,'fov-dec-hwidth':hw,**x})
    if r is None: return None
    j=r.json(); F=j.get('fields_second',[])
    if j.get('error') or not F and 'no matching' not in str(j.get('warning')): return dict(odd=str(j)[:300])
    return [(q[0],round(float(np.linalg.norm(core.unit(ang(q[1],15),ang(q[2],1))-core.unit(ra,de))*core.AS),1),q[-2],q[-1]) for q in j.get('data_second_pass',[])]
for p in A:
    d=p['utc_mid']; h=H['A36 '+d]; R=res[d]={}; u,s,ra,de=d,p['stn'],p['ra_deg'],p['dec_deg']
    if mode=='a':
        b=h['81298']; L=first(u,s,b[0],b[1],.02); R['81298']=None if L is None else ([(q[0],round(q[1],1)) for q in L if '81298' in q[0]] or 'NOT RETURNED')
    else:
        e=h['136199 Eris']; R['eris']=two(u,s,e[0],e[1],.05,**{'sb-class':'TNO,CEN'}); R['tno_cen_1deg']=two(u,s,ra,de,1,**{'sb-class':'TNO,CEN'}); R['comets_1deg']=two(u,s,ra,de,1,**{'sb-kind':'c'})
    json.dump(res,open(a[2],'w'),indent=1); print(d,R,flush=True)
