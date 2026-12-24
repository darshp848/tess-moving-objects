import measure as M,json,numpy as np
for i in (18,8,7):
  n,ch,ra,de=M.P0[i]; o=json.load(open(f'out/{n}.json')); s=M.Chip(M.path(ch),ch); s.stars(M.HERE+f'aux/gaia_{ch}.csv',o['x'],o['y']); r=s.fitfix(o['x'],o['y']); F=r[0]; fr=s.fitfree(r[1],r[2],s.beta,d0=r[:4]); a0=s.ax(fr)
  B=s.blanks(o['x'],o['y'],1500,900,seed=11); rng=np.random.default_rng(5); A=[]; Q=[]
  for u,v in B:
    z,xx,yy,ok=s.box(u,v); m=M.moff([F,u,v,0,*s.shape],xx,yy,s.beta); d=z+m+rng.normal(size=m.shape)*np.sqrt(np.maximum(m,0)/s.gain); q=s.fitfix(round(u),round(v),d=d); g=s.fitfree(round(u),round(v),s.beta,d=d,d0=q[:4]) if q else None
    if g is not None: A.append(s.ax(g))
  A=np.array(A); print(n,'axis %.3f stars %.3f'%(a0,s.ax0),'plants',len(A),'of',len(B),'as elongated: %.3f +- %.3f'%((A>=a0).mean(),np.sqrt((A>=a0).mean()/len(A))),np.percentile(A,[50,84,95]).round(2),'shape obj',fr[4:].round(1),'stars',s.shape.round(1),flush=True)
