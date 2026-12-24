from common import *; from scipy.spatial import cKDTree
C,S=cloud(40000,-740,300,h=4.); m0=C.T0-2400000.5; CC=json.load(open(D+'centres.json')); LY=json.load(open(D+'layout.json')); T={k:CC[k][2]+CC[k][3]/2/86400 for k in CC}
K=['c4d_190216_083251','c4d_190908_001759','c4d_200212_070732','c4d_170807_023908','c4d_170605_044247','c4d_170531_012921','c4d_170503_035604']; P={}
for k in K:
    U=C.at(T[k],'decam'); m=np.median(U,1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; P[k]=(ra,de,*f.offsets(U,ra,de))
np.savez(D+'geo2.npz',**{k:np.array([P[k][2],P[k][3]]) for k in K}); json.dump({k:P[k][:2] for k in K},open(D+'geo2.json','w'))
k=K[0]; ra,de,E,N=P[k]; a0,b0=CC[k][:2]; x,y=(ra+E/3600/np.cos(np.radians(de))-a0)*np.cos(np.radians(b0)),de+N/3600-b0
for c,(u,w) in LY.items():
    s=((abs(x-u)<.2626*2030/3600)&(abs(y-w)<.2626*1010/3600)).mean()
    if s>.001: print('CCD',c,'share',round(float(s),3))
print('f region RA',np.percentile(ra+E/3600/np.cos(np.radians(de)),[0.5,2.5,50,97.5,99.5]).round(3),'Dec',np.percentile(de+N/3600,[.5,2.5,50,97.5,99.5]).round(3)); H=np.unique(np.c_[E//3,N//3],axis=0); print('area of 3" cells arcmin2',len(H)*9/3600); el=S['el']
tr=cKDTree(np.c_[E,N]); rng=np.random.default_rng(1)
for j in rng.choice(len(E),6):
    w=tr.query_ball_point([E[j],N[j]],.7)
    if len(w)<8: w=tr.query([E[j],N[j]],k=30)[1]
    print('orbits through a place',len(w),[(q[4:10],*np.ptp(np.c_[P[q][2],P[q][3]][w],axis=0).round(0).tolist()) for q in K[1:]])
