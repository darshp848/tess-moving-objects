"""Own cleaning of the strip: drop duplicate files, per-pixel running median in time (3 days), per-frame block background."""
import json,numpy as np,bottleneck as bn
from scipy.ndimage import median_filter,zoom
import os
D=os.environ.get('RDIR','/home/user/work-r/s2/')
RW=int(os.environ.get('RW',700))
m=json.load(open(D+'meta.json')); cube=np.load(D+'strip.npy',mmap_mode='r')
t=np.array([(float(x['TSTART'])+float(x['TSTOP']))/2 for x in m]); q=np.array([int(x['DQUALITY']) for x in m])
o=np.argsort(t,kind='stable'); iu=[o[j] for j in range(len(o)) if j==len(o)-1 or t[o[j+1]]-t[o[j]]>1e-3]   # two versions of a frame 2.2 s apart: keep the later file
dup=len(t)-len(iu); keep=[i for i in iu if q[i]==0]
print('files',len(t),'duplicate times',dup,'kept with DQUALITY 0',len(keep))
dd=[]
if 0:
  pass
# are duplicates identical?
import collections
c=collections.defaultdict(list)
for i,x in enumerate(np.round(t,3)): c[x].append(i)

cube=np.ascontiguousarray(cube[keep][:,:,:RW]); m=[m[i] for i in keep]; t=t[keep]
W=145
h=W//2; r=cube       # in place, in column chunks, to keep memory low
for c0 in range(0,cube.shape[2],64):
    mm=bn.move_median(cube[:,:,c0:c0+64],W,min_count=40,axis=0); med=np.empty_like(mm); med[:-h]=mm[h:]; med[-h:]=mm[-1]; med[:h]=mm[W-1]; r[:,:,c0:c0+64]-=med
# per-frame background in 16 px blocks (median), smooth
nb=16; F,Y,X=r.shape
blk=np.median(r[:,:Y//nb*nb,:X//nb*nb].reshape(F,Y//nb,nb,X//nb,nb).transpose(0,1,3,2,4).reshape(F,Y//nb,X//nb,nb*nb),axis=-1)
blk=median_filter(blk,size=(1,3,3))
bg=np.stack([zoom(b,(Y/b.shape[0],X/b.shape[1]),order=1) for b in blk]); r-=bg
sd=1.4826*np.median(abs(r-np.median(r,0)),0)          # per-pixel noise in time
fs=1.4826*np.median(abs(r),axis=(1,2))                 # per-frame noise
print('pixel noise median',np.median(sd),'frame noise median',np.median(fs),'max',fs.max())
np.save(D+'res.npy',r.astype('f4')); np.save(D+'sd.npy',sd); np.save(D+'fs.npy',fs); json.dump(m,open(D+'meta_keep.json','w'))
