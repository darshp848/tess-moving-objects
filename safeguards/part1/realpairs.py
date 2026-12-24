"""Part 1: how often do two DIFFERENT real objects link? usage: realpairs.py PEAKS.pkl LINKER_WORKTREE OUT.json [procs]
Peaks and grades come from tools/p (branch linker). Every known peak is paired with every known peak of another sector."""
import sys,pickle,json,time,numpy as np
from multiprocessing import Pool
pk,wt,outf=sys.argv[1:4]; NP=int(sys.argv[4]) if len(sys.argv)>4 else 2
sys.path[:0]=[wt+'/tools/p']
import desk,link_all as la; from lite import link
D=pickle.load(open(pk,'rb')); 
MERGE={}
P=[p for p in D['P'] if p['dir']=='fwd' and p['known'] and not D['noisy'][p['key']]]
try: MERGE=json.load(open(sys.argv[0].replace('realpairs.py','merge.json')))
except FileNotFoundError: pass
for i,p in enumerate(P): p['name']=MERGE.get(p['known'],p['known']); p['k']=i
SEC=D['secs']; CEN=D['cen']; bykey={}
for p in P: bykey.setdefault(p['key'],[]).append(p)
def han(q): return q['e']<.9 and q['q']>15 and q['i']<=60
def job(i):
    a=P[i]; late={s:SEC[s] for s in {k[0:1] and int(k[0][1:5]) for k in bykey} if SEC[s][0]>a['line']['stop']}; o=[]; cnt=dict(all=0,comp=0,scr=0,same=0); rej=[]
    if not late: return i,cnt,o,rej
    S=desk.Src(a,late); 
    for key,B in bykey.items():
        s=int(key[0][1:5])
        if s not in late: continue
        cen=CEN[key]; comp=S.reach(s,cen[2])<=14; at=S.at(s,cen) if comp else None
        if comp and (not len(at[0]) or np.abs(at[1][:,:2]).max(1).min()>np.radians(12)): comp=False
        for b in B:
            same=a['name']==b['name']; cnt['all']+=not same; cnt['comp']+=comp and not same; cnt['same']+=same
            if comp:
                L=b['line']; Y=desk.obs({k:np.array([L[k]]) if k in('ra','dec','rate_ra','rate_dec') else L[k] for k in L},cen); c=desk.chi(at,desk.precision(at,(L['sigma_pos'],L['sigma_rate'])),Y)[0]; ok=c.min()<desk.LIM
            else: ok=False
            r=dict(pa=i,pb=b['k'],same=same,comp=comp,scr=bool(ok))
            if not ok:
                if same: o.append(r)
                elif comp and not same: rej.append((i,b['k'],float(c.min())))
                continue
            cnt['scr']+=not same; q=desk.quick(S,b,at[0][np.argsort(c)]); v=link.verdict(q)
            if q: r.update({k:q[k] for k in('chi2','prob','r','a','e','i','q')})
            r['L1']=v=='LINK'; r['v']=v
            if r['L1']: g,T,d=la.grade(a,b,q); r['L2']=bool(g); r['T']=T; r['L3']=han(q)
            o.append(r)
    return i,cnt,o,rej
if __name__=='__main__':
    t=time.time(); print(len(P),'peaks',len({p['name'] for p in P}),'names',len(bykey),'lists',flush=True); C={}; R=[]; J=[]
    with Pool(NP) as p:
        for n,(i,c,o,rej) in enumerate(p.imap_unordered(job,range(len(P)),chunksize=2)):
            R+=o; J+=rej
            for k,v in c.items(): C[k]=C.get(k,0)+int(v)
            if n%50==49: print(n+1,C,round(time.time()-t),'s',flush=True)
    json.dump(dict(count=C,rows=R,rej=J,peaks=[dict(id=p['id'],name=p['name'],known=p['known'],z=p['h']['z'],V=p['V'],delta=p['delta'],sector=p['sector'],mode=p['key'][1],v=float(np.hypot(p['h']['vx'],p['h']['vy'])),line=p['line']) for p in P]),open(outf,'w'),default=float); print(C,'done',time.time()-t)
