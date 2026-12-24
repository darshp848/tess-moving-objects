"""a1_elements.json: elements of A1 from the final 11-image orbit, and a check against the 11 measured places.
DE440S=<de440s.bsp> python3 elements.py peak3_final.json   (orbit_lead.py is results/followup/code/peak3_final/orbit.py of branch lead, file path changed)"""
import sys,json,numpy as np; from orbit_lead import *
J=json.load(open(sys.argv[1])); E=J['orbit']['elements_heliocentric']; ep=J['orbit']['epoch_jd_tdb']; O=J['observations']; mu=GM[10]
n=np.degrees(np.sqrt(mu/E['a']**3)); ec=np.radians(84381.448/3600); R=np.array([[1,0,0],[0,np.cos(ec),-np.sin(ec)],[0,np.sin(ec),np.cos(ec)]])
def state(t):
    a,e=E['a'],E['e']; M=np.radians(E['M']+n*(t-ep)); u=M
    for _ in range(50): u=u-(u-e*np.sin(u)-M)/(1-e*np.cos(u))
    i,N,w=[np.radians(E[k]) for k in('i','node','peri')]; b=np.sqrt(1-e*e); r=a*(1-e*np.cos(u)); q=np.array([a*(np.cos(u)-e),a*b*np.sin(u)]); v=np.sqrt(mu*a)/r*np.array([-np.sin(u),b*np.cos(u)])
    P=np.array([[np.cos(N)*np.cos(w)-np.sin(N)*np.sin(w)*np.cos(i),-np.cos(N)*np.sin(w)-np.sin(N)*np.cos(w)*np.cos(i)],[np.sin(N)*np.cos(w)+np.cos(N)*np.sin(w)*np.cos(i),-np.sin(N)*np.sin(w)+np.cos(N)*np.cos(w)*np.cos(i)],[np.sin(w)*np.sin(i),np.cos(w)*np.sin(i)]]); return R@P@q,R@P@v
mjd=np.array([o['mjd_mid_utc'] for o in O]); jd,OB=setup(mjd); ra=np.array([o['ra_deg'] for o in O]); de=np.array([o['dec_deg'] for o in O]); cd=np.cos(np.radians(de))
s,v=state(ep); a,b=S[0,10].compute_and_differentiate(ep); x=np.r_[s+a/AU,v+b/AU]
full=pred(x,jd,OB); two=[]
for t,q in zip(jd,OB):
    lt=.24
    for _ in range(5): d=state(t-lt)[0]+pos(10,t-lt)-q; r=np.sqrt(d@d); lt=r/c
    two.append((np.degrees(np.arctan2(d[1],d[0]))%360,np.degrees(np.arcsin(d[2]/r)),r))
two=np.array(two); dif=lambda p:np.c_[(ra-p[:,0])*cd*3600,(de-p[:,1])*3600]; A,B=dif(full),dif(two)
sg=np.array([[o['sigma_ra_cosdec_arcsec'],o['sigma_dec_arcsec']] for o in O]); chi=float(((A/sg)**2).sum()); rms=lambda z:round(float(np.sqrt((z**2).sum(1).mean())),3)
MD='| Around the Sun | 45.6869 | 0.16362 | 27.87784 | 38.2118 | 98.6450 | 159.580 | -53.757 |'
out=dict(object='A1',frame='heliocentric, ecliptic and equinox J2000',a_au=E['a'],e=E['e'],i_deg=E['i'],node_deg=E['node'],peri_deg=E['peri'],M0_deg=round(E['M']%360,7),n_deg_per_day=round(float(n),10),epoch_jd_tdb=ep,formal_sigma=J['orbit']['formal_sigma'],
 source=dict(file='results/followup/peak3_final.json, branch lead: orbit.elements_heliocentric (same orbit, more digits)',line_in_peak3_final_md=MD,line_columns='a (au), e, i, q (au), node, peri, M (deg)',epoch_line='Epoch JD 2458941.25 TDB, ecliptic J2000.',M_note='The source gives M = -53.7567381; 360 was added.',n_note='n = sqrt(GM_Sun / a^3), GM_Sun from the orbit code (DE440), computed here'),
 check=dict(what='measured minus computed place, arcsec, East and North, seen from W84 with light time',full_model=dict(how='elements turned into a state at the epoch, then Sun, planets, Moon and Pluto from DE440s, as in the source',rms_arcsec=rms(A),largest_arcsec=round(float(np.hypot(*A.T).max()),3),chi2=round(chi,2),numbers=22),
  two_body=dict(how='the elements alone, a fixed ellipse around the Sun, no planets',rms_arcsec=rms(B),largest_arcsec=round(float(np.hypot(*B.T).max()),3)),
  places=[dict(image=o['image'],utc_mid=o['utc_mid'],measured=[o['ra_deg'],o['dec_deg']],computed_full=[round(float(z),7) for z in f[:2]],diff_full=[round(float(z),3) for z in p],diff_two_body=[round(float(z),3) for z in q],diff_in_source=o['residual_E_N_arcsec']) for o,f,p,q in zip(O,full,A,B)]))
json.dump(out,open('../a1_elements.json','w'),indent=1); print(json.dumps({k:v for k,v in out.items() if k!='check'})[:900]); print(out['check']['full_model'],out['check']['two_body']); [print(p['image'],p['diff_full'],p['diff_two_body'],p['diff_in_source']) for p in out['check']['places']]
