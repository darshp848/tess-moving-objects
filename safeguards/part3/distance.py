"""G6b from the lists alone: distance fitted inside each sector against the joint orbit, and how much S/N a body at 1 to 4 au would keep on the best distant path of the search.
usage: distance.py PEAKS.pkl LINKER OUT.json"""
import sys,pickle,json,numpy as np
sys.path[:0]=[sys.argv[2]+'/tools/p']
import lite,link_all as la,desk; from lite import link
from repeats import T
from scipy.optimize import least_squares
D=pickle.load(open(sys.argv[1],'rb')); P=D['P']; F=lite.collect(); out={}
RNG=dict(fast=(4.5,32.),slow=(20.,160.))
for name,L in T.items():
    q=[[p for p in P if p['key']==(f,m) and p['dir']=='fwd' and np.hypot(p['h']['x']-x,p['h']['y']-y)<1.5][0] for f,m,x,y in L]; J={}
    if len(q)>1:
        a,b=sorted(q[:2],key=lambda t:t['line']['start']); o=link.fit([a,b]); J=dict(zip((a['id'],b['id']),la.dists(a,b,o))); print(name,'joint r %.2f e %.3f i %.1f q %.1f prob %.3f'%(o['r'],o['e'],o['i'],o['q'],o['prob']))
    for p in q:
        h=p['h']; f=lite.Lite(F[p['key']]['json'],p['key'][1]); t=f.tile(h); lo,hi=RNG[p['key'][1]]; P0=t.path(h['delta'],h['va'],h['vb']); keep={}
        for d in (1.,1.5,2.,2.5,3.,4.):      # a body at d with the same mean motion, and the best distant path through it
            g=lambda v:(lambda Q:np.polyfit(f.t-f.tref,Q-P0,1)[0])(t.path(d,*v)); v=np.array([h['va'],h['vb']])
            s=least_squares(g,v,x_scale=1e-4,diff_step=1e-3); near=t.path(d,*s.x); best=1e9
            for dd in np.geomspace(lo,hi,25):
                r=least_squares(lambda u:(t.path(dd,u[0],u[1])+u[2:]-near).ravel(),np.r_[h['va'],h['vb'],0,0],x_scale=[1e-4,1e-4,1,1],diff_step=1e-3); off=np.hypot(*(t.path(dd,r.x[0],r.x[1])+r.x[2:]-near).T); k=np.exp(-off**2/4/.9**2).mean(); best=(k,dd,off.max()) if best==1e9 or k>best[0] else best
            keep[d]=dict(share_of_SN=float(best[0]),best_distance=float(best[1]),max_offset_px=float(best[2]))
        out[p['id']]=dict(object=name,delta_in_sector=h['delta'],delta_joint=J.get(p['id']),keep=keep); print(' ',p['id'],'z',p['z'],'distance in sector %.1f'%h['delta'],'on joint orbit',J.get(p['id']) and round(J[p['id']],1),'| share of S/N a near body keeps:',{d:round(k['share_of_SN'],2) for d,k in keep.items()},flush=True)
json.dump(out,open(sys.argv[3],'w'),indent=1,default=float)
