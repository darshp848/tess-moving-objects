"""Part 1: rates by limit, kind of pair and orbit, and the expected number of chance pairs of two real objects as strong as each A object's pair.
Version 2: one rate per kind of pair (s = slow list, f = fast list); see RULES.md, change of 17:49 UTC."""
import json,numpy as np
from collections import Counter
from scipy.stats import chi2
M=json.load(open('moved.json')); J=json.load(open('real.json')); A=json.load(open('apairs.json')); NR=M['NR']; g=lambda m:'mixed' if m in('fs','sf') else m; un=M['unmatched']['pairs']; L=M['known']['links']
lo=lambda n:chi2.ppf(.025,2*n)/2 if n else 0; hi=lambda n:chi2.ppf(.975,2*n+2)/2 if n else chi2.ppf(.95,2)/2      # n = 0: 95% upper limit
ext=dict(all=lambda e,i:True,ordinary=lambda e,i:e<=.9 and i<=60,extreme=lambda e,i:e>.9 or i>60)
out=dict(first=J['count'],rates={},objects={})
s=[r for r in J['rows'] if r['same']]; out['same_object']=dict(pairs=len(s),**{k:sum(bool(r.get(k)) for r in s) for k in('L1','L2','L3')},extreme=sum(bool(r.get('L1')) and (r['e']>.9 or r['i']>60) for r in s)); print(out['same_object'])
for k in('ss','ff','mixed'):
    n=sum(NR[m] for m,_,_ in M['known']['pairs'] if g(m)==k); o=dict(tries=n,known_pairs=sum(g(m)==k for m,_,_ in M['known']['pairs']),unmatched_pairs=sum(g(m)==k for m,_,_ in un))
    for lab in('L1','L2'):
        for c,h in ext.items(): q=[l for l in L if g(l['kind'])==k and (lab=='L1' or l['L2']) and h(l['e'],l['i'])]; o[f'{lab} {c}']=dict(n=len(q),different_pairs=len({(l['pa'],l['pb']) for l in q}),rate=len(q)/n,high=hi(len(q))/n)
    out['rates'][k]=o; print(k,{a:(b if type(b) is int else (b['n'],b['different_pairs'],'1 in %.0f, high 1 in %.0f'%(1/b['rate'] if b['n'] else np.inf,1/b['high']))) for a,b in o.items()})
P={p['id']:p for p in J['peaks']}; Z=dict(A9=(27.0,23.4),A13=(7.3,8.3),A14=(13.1,12.0),A15=(9.7,8.9),A16=(8.5,9.5),A17=(8.5,8.1),A18=(18.1,20.2),A19=(9.9,11.3),A20=(33.1,30.2),A23=(7.9,6.7),A24=(9.0,8.1),A25=(10.1,7.2))
for a,(z1,z2) in Z.items():
    r=A[a]; kind=g(('f' if '-fast-' in r['a_id'] else 's')+('f' if '-fast-' in r['B'] else 's')) if 'a_id' in r else g(('f' if '-fast-' in r['A'] else 's')+('f' if '-fast-' in r['B'] else 's')); c='ordinary' if ext['ordinary'](r['e'],r['i']) else 'extreme'
    n=Counter(g(m) for m,x,y in un if min(x,y)>=min(z1,z2)-.05 and max(x,y)>=max(z1,z2)-.05); R=out['rates']; e={f'{lab} {w}':[n[kind]*R[kind][f'{lab} {w}'][q] for q in('rate','high')] for lab in('L1','L2') for w in('all',c)}; tot=sum(n[k]*R[k]['L2 all']['high'] for k in R)
    out['objects'][a]=dict(z=[z1,z2],kind=kind,orbit=c,unmatched_pairs_as_strong=dict(n),expected=e,sum_of_upper_limits_L2=tot); print(a,(z1,z2),kind,c,dict(n),{k:'%.2g (up to %.2g)'%tuple(v) for k,v in e.items()},'all kinds, L2 upper limits added %.2g'%tot)
json.dump(out,open('part1.json','w'),indent=1)
