"""Item 4: injections of wrong dates and slow neighbours into the screen; place and motion of near rows; A1 at the epoch of peak3; own errors with 0.1 arcsec shared per night."""
import sys,json
from screen import *
R=sys.argv[2]; L=load(sys.argv[1]); o=json.load(open(HERE+'/ours.json'))
s=Scr(L); inj={}
for k in o:
    ob=psv_obs(read_psv(R+('/signal3_positions.psv' if k=='A1' else '/mpc-final/TMOA%02d.psv'%int(k[1:]))))
    row=lambda q:[(k+'inj%+d'%q,ob.jd[i]+q,np.degrees(ob.ra[i]),np.degrees(ob.dec[i]),ob.stn[i],None) for i in range(ob.n)]
    s.rows={}; table(s,'x',row(0)); a=np.array([np.hypot(r[5],r[6]) for r in s.rows[k]]); n0=int((a<30).sum())
    s.rows={}; table(s,'x',row(1)+row(-1)); m=len(s.rows.get(k,[])); f=0
    for r in s.rows.get(k,[]):
        q=-1 if '+1' in r[8] else 1; tt,oo,_=observer([r[1]+q],[r[4]]); i=[x[0] for x in L].index(k); p=radec(s.tab[i],TS,H,tt,oo,sun(tt))[0]; d=np.hypot(((np.radians(r[2])-p[0]+np.pi)%(2*np.pi)-np.pi)*np.cos(p[1]),np.radians(r[3])-p[1])*AS; f+=d<5+5*r[7]
    inj[k]=dict(n=ob.n,found_own=n0,own_max_arcsec=float(a.max()),shifted=2*ob.n,shifted_in_store=m,shifted_found=f); print(k,inj[k])
y=move(o['A1']['state'],o['A1']['epoch'],2458941.25); print('A1 at 2458941.25',elements(y,2458941.25))
# shared error: long axis at some dates
for k in ('A14','A11'):
    ob=psv_obs(read_psv(R+'/mpc-final/TMOA%02d.psv'%int(k[1:]))); f=fit(np.array(o[k]['state']),o[k]['epoch'],ob,shared=.1,itmax=20)
    t2,g,sg=tables([(k,f['y'],f['ep'],f['cov'])]); t1,g,s0=tables([(k,np.array(o[k]['state']),o[k]['epoch'],np.array(o[k]['cov']))]); 
    print(k,'chi2 shared',f['c']); 
    for yr,jd in ((1955,2435108.),(1980,2444239.),(2000,2451544.),(2010,2455197.),(2016,2457388.),(2023,2459945.),(2026,2461041.)): 
        a,b,_=observer([jd],['500']); i=[x[0] for x in L].index(k); p=radec(t2[0],TS,H,a,b,sun(a))[0]; q=radec(t1[0],TS,H,a,b,sun(a))[0]
        print('  ',yr,'1-sigma formal %.1f'%np.interp(jd,g,s0[0]),'shared %.1f'%np.interp(jd,g,sg[0]),'shift %.1f'%(np.hypot((p[0]-q[0])*np.cos(p[1]),p[1]-q[1])*AS))
json.dump(inj,open(HERE+'/injections.json','w'),default=float,indent=0)
