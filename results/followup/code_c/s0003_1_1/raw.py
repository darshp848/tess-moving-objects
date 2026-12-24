"""raw.py FIT_OR_CLOUD : every CSV and JSON of the SkyDex clone and table S1 of Zenodo 25157200, read as data: (1) rows with node and i near ours, (2) rows with RA, Dec and a time near our path."""
import sys,csv,glob; from pk import *
csv.field_size_limit(10**9); z=np.load(W+sys.argv[1]); NP=sys.argv[1].endswith('npy'); P=z if NP else z['p'][None]; E=[state(q)['el'] for q in P[:300]]; I=np.array([[e['i'],e['node']] for e in E]); T=np.arange(2453010.5,2461390.5,2.); p0=P[np.argsort(els(P[:300])['r'])[len(P[:300])//2]]; s=sky(p0,[(t,geo(t)) for t in T])[:,:,0]; U_=link.unit(s[:,0],s[:,1])
low=lambda r:{str(k).lower():v for k,v in r.items() if k}
def f(r,ks):
    for k in ks:
        try: return float(r[k])
        except (KeyError,TypeError,ValueError): pass
H=[];Q=[];n=m=nf=0; lim=3.0 if NP else .5
def rows(o):
    if isinstance(o,dict):
        yield o
        for v in o.values(): yield from rows(v)
    elif isinstance(o,list):
        for v in o: yield from rows(v)
fs=glob.glob('/home/user/macrogrants/skydex/**/*.csv',recursive=True)+glob.glob('/home/user/macrogrants/skydex/**/*.json',recursive=True); big=0
for g in fs:
    if os.path.getsize(g)>2.5e7: big+=1; continue
    nf+=1
    try:
        with open(g,encoding='utf8',errors='replace') as h: 
            for r in (csv.DictReader(h) if g.endswith('csv') else rows(json.load(h))):
                r=low(r); i=f(r,('i_deg','i','inc_deg','incl_deg','inclination','inclination_deg','inc')); O=f(r,('node_deg','node','omega_deg','om','raan_deg','long_node_deg','lon_node_deg'))
                if i is not None and O is not None:
                    n+=1; d=np.hypot(((I[:,1]-O+180)%360-180)*np.sin(np.radians(i)),I[:,0]-i).min()
                    if d<lim*.3+.2: H.append((round(float(d),2),f(r,('a_au','a','a_bary_au')),f(r,('e',)),i,O,f(r,('argp_deg','peri_deg','peri','w','arg_peri_deg')),f(r,('m_deg','mean_anomaly_deg','m')),list(r.values())[0],g[36:][-70:]))
                ra=f(r,('ra_deg','ra','ra_epoch_deg')); de=f(r,('dec_deg','dec','dec_epoch_deg')); t=f(r,('mjd','mjd_utc','mjd_mid','epoch_mjd_tdb','epoch_mjd','obs_mjd','jd','jd_utc','jd_tdb'))
                if None not in (ra,de,t):
                    m+=1; t+=2400000.5*(t<1e5)
                    if T[0]<t<T[-1]:
                        k=int((t-T[0])//2); u=U_[k]+(U_[k+1]-U_[k])*(t-T[k])/2 if k+1<len(T) else U_[k]; d=np.degrees(np.arccos(np.clip(link.unit(ra,de)@u/np.linalg.norm(u),-1,1)))
                        if d<(.6 if NP else .03): Q.append((round(float(d)*3600),t,ra,de,list(r.values())[:2],g[-70:]))
    except Exception: pass
print('files',nf,'too large and skipped',big,'rows with orbits',n,'rows with place and time',m); H.sort(key=lambda h:h[0]); [print('orbit',h) for h in H[:14]]; [print('place',q) for q in sorted(Q,key=lambda q:q[0])[:12]]
