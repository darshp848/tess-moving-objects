import sys,pickle,json; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_e')
import numpy as np,joint as j,nbody,link_ground as l
from search import known
l.site  # CTIO
nbody.CODES['VST']=(-24.6253,-70.4032,2635.)
def orb(nm):
    d=pickle.load(open('/root/work/fu13/%s.pkl'%nm,'rb')); m=j.J('p4',[]); return dict(p=d['p'],C=d['C'],g=m.g,fr=m.fr,el=d['el'])
if __name__=='__main__':
    T={'r0308':58916.358606941,'i0308':58916.369998287,'r0309':58917.235485784,'i0309':58917.246144373}
    for nm in ('p4three','p4two'):
        f=orb(nm); P,_=nbody.where(f,[t+12.5/86400 for t in T.values()],600,nbody.code('VST'))
        for k,(ra,de) in zip(T,P):
            c=np.cos(np.radians(de[0]));V=np.cov(np.array([(ra-ra[0])*c,de-de[0]])*3600);w,u=np.linalg.eigh(V);print(nm,k,'%.5f %.5f axes %.1f x %.1f PA %.0f'%(ra[0],de[0],w[1]**.5,w[0]**.5,np.degrees(np.arctan2(u[0,1],u[1,1]))%180))
