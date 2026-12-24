from bench_orb import *
U=[l.split('|') for l in open('a1.psv') if l.startswith('|')]; C=[dict(id='A1',use=[dict(t=u[5],ra=float(u[6]),de=float(u[7]),s=[float(u[8]),float(u[9])]) for u in U])]+json.load(open('nine.json'))
ts=['2019-02-01T00:00:00Z','2022-02-01T00:00:00Z','2027-01-01T00:00:00Z','2027-04-01T00:00:00Z','2027-07-01T00:00:00Z']; OUT={}
def psvall(cs,f):
    with open(f,'w') as h:
        h.write('provID|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat\n')
        for c in cs:
            for o in c['use']: h.write(f"{c['id']}|{o.get('stn','W84')}|{isot(o['t'])}|{o['ra']:.7f}|{o['de']:.7f}|{o['s'][0]:.4f}|{o['s'][1]:.4f}|Gaia3\n")
O={c['id']:run_o1(c['use']) for c in C}; json.dump({k:{q:(v.tolist() if hasattr(v,'tolist') else v) for q,v in rough(s).items()} for k,s in O.items()},open('guess_9.json','w')); psvall(C,'lay_9.psv')
P=[subprocess.Popen(['/opt/b/lay/bin/python','lay_run.py','lay_9.psv',f'lay_9_{n}.json',e,'guess_9.json']) for n,e in (('LA','cartesian'),('LK','bk_native'))]; [p.wait() for p in P]
LL={n:{k:dict(v,x=np.array(v['x']),C=np.array(v['C']).reshape(6,6)) for k,v in json.load(open(f'lay_9_{n}.json')).items()} for n in('LA','LK')}
def fo(u,k):
    r=run_fo(u,'nine')
    if r['used']<r['n'] or r['wrms']>3: r=run_fo(u,'nine',rough(O[k])); r['how']='started'
    return r
for c in C:
    use=c['use']; S={}
    for n,f in dict(O1=lambda:O[c['id']],O2=lambda:run_o2(use),FO=lambda:fo(use,c['id']),LA=lambda:LL['LA'][c['id']],LK=lambda:LL['LK'][c['id']]).items():
        try:
            s=f()
            if s.get('flag'): print(c['id'],n,'flag',s['flag']); continue
            S[n]=s
        except Exception as e: print(c['id'],n,'FAIL',repr(e)[:100])
    b=c.get('orb',{}).get('barycentric',{}) or {}
    ep0=S['O1']['ep']; P0,V0=places(S['O1'],ts); r={}
    for n,s in S.items():
        s['use']=0; X=o1.orbit(s['x'],s['ep'],min(ep0,s['ep'])-1,max(ep0,s['ep'])+1)(ep0)[0]; e=o1.elements(X,ep0); E=o1.elerr(s['x'],s['C'],s['ep']); p=o1.sky(s['x'],s['ep'],*o1.observer([isot(o['t']) for o in use],[o.get('stn','W84') for o in use]))[0]; q=o1.diff([o['ra'] for o in use],[o['de'] for o in use],p[:,0],p[:,1]); c2=float(((q/np.array([o['s'] for o in use]))**2).sum()); P,V=places(s,ts); d=o1.diff(P[:,0],P[:,1],P0[:,0],P0[:,1])
        r[n]=dict(chi2=round(c2,2),n=2*len(use),used=s.get('used'),how=s.get('how','auto'),**{k:round(float(e[k]),6) for k in 'aeiq'},sd={k:float('%.2g'%E[k][1]) for k in 'aeiq'},dist_arcsec=np.hypot(*d.T).round(3).tolist(),sig_major=[round(float(np.sqrt(np.linalg.eigvalsh(v)[1])),3) for v in V],nsig=[round(float(np.sqrt(max(0,z@np.linalg.solve(v+w+1e-8*np.eye(2),z)))),2) for z,v,w in zip(d,V,V0)])
    OUT[c['id']]=r; print(c['id'],'epoch',ep0)
    for n,v in r.items(): print('  ',n,{k:v[k] for k in v if k!='n'})
    json.dump(OUT,open('res_nine.json','w'),indent=0)
