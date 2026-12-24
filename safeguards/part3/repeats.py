"""G5: other peaks of the same sector at the same detector row and readout index with the same motion (copied or mirrored).
Uses the lists of all branches (z >= 6.5 after cuts, both directions, both ranges). usage: repeats.py PEAKS.pkl OUT.json"""
import pickle,sys,json,numpy as np
T={'A20':[('s0001_1_2','fast',89.7,635.1),('s0029_1_1','fast',874.7,-.7)],'A18':[('s0028_1_1','slow',526.5,1089.4),('s0068_1_2','slow',629.8,922.7)],'A8':[('s0002_1_3','fast',1545.5,1356.)],
   'A14':[('s0020_1_2','fast',737.8,731.7),('s0047_1_1','fast',1366.5,617.3)],'A15':[('s0020_1_2','slow',682.8,333.8),('s0060_1_1','slow',1180.6,1404.),('s0047_1_2','slow',988.6,845.9)]}
def idx(x): o=int(x//512); k=x-512*o; return o,(k if o%2==0 else 511-k),(1 if o%2==0 else -1)      # output, index away from its own readout side, sign of motion in index
def main():
  D=pickle.load(open(sys.argv[1],'rb')); P=D['P']; K=[k[0] for k in D['cen']]; out={}
  for name,L in T.items():
    for f,m,x,y in L:
        q=[p for p in P if p['key']==(f,m) and p['dir']=='fwd' and np.hypot(p['h']['x']-x,p['h']['y']-y)<1.5]
        if not q: print(name,f,m,'peak NOT in the lists used here'); out[f'{name} {f}']=None; continue
        h=q[0]['h']; o,j,s=idx(h['x']); vj=s*h['vx']; hit=[]; n=0
        for p in P:
            if p['key'][0][:5]!=f[:5] or p is q[0]: continue
            g=p['h']; o2,j2,s2=idx(g['x']); n+=1
            if p['key'][0]==f and np.hypot(g['x']-h['x'],g['y']-h['y'])<6: continue      # the same peak in the other speed range
            for lab,jj,ww in (('copied',j,vj),('mirrored',511-j,-vj)):
                if abs(g['y']-h['y'])<=10 and abs(j2-jj)<=10: hit.append(dict(kind=lab,id=p['id'],dir=p['dir'],z=g['z'],dv=float(np.hypot(s2*g['vx']-ww,g['vy']-h['vy']))))
        c=sorted({k for k in K if k[:7]==f[:7]}); fl=[b for b in hit if b['dv']<=.5]
        out[f'{name} {f}']=dict(z=h['z'],x=h['x'],y=h['y'],vx=h['vx'],vy=h['vy'],delta=h['delta'],output='ABCD'[o],index=j,ccds_searched=c,peaks_compared=n,same_place=hit,flag=len(fl)); print(name,f,m,'z',round(h['z'],1),'output','ABCD'[o],'index',round(j),'row',round(h['y']),'CCDs',c,'compared',n,'same place',[(b['id'],round(b['dv'],1)) for b in hit],'FLAG' if fl else 'none')
  json.dump(out,open(sys.argv[2],'w'),indent=1,default=float)
if __name__=='__main__': main()
