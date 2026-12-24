"""scan-law geometry: load the commanded scan law; attitude basis per FoV at 10 s steps"""
import numpy as np,pyarrow.parquet as pq,glob,os
def load():
    if os.path.exists('scan/sl.npz'):
        z=np.load('scan/sl.npz');return {k:z[k] for k in z}
    A=[]
    for f in sorted(glob.glob('scan/*.parquet')):
        t=pq.read_table(f,columns=['jd_time','obmt_time']+[f'{c}_fov{k}' for k in(1,2) for c in('ra','dec','scan_angle')]);A.append([t[c].to_numpy() for c in t.column_names])
    A=[np.concatenate(x) for x in zip(*A)]
    s=np.argsort(A[1]);A=[a[s] for a in A]
    d=dict(zip(['jd','ob','r1','d1','s1','r2','d2','s2'],A));np.savez('scan/sl.npz',**d);return d
def uv(ra,dec):
    ra,dec=np.radians(ra),np.radians(dec);return np.stack([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)],-1)
def basis(ra,dec,pa):
    "p=pointing, a=along-scan (position angle pa from N through E), c=across-scan"
    ra=np.asarray(ra,float);dec=np.asarray(dec,float)
    p=uv(ra,dec);r,d,s=np.radians(ra),np.radians(dec),np.radians(pa)
    e=np.stack([-np.sin(r),np.cos(r),0*r],-1);n=np.stack([-np.sin(d)*np.cos(r),-np.sin(d)*np.sin(r),np.cos(d)],-1)
    a=np.sin(s)[...,None]*e+np.cos(s)[...,None]*n;c=np.cross(p,a);return p,a,c
