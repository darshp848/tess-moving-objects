import json,sys,numpy as np
J=json.load(open('real.json')); R=J['rows']; P=J['peaks']; print(J['count'])
s=[r for r in R if r['same']]; print('same object:',len(s),'screen',sum(r['scr'] for r in s),'L1',sum(r.get('L1',0) for r in s),'L2',sum(r.get('L2',False) for r in s),'L3',sum(r.get('L3',False) for r in s))
for r in s:
    if not r.get('L2'): a,b=P[r['pa']],P[r['pb']]; print('  same, not linked:',a['name'],a['sector'],round(a['z'],1),b['sector'],round(b['z'],1),r.get('v'),r.get('T'))
d=[r for r in R if not r['same']]; print('different, through the screen',len(d))
for r in d:
    a,b=P[r['pa']],P[r['pb']]; print(' ',a['name'],a['sector'],a['mode'],round(a['z'],1),'|',b['name'],b['sector'],b['mode'],round(b['z'],1),r.get('v'),{k:round(r[k],4) for k in('prob','r','a','e','i','q','T') if r.get(k) is not None},'L2',r.get('L2'),'L3',r.get('L3'))
m=[r[2] for r in J['rej']]; print('screen chi2 of rejected pairs',len(m),np.percentile(m,[0,1,5,50]))
