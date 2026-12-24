"""Part 1: rates by limit, strength and orbit, and the expected number of chance pairs of two real objects as strong as each A object's pair."""
import json,numpy as np
from scipy.stats import chi2
M=json.load(open('moved.json')); J=json.load(open('real.json')); NR=M['NR']; pr=np.array(M['known']['pairs']); un=np.array(M['unmatched']['pairs']); L=M['links']  if 'links' in M else M['known']['links']
lo=lambda n:chi2.ppf(.025,2*n)/2 if n else 0; hi=lambda n:chi2.ppf(.975,2*n+2)/2
def L3(l): return l['e']<.9 and l['q']>15 and l['i']<=60
out=dict(first=J['count'],same_object={}); 
s=[r for r in J['rows'] if r['same']]; out['same_object']=dict(pairs=len(s),L1=sum(bool(r.get('L1')) for r in s),L2=sum(bool(r.get('L2')) for r in s),L3=sum(bool(r.get('L3')) for r in s),e_over_09=sum(bool(r.get('L1')) and r['e']>.9 for r in s),tilt_over_60=sum(bool(r.get('L1')) and r['i']>60 for r in s)); print(out['same_object'])
def row(z,name):
    n=int((pr.min(1)>=z).sum())*NR; q=[l for l in L if min(l['za'],l['zb'])>=z]; o=dict(tries=n)
    for lab,f in (('L1',lambda l:True),('L2',lambda l:l['L2']),('L3',L3)):
        g=[l for l in q if f(l)]
        for sub,h in (('all',lambda l:True),('e>0.9',lambda l:l['e']>.9),('tilt>60',lambda l:l['i']>60),('ordinary',lambda l:l['e']<=.9 and l['i']<=60)): c=sum(map(h,g)); o[f'{lab} {sub}']=dict(n=c,rate=c/n,low=lo(c)/n,high=hi(c)/n)
    print(name,'tries',n,{k:(v['n'],'1 in %.0f'%(1/v['rate']) if v['n'] else '<1 in %.0f'%(1/v['high'])) for k,v in o.items() if k!='tries'}); return o
out['rates']={str(z):row(z,f'both z>={z}') for z in (6.5,7.5,9.,12.,18.)}
A=dict(A9=(27.0,23.4),A14=(13.1,12.0),A15=(9.7,8.9),A16=(8.5,9.5),A17=(8.5,8.1),A18=(18.1,20.2),A19=(9.9,11.3),A20=(33.1,30.2),A23=(7.9,6.7),A24=(9.0,8.1),A25=(10.1,7.2)); out['objects']={}; CLS=dict(A9='e>0.9',A18='e>0.9',A25='e>0.9',A19='tilt>60')
for k,(a,b) in A.items():
    a,b=max(a,b),min(a,b); z=max(b,7.5); srt=np.sort(un,1); n=int(((srt[:,0]>=z-.05)&(srt[:,1]>=a-.05)).sum()); R=out['rates']['7.5' if b<12 else '12.0']; cl=CLS.get(k,'ordinary'); e={lab:[n*R[f'{lab} all'][q] for q in('rate','high')] for lab in('L1','L2')}; w={lab:[n*R[f'{lab} {cl}'][q] for q in('rate','high')] for lab in('L1','L2')}
    out['objects'][k]=dict(z=[a,b],unmatched_pairs_as_strong=n,expected=e,orbit_class=cl,expected_same_class=w,note='second peak under 7.5: counted from 7.5 only, so the number is a lower limit' if b<7.5 else ''); print(k,(a,b),'pairs of unmatched peaks as strong',n,'expected chance pairs L1 %.4f (up to %.4f) L2 %.4f (up to %.4f)'%(*e['L1'],*e['L2']),'| class',cl,'L1 %.4f (%.4f) L2 %.4f (%.4f)'%(*w['L1'],*w['L2']))
json.dump(out,open('part1.json','w'),indent=1)
