"""Parts (b) real positions and (c) JPL places plus known noise. Usage: runbc.py b|c nproc. Saves partial results."""
import sys
from bench_orb import *; from multiprocessing import Pool; import random
part=sys.argv[1]; C=json.load(open('cases.json'))
if part=='c':
    D=[]
    for rep in range(2):
        for c in C:
            r=np.random.default_rng([99,rep,len(D)]); u=[]
            for o in c['use']:
                n=r.normal(0,.05,2)/3600; u.append(dict(o,ra=o['jpl'][0]+n[0]/np.cos(np.radians(o['jpl'][1])),de=o['jpl'][1]+n[1],s=[.05,.05]))
            D.append(dict(c,id=c['id']+f'_n{rep}',use=u))
    C=D
def one(a):
    k,c=a; u=c['use']; o={}
    def go(n,f):
        t=time.time()
        try: r=f(); r.update(sec=round(time.time()-t,2)); o[n]=r
        except Exception as e: o[n]=dict(fail=repr(e)[:150])
    go('O1',lambda:run_o1(u)); w=f'{part}{os.getpid()}'
    go('FO',lambda:run_fo(u,w)); f=o['FO']; o['FOauto']=dict(ok='fail' not in f and f['used']==f['n'] and f['wrms']<3)
    if not o['FOauto']['ok']: go('FO',lambda:run_fo(u,w,None,9999999)); o['FO']['how']='no outlier cut'
    if k%(3 if part=='b' else 9)==0: go('O2',lambda:run_o2(u))
    o['rough']=rough(o['O1']); return c['id'],{n:{q:(v.tolist() if isinstance(v,np.ndarray) else v) for q,v in r.items()} for n,r in o.items()}
def ev(a):
    c,S=a; ts=[o['t'] for o in c['left']+c['fut']]; tr=np.array([o['jpl'] for o in c['left']+c['fut']]); out={}
    for n in ('O1','O2','FO','LA','LK'):
        s=S.get(n)
        if s is None: continue
        if 'fail' in s or s.get('flag') or (n=='FO' and (s['used']<s['n'] or s['wrms']>3)): out[n]=dict(fail=s.get('fail') or f"flag {s.get('flag')} used {s.get('used')}/{s.get('n')} wrms {s.get('wrms')}"); continue
        s=dict(s,x=np.array(s['x']),C=np.array(s['C']).reshape(6,6))
        try:
            P,V=places(s,ts); d=o1.diff(P[:,0],P[:,1],tr[:,0],tr[:,1]); m2=[float(q@np.linalg.solve(v+1e-10*np.eye(2),q)) for q,v in zip(d,V)]; pu=o1.sky(s['x'],s['ep'],*o1.observer([isot(o['t']) for o in c['use']],['W84']*len(c['use'])))[0]; r=o1.diff([o['ra'] for o in c['use']],[o['de'] for o in c['use']],pu[:,0],pu[:,1]); e=o1.elements(s['x'],s['ep']); c2=float(((r/np.array([o['s'] for o in c['use']]))**2).sum())
            if c2>9*2*len(c['use']): out[n]=dict(fail=f'wrong orbit, chi2 {c2:.0f}'); continue
            out[n]=dict(chi2=float(((r/np.array([o['s'] for o in c['use']]))**2).sum()),d=d.round(5).tolist(),m2=m2,sig=[np.sqrt(np.maximum(np.linalg.eigvalsh(v),0)).round(5).tolist() for v in V],el={q:float(e[q]) for q in 'aeiq'},ep=s['ep'],sec=s.get('sec',0),S=(c2+len(c['use']))/(2*len(c['use'])-6),how=s.get('how','auto'))
        except Exception as x: out[n]=dict(fail=repr(x)[:150])
    return dict(id=c['id'],arc=c['arc'],des=c['des'],nobs=len(c['use']),nleft=len(c['left']),u=[o['u'] for o in c['left']+c['fut']],t=ts,res=out)
def psvall(cs,f):
    with open(f,'w') as h:
        h.write('provID|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat\n')
        for c in cs:
            for o in c['use']: h.write(f"{c['id']}|{o.get('stn','W84')}|{isot(o['t'])}|{o['ra']:.7f}|{o['de']:.7f}|{o['s'][0]:.4f}|{o['s'][1]:.4f}|Gaia3\n")
if __name__=='__main__':
    T=lambda:time.strftime('%H:%M:%S'); f=f'st_{part}.json'; S=json.load(open(f)) if os.path.exists(f) else {}; stage=sys.argv[3]
    if stage=='fit':
        with Pool(int(sys.argv[2])) as p:
            for i,(k,o) in enumerate(p.imap_unordered(one,[(k,c) for k,c in enumerate(C) if c['id'] not in S])):
                S[k]=o; json.dump(S,open(f,'w'))
                if i%8==0: print(i,'/',len(C),T(),{n:v.get('fail') or (v.get('sec'),v.get('how')) for n,v in o.items() if n in('O1','O2','FO')},flush=True)
    if stage=='lay':
        json.dump({k:v['rough'] for k,v in S.items()},open(f'guess_{part}.json','w')); P=[]
        for n,e in (('LA','cartesian'),('LK','bk_native'))[:2 if part=='b' else 1]:
            g=f'lay_{part}_{n}.json'; old=json.load(open(g)) if os.path.exists(g) else {}; need=[c for c in C if c['id'] not in old]
            if not need: continue
            psvall(need,f'lay_{part}{n}.psv'); P.append((g,old,subprocess.Popen(['/opt/b/lay/bin/python','lay_run.py',f'lay_{part}{n}.psv',g+'.new',e,f'guess_{part}.json'])))
        for g,old,p in P: p.wait(); old.update(json.load(open(g+'.new'))); json.dump(old,open(g,'w'))
    if stage=='eval':
        for n in('LA','LK'):
            if os.path.exists(f'lay_{part}_{n}.json'):
                for k,v in json.load(open(f'lay_{part}_{n}.json')).items(): S[k][n]=v
        with Pool(int(sys.argv[2])) as p: R=p.map(ev,[(c,S[c['id']]) for c in C if c['id'] in S],chunksize=2)
        json.dump(R,open(f'res_{part}.json','w')); print('evaluated',len(R),T())
    if stage=='fix':
        n=0
        for c in C:
            v=S.get(c['id']); 
            if v is None: continue
            F=v['FO']; bad='fail' in F or F['used']<F['n'] or F['wrms']>3 or 'started' in F.get('how','')
            if not bad: continue
            for sc in (0,1.,.1):
                r=dict(x=np.array(v['O1']['x']),ep=v['O1']['ep']); q=rough(r); q['x']=r['x']+(q['x']-r['x'])*sc; q=q if sc else None
                try: g=run_fo(c['use'],'fix',q,9999999)
                except Exception as e: print(c['id'],repr(e)[:80]); continue
                if g['used']==g['n'] and g['wrms']<3: v['FO']={a:(b.tolist() if isinstance(b,np.ndarray) else b) for a,b in g.items()}; v['FO']['how']=f'started {sc}' if sc else 'no outlier cut'; break
            n+=1; print(c['id'],v['FO'].get('how'),v['FO'].get('used'),v['FO'].get('wrms'),flush=True)
        json.dump(S,open(f,'w'))
