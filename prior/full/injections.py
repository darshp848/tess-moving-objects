from survey import *
def test(sec):
 dest,t,w,q=setup(sec)
 rng=np.random.default_rng(187+sec);rows=[]
 for x,y in [(256,256),(768,768),(1280,1280),(1536,256)]:
  F=tile(q,x,y);V,D=geo(w,x,y,t)
  mu,sd,N=random_tracks(F,D);n=len(t);tt=t-(t[0]+t[-1])/2
  centers=[]
  for ux in [54,128,202]:
   for uy in [54,128,202]:
    for tries in range(250):
     j=rng.integers(len(V))
     if np.linalg.norm(V[j])>4.6:continue
     dv=rng.uniform(-.03,.03,2)
     p=np.array([ux,uy])+rng.uniform(-.5,.5,2)
     xy=D[j]+tt[:,None]*dv+p
     if any(np.min(np.linalg.norm(xy-c[2],axis=1))<7 for c in centers):continue
     centers.append((V[j]+dv,p,xy))
     break
  for amp in [0.5,1.,1.5,2.]:
   A=F.copy()
   for v,p,xy in centers:
    ix,iy=(xy+PAD).T
    for a in range(-3,4):
     for b in range(-3,4):
      u=np.rint(ix).astype(int)+a;z=np.rint(iy).astype(int)+b
      k=(np.arange(n),z,u)
      g=F[k]
      A[k]=np.where(g==-128,g,np.minimum(100,g+np.rint(20*amp*np.exp(-((u-ix)**2+(z-iy)**2)/2))))
   scores,indices=search(A,D,SIDE,PAD)
   for v,p,xy in centers:
    cx,cy=np.rint(p).astype(int);crop=scores[cy-2:cy+3,cx-2:cx+3]
    oy,ox=np.unravel_index(crop.argmax(),crop.shape)
    z=cy+oy-2;u=cx+ox-2
    j=int(indices[z,u]);s=float((scores[z,u]-mu)/sd)
    dv=float(np.linalg.norm(V[j]-v));dp=float(np.linalg.norm([u-p[0],z-p[1]]))
    rows.append(dict(tile=[x,y],amp=amp,dp=dp,dv=dv,score=s,found=bool(s>=7 and dp<2 and dv<.1)))
  print(sec,x,y,len(rows),flush=True)
 (dest/'injections.json').write_text(json.dumps(rows))
 for amp in [.5,1.,1.5,2.]:
  f=[r['found'] for r in rows if r['amp']==amp]
  print(amp,sum(f),len(f))
if __name__=='__main__':test(int(sys.argv[1]))

