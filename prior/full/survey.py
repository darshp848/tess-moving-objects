from gpu import *
from astropy.wcs import WCS
from astropy.io.fits import Header
from scipy.ndimage import maximum_filter
from types import SimpleNamespace
SIDE=256
PAD=96
def geo(w,x,y,t):
 center=np.array([x+128,y+128])
 sky=w.all_pix2world(center+np.array([[0,0],[1,0],[0,1]]),0)
 L=(sky[1:]-sky[0]).T
 L[0]*=np.cos(np.deg2rad(sky[0,1]))
 proj=SimpleNamespace(pixel_scale_matrix=L,all_pix2world=lambda pts,origin:sky[:1])
 return paths(t,proj)
def tile(q,x,y):
 n,h,w=q.shape
 A=np.full((n,SIDE+PAD*2,SIDE+PAD*2),-128,dtype='i1')
 l=max(x-PAD,0);u=max(y-PAD,0);r=min(x+SIDE+PAD,w);b=min(y+SIDE+PAD,h)
 A[:,u-y+PAD:b-y+PAD,l-x+PAD:r-x+PAD]=q[:,u:b,l:r]
 return A
def random_tracks(A,D):
 rng=np.random.default_rng(8541)
 pp=rng.integers(PAD,PAD+SIDE,size=(4096,1,2))
 dx=np.rint(D[rng.integers(len(D),size=len(pp))]).astype('i')+pp
 a=A[np.arange(len(A)),dx[:,:,1],dx[:,:,0]].astype('f')/20
 m=a>-6
 n=m.sum(axis=1)
 z=np.where(m,a,0).sum(axis=1)/np.sqrt(n.clip(1))
 z=z[n>.78*len(A)]
 med=np.median(z)
 return float(med),float(np.median(abs(z-med))*1.4826),len(z)
def analyze(A,D,V,w,x,y,sign):
 shift=D*sign
 mu,sd,N=random_tracks(A,shift)
 assert .3<sd<6
 s,j=search(A,shift,SIDE,PAD)
 Z=(s-mu)/sd
 peak=(Z==maximum_filter(Z,size=7))&(Z>=min(6.4,Z.max()))
 yy,xx=np.nonzero(peak)
 out=[]
 for i in np.argsort(-Z[yy,xx]):
  px=int(xx[i]);py=int(yy[i]);idx=int(j[py,px])
  xy=np.rint(shift[idx]).astype(int)+[px+PAD,py+PAD]
  vals=A[np.arange(len(A)),xy[:,1],xy[:,0]].astype(float)/20
  vals[vals<-6]=np.nan
  cuts=np.array_split(vals,6)
  cnt=np.array([np.isfinite(a).sum() for a in cuts])
  sums=np.array([np.nansum(a) for a in cuts])
  drop=sums.argmax()
  keep=(sums.sum()-sums[drop])/np.sqrt(max(1,cnt.sum()-cnt[drop]))/sd
  seg=sums/np.sqrt(cnt.clip(1))/sd
  z=float(Z[py,px])
  rec=dict(x=x+px,y=y+py,sky=w.all_pix2world([[x+px,y+py]],0)[0].tolist(),v=(V[idx]*sign).tolist(),idx=idx,score=z,valid=int(cnt.sum()),segments=seg.round(3).tolist(),omit_best=float(keep),passes=bool(z>=7 and (seg>0).sum()>=5 and keep>=.6*z))
  out.append(rec)
 return dict(center=mu,scale=sd,n=N,covered=int((j>=0).sum()),hits=out)
def setup(sec):
 dest=Path(f's{sec}')
 frames=json.loads((dest/'frames.json').read_text())
 t=np.array([a['btjd'] for a in frames])
 w=WCS(Header.fromstring(frames[len(t)//2]['wcs_header'],sep='\n')).celestial
 q=np.load(dest/'q.npy',mmap_mode='r')
 assert len(t)==len(q)
 return dest,t,w,q
def main(sec,one=False):
 dest,t,w,q=setup(sec)
 print('GPU',cp.cuda.runtime.getDeviceProperties(0)['name'],sec,len(q),flush=True)
 start=time.time()
 grid=[(x,y) for y in range(0,2048,SIDE) for x in range(0,2048,SIDE)]
 if sec==23:grid.remove((768,0));grid.insert(0,(768,0))
 for k,(x,y) in enumerate(grid):
  p=dest/f'tile{x}_{y}.json'
  if p.exists():o=json.loads(p.read_text())
  else:
   A=tile(q,x,y);V,D=geo(w,x,y,t)
   o=dict(x=x,y=y,paths=len(V),mid=float((t.max()+t.min())/2))
   for s,label in [(1,'pro'),(-1,'anti')]:o[label]=analyze(A,D,V,w,x,y,s)
   p.write_text(json.dumps(o))
  if k==0 or k%8==7:print(k+1,round(time.time()-start,1),o['pro']['hits'][0],flush=True)
  if one:break
if __name__=='__main__':main(int(sys.argv[1]),'test' in sys.argv)

