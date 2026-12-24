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
    if not o['FOauto']['ok']: go('FO',lambda:run_fo(u,w,rough(o['O1']))); o['FO']['how']='started'
    if k%3==0: go('O2',lambda:run_o2(u))
    o['rough']=rough(o['O1']); return c['id'],{n:{q:(v.tolist() if isinstance(v,np.ndarray) else v) for q,v in r.items()} for n,r in o.items()}
def ev(a):
    c,S=a; ts=[o['t'] for o in c['left']+c['fut']]; tr=np.array([o['jpl'] for o in c['left']+c['fut']]); out={}
    for n in ('O1','O2','FO','LA','LK'):
        s=S.get(n)
        if s is None: continue
        if 'fail' in s or s.get('flag') or (n=='FO' and (s['used']<s['n'] or s['wrms']>3)): out[n]=dict(fail=s.get('fail') or f"flag {s.get('flag')} used {s.get('used')}/{s.get('n')} wrms {s.get('wrms')}"); continue
        s=dict(s,x=np.array(s['x']),C=np.array(s['C']).reshape(6,6))
        try:
            P,V=places(s,ts); d=o1.diff(P[:,0],P[:,1],tr[:,0],tr[:,1]); m2=[float(q@np.linalg.solve(v+1e-10*np.eye(2),q)) for q,v in zip(d,V)]; pu=o1.sky(s['x'],s['ep'],*o1.observer([isot(o['t']) for o in c['use']],['W84']*len(c['use'])))[0]; r=o1.diff([o['ra'] for o in c['use']],[o['de'] for o in c['use']],pu[:,0],pu[:,1]); e=o1.elements(s['x'],s['ep'])
            out[n]=dict(chi2=float(((r/np.array([o['s'] for o in c['use']]))**2).sum()),d=d.round(5).tolist(),m2=m2,sig=[np.sqrt(np.maximum(np.linalg.eigvalsh(v),0)).round(5).tolist() for v in V],el={q:float(e[q]) for q in 'aeiq'},ep=s['ep'],sec=s.get('sec',0),how=s.get('how','auto'))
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
        psvall(C,f'lay_{part}.psv'); json.dump({k:v['rough'] for k,v in S.items()},open(f'guess_{part}.json','w'))
        P=[subprocess.Popen(['/opt/b/lay/bin/python','lay_run.py',f'lay_{part}.psv',f'lay_{part}_{n}.json',e,f'guess_{part}.json']) for n,e in (('LA','cartesian'),('LK','bk_native'))]; [p.wait() for p in P]
    if stage=='eval':
        for n in('LA','LK'):
            if os.path.exists(f'lay_{part}_{n}.json'):
                for k,v in json.load(open(f'lay_{part}_{n}.json')).items(): S[k][n]=v
        with Pool(int(sys.argv[2])) as p: R=p.map(ev,[(c,S[c['id']]) for c in C if c['id'] in S],chunksize=2)
        json.dump(R,open(f'res_{part}.json','w')); print('evaluated',len(R),T())
