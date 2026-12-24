"""Cut an ecliptic box out of session A's reduced folder files, in the format of clean.py's output.
usage: from_red.py REDDIR scanlawdir gaia_vec.txt out.npz l0 l1 b0 b1 [GMAX=21]"""
import sys,glob,numpy as np,pyarrow.parquet as pq
from scan import ecl
from scipy.interpolate import CubicSpline
red,sl,vec,out=sys.argv[1:5];l0,l1,b0,b1=map(float,sys.argv[5:9]);gm=float(sys.argv[9]) if len(sys.argv)>9 else 21.;P=[]
for f in sorted(glob.glob(red+'/rev?????.npz')):
    z=np.load(f);l,b=ecl(z['ra'].astype(float),z['dec'].astype(float));m=((l-l0)%360<=l1-l0)&(b>=b0)&(b<=b1)&(21-z['g']/64<=gm)
    if m.any(): P.append({k:z[k][m] for k in('tid','ra','dec','g')})
D={k:np.concatenate([p[k] for p in P]) for k in P[0]};o=np.argsort(D['tid']);D={k:v[o] for k,v in D.items()};D['ra']=D['ra'].astype(float);D['dec']=D['dec'].astype(float)
X=[];Y=[]
for f in sorted(glob.glob(sl+'/rev*.parquet')): q=pq.read_table(f,columns=['obmt_time','jd_time']);X.append(q[0].to_numpy()[::30]);Y.append(q[1].to_numpy()[::30])
jd=np.interp((D['tid']>>17)*204800,np.concatenate(X),np.concatenate(Y))+2455197.5;jd-=1.550519768e-8*(jd-2443144.5)
L=open(vec).read();L=L[L.index('$$SOE')+6:L.index('$$EOE')].strip().split('\n');V=np.array([[float(l.split(',')[i]) for i in(0,2,3,4)] for l in L]);D['jd']=jd;D['obs']=CubicSpline(V[:,0],V[:,1:])(jd);D['obsv']=CubicSpline(V[:,0],V[:,1:])(jd,1)
np.savez(out,**D);print('rows',len(jd),'per sq deg',round(len(jd)/((l1-l0)*(b1-b0))))
