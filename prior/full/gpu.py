import os,time,sys,json
from pathlib import Path
import numpy as np
import cupy as cp
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from run import paths,load,prep,scan,null
K=cp.RawKernel(r'''
extern "C" __global__ void search(const signed char *f, const int *delta, float *best, int *idx, int n, int side, int pad,int lo,int hi) {
 int u=blockIdx.x*blockDim.x+threadIdx.x;
 if(u>=side*side)return;
 int w=side+2*pad;
 int p=(u/side+pad)*w+(u%side+pad);
 float peak=best[u];int j=idx[u];
 for(int v=lo;v<hi;v++){
  int sum=0,c=0,first=0,cf=0;
  int off=n*v;
  #pragma unroll 4
  for(int k=0;k<n;k++){
   int r=f[p+delta[off+k]];
   int ok=r!=-128;
   sum+=ok?r:0;c+=ok;
   if(k==n/2-1){first=sum;cf=c;}
  }
  if(c*100<78*n || cf*100<29*n || (c-cf)*100<29*n)continue;
  float score=sum*rsqrtf((float)c);
  if(score>peak && first>0.30f*score*sqrtf((float)cf) && (sum-first)>0.30f*score*sqrtf((float)(c-cf))){
   j=v;peak=score;
  }
 }
 best[u]=peak;idx[u]=j;
}''','search')
def search(F,D,side,pad):
 n,h,w=F.shape
 assert w==h==side+pad*2 and abs(D).max()<pad-.5
 d=np.rint(D).astype('i')
 offsets=(d[:,:,0]+w*d[:,:,1]+np.arange(n,dtype='i')*h*w).astype('i')
 f=cp.asarray(np.ascontiguousarray(F));off=cp.asarray(offsets)
 best=cp.zeros((side,side),'f');idx=cp.full_like(best,-1,dtype='i')
 for i in range(0,len(D),128):
  K(((side*side+127)//128,),(128,),(f,off,best,idx,*map(np.int32,(n,side,pad,i,min(i+128,len(D))))))
  cp.cuda.Stream.null.synchronize()
 return best.get()/20,idx.get()
def quant(F):
 return np.where(np.isfinite(F),np.rint(20*np.clip(F,-6,6)),-128).astype('i1')
def test():
 print(cp.cuda.runtime.getDeviceProperties(0)['name'],flush=True)
 rng=np.random.default_rng(20)
 f=rng.normal(size=(60,64,64));D=np.zeros((16,60,2));D[:,:,0]=np.linspace(-1,1,60)*np.arange(16)[:,None]
 f[np.arange(60),31,32+np.rint(D[11,:,0]).astype(int)]+=3
 q=quant(f);s,j=search(q,D,64-32,16)
 assert np.unravel_index(s.argmax(),s.shape)==(15,16) and j[15,16]==11
 print('synthetic',s.max(),flush=True)
 d,w,f,t=load('../data/control.npz')
 F,T=prep(f,t);V,D=paths(T,w)
 F[:,:2]=F[:,-2:]=F[:,:,:2]=F[:,:,-2:]=np.nan
 q=quant(F)
 start=time.time();s,j=search(np.pad(q,((0,0),(88,88),(88,88)),constant_values=-128),D,96,88)
 y,x=np.unravel_index(s.argmax(),s.shape);p=int(j[y,x])
 print('control',x,y,p,s.max(),time.time()-start,flush=True)
 cpu=scan(np.where(q==-128,np.nan,q/20),D[[p]])[0]
 print(cpu,flush=True)
 assert abs(cpu[0]-s.max())<.002 and (x-53)**2+(y-46)**2<=9
 Path('test.json').write_text(json.dumps(dict(gpu=cp.cuda.runtime.getDeviceProperties(0)['name'].decode(),cpu=cpu.tolist(),gpu_score=float(s.max()),xy=[int(x),int(y)],velocity=V[p].tolist())))
if __name__=='__main__':test()

