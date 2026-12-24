from bench_orb import *
import time
U=[l.split('|') for l in open('a1.psv') if l.startswith('|')]; use=[dict(t=u[5],ra=float(u[6]),de=float(u[7]),s=[float(u[8]),float(u[9])]) for u in U]
ts=[u[5] for u in U]+['2027-01-01T00:00:00Z','2027-04-01T00:00:00Z','2027-07-01T00:00:00Z','2019-05-01T00:00:00Z','2023-04-01T00:00:00Z']; S={}
for n,f in dict(O1=run_o1,O2=run_o2,FO=run_fo).items(): t=time.time(); S[n]=f(use); print(n,round(time.time()-t,1),'s',S[n]['chi2'],S[n].get('used'))
t=time.time(); S['LA']=layup_all([dict(id='A1',use=use)])['A1']; S['LK']=layup_all([dict(id='A1',use=use)],engine='bk_native')['A1']; print('layup',time.time()-t,S['LA']['chi2'],S['LA']['flag'],S['LK']['chi2'],S['LK']['flag'])
P0,V0=places(S['O1'],ts)
for n,s in S.items():
    P,V=places(s,ts); d=o1.diff(P[:,0],P[:,1],P0[:,0],P0[:,1]); X=o1.orbit(s['x'],s['ep'],2458940,2458942)(2458941.25)[0]; e=o1.elements(X,2458941.25); m=[(o['ra'],o['de']) for o in use]; r=o1.diff([a for a,b in m],[b for a,b in m],P[:11,0],P[:11,1]); c=((r/np.array([o['s'] for o in use]))**2).sum(); E=o1.elerr(s['x'],s['C'],s['ep'])
    print(n,'chi2',round(c,3),{k:round(float(e[k]),5) for k in 'aeiq'},'sd a,e',round(E['a'][1],5),round(E['e'][1],6),'\n  dplace 2027,2019,2023',np.round(d[11:],3).tolist(),'sig',np.round(np.sqrt([np.diag(v) for v in V[11:]]),3).tolist())
