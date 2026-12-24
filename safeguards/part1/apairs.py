"""The pairs of the A objects themselves: L1, grade T (L2) and Han's limits (L3). usage: apairs.py PEAKS.pkl LINKER"""
import sys,pickle,json,numpy as np
sys.path[:0]=[sys.argv[2]+'/tools/p']
import link_all as la; from lite import link
P=[p for p in pickle.load(open(sys.argv[1],'rb'))['P'] if p['dir']=='fwd']
T={'A9':[(11,'fast',973,1832),(37,'fast',375,1525)],'A13':[(20,'slow',1120,1824),(47,'slow',1705,1823)],'A14':[(20,'fast',738,732),(47,'fast',1367,617)],'A15':[(20,'slow',683,334),(60,'slow',1181,1404)],'A15 (S20,S47)':[(20,'slow',683,334),(47,'slow',989,846)],'A16':[(9,'fast',1667,1818),(36,'fast',887,735)],'A17':[(6,'fast',203,1339),(34,'fast',286,1829)],
 'A18':[(28,'slow',526,1089),(68,'slow',630,923)],'A19':[(9,'fast',313,693),(35,'fast',1375,540)],'A20':[(1,'fast',90,635),(29,'fast',875,-1)],'A23':[(2,'slow',583,791),(29,'slow',None,None)],'A24':[(1,'fast',1338,471),(28,'fast',None,None)],'A25':[(1,'slow',682,604),(28,'slow',None,None)]}
R={}
for k,L in T.items():
    C=[[p for p in P if p['sector']==s and p['key'][1]==m and (x is None or np.hypot(p['h']['x']-x,p['h']['y']-y)<2) and (x is not None or not p['known'])] for s,m,x,y in L]
    if not C[0] or not C[1]: print(k,'peak missing in the lists',[len(c) for c in C]); continue
    b=None; want={'A23':6.7,'A24':8.1,'A25':7.2}.get(k)
    for q in C[1]:
        if want and abs(q['z']-want)>.06: continue
        o=link.fit([C[0][0],q]); 
        if o and (b is None or o['chi2']<b[1]['chi2']): b=(q,o)
    q,o=b; g,Tt,d=la.grade(C[0][0],q,o); v=link.verdict(o); R[k]=dict(A=C[0][0]['id'],B=q['id'],L1=v,T=Tt,L2=bool(g),L3=bool(v=='LINK' and o['e']<.9 and o['q']>15 and o['i']<=60),dist_sigma=d,dV=la.dmag(C[0][0],q,o),**{x:o[x] for x in('chi2','prob','r','a','e','i','q')}); print(k,q['id'],v,'T',Tt and round(Tt,1),'L2',g,'L3',R[k]['L3'],{x:round(o[x],3) for x in('chi2','prob','r','e','i','q')},'dist sigmas',d and np.round(d,1),'dV',R[k]['dV'])
json.dump(R,open('apairs.json','w'),indent=1,default=float)
