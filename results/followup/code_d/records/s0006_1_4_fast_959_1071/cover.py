import sys; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_d'); sys.argv=['x']
import zs,pickle,numpy as np
from scipy.spatial import cKDTree
h,S=pickle.load(open('orbit.pkl','rb'))
t=58478.66+np.array([-30.3,-23.4,-16.3,-10.3,-2.4,8.6,14.6,16.6,28.6,31.6])
def pos(n,seed):
    C=zs.f.Cloud(S,n,-60,60,seed=seed,h=2.); o=[]
    for x in t:
        u=C.at(x,'ztf'); 
        o.append(u)
    return np.array(o)
A=pos(8000,3); 
for n in (8000,24000,60000):
    B=pos(n,3); F=pos(1500,77)
    k=cKDTree(B.transpose(2,0,1).reshape(B.shape[2],-1)*206265/np.sqrt(len(t))); d,_=k.query(F.transpose(2,0,1).reshape(1500,-1)*206265/np.sqrt(len(t)),k=1); print(n,'rms distance to nearest track, percentiles 50 84 95:',np.percentile(d,[50,84,95]).round(2))
print('free constant offset; fresh orbits exclude chain states already in the bundle')
def en(B): m=np.median(A,2); m/=np.linalg.norm(m,axis=1)[:,None]; r=[zs.known.unit2sky(x) for x in m]; e=np.array([zs.f.offsets(B[i],*map(float,r[i])) for i in range(len(t))]); e=e-e.mean(0,keepdims=True); return e.transpose(2,0,1).reshape(B.shape[2],-1)
F=en(pos(3000,77))
for n in (8000,24000):
    K=cKDTree(en(pos(n,3))); d,_=K.query(F); d=d/np.sqrt(len(t)); d=d[d>1e-3]; print(n,len(d),np.percentile(d,[50,84,95]).round(2),'lost S/N at median',np.round(1-np.exp(-np.percentile(d,50)**2/4/1.45),2))
