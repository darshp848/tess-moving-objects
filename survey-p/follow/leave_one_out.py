import sys,pickle; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from follow import *
from scipy.stats import chi2
R=json.load(open(out('P4r2')/'chain.json')); P=json.load(open(out('P4r2')/'cloud.json')); C=tight_cloud(P,R['ground'],1000); num=den=0; T=[]
for f in sorted((fi.W/'nights').glob('P4r2_0_0_*'))+sorted((fi.W/'nights').glob('P4_0_0_*')):
    n=pickle.load(open(f,'rb'))
    if isinstance(n,str): continue
    G=[g for g in R['ground'] if abs(g['jd']-n['jd'])>.3]; B=tight_cloud(P,G,400) if len(G)>=6 else C      # orbit without this night
    r,d,E,N=B.places([n['jd']],[n['archive']]); e=float(np.median(E))+wrap(r[0]-n['ra'])*np.cos(np.radians(n['dec']))*3600; m=float(np.median(N))+(d[0]-n['dec'])*3600; j,i=[int(round((v-n['X'][0,0])/n['step'])) for v in (m,e)]
    if not(0<=i<len(n['z']) and 0<=j<len(n['z'])): continue
    c=[q for q in n['cands'] if np.hypot(q['E']-e,q['N']-m)<2.5]; F,s=float(n['f'][j,i]),float(n['e'][j,i]); el=ellipse(E[:,0],N[:,0]); print(n['utc'],n['archive'],'region without this night',[round(float(v),1) for v in el[:2]],'S/N exactly there %.1f'%(F/s),'expected at G 22.5 %.1f'%(10**(-.2)/s),'spot that passes all cuts:',[(q['sn'],q['G'],q['ref_sn'],q['sn_without_best'],round(q['E']-e,2),round(q['N']-m,2)) for q in c])
    if np.isfinite(F): num+=F/s**2; den+=1/s**2; T.append((n['archive'],F,s))
for a in ('G96','all'):
    q=[(F,s) for b,F,s in T if a in(b,'all')]; w=np.array([1/s**2 for _,s in q]); F=np.array([x for x,_ in q]); S=(F*w).sum()/np.sqrt(w.sum()); fl=(F*w).sum()/w.sum(); print(a,'nights',len(q),'sum S/N at exact places %.1f'%S,'mean G %.2f'%(22-2.5*np.log10(fl)),'positive',(F>0).sum(),'chi2 about mean',round(float((w*(F-fl)**2).sum()),1))
