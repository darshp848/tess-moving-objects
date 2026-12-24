"""Do pairs that the quick screen threw out link in the full fit of tools/c/link.py? usage: screencheck.py PEAKS.pkl LINKER [procs]"""
import sys,json,time,numpy as np
from multiprocessing import Pool
sys.path[:0]=[sys.argv[2]+'/tools/p']; from lite import link
J=json.load(open('real.json')); P=J['peaks']; r=sorted(J['rej'],key=lambda q:q[2]); rng=np.random.default_rng(1); T=(r[:500]+[r[k] for k in 500+rng.permutation(len(r)-500)[:1500]])[int(sys.argv[4]) if len(sys.argv)>4 else 0:]
def f(q): a,b=P[int(q[0])],P[int(q[1])]; o=link.fit([dict(line=a['line']),dict(line=b['line'])]); return q,link.verdict(o),o and dict(chi2=o['chi2'],e=o['e'])
if __name__=='__main__':
    t=time.time(); n=0; bad=[]
    with Pool(int(sys.argv[3])) as p:
        for q,v,o in p.imap_unordered(f,T,chunksize=10):
            n+=1
            if v=='LINK': bad.append((q,o))
            if n%200==0: print(n,len(bad),round(time.time()-t),'s',flush=True)
    print('done',n,'tested,',len(bad),'link:',bad[:5])
