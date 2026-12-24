from common import *
C,S=cloud(4000,-120,160,h=2.); m0=C.T0-2400000.5
def mj(r): return Time(f'20{r[4:6]}-{r[6:8]}-{r[8:10]}T{r[11:13]}:{r[13:15]}:{r[15:17]}').mjd
EX=dict(r1=('c4d_190427_053458_ooi_r_ls11',30),z1=('c4d_190427_073504_ooi_z_ls11',50),g1=('c4d_190605_054530_ooi_g_v1',90),g2=('c4d_190605_060128_ooi_g_v1',90),i1=('c4d_190908_001759_ooi_i_v1',90),f=('c4d_190216_083251_ooi_g_ls11',90))
P={}
for k,(r,e) in EX.items():
    t=mj(r)+e/2/86400; ra,de,L,W=C.middle(t,'decam'); E,N=f.offsets(C.at(t,'decam'),ra,de); P[k]=(ra,de,E,N); print(k,r,round(t-m0,3),'%.5f %.5f'%(ra,de),'E',np.percentile(E,[2.5,50,97.5]).round(1),'N',np.percentile(N,[2.5,50,97.5]).round(1),'LxW "',round(L*60,1),round(W*60,1))
def sh(a,b): 
    c=np.cos(np.radians(P[a][1])); x=(P[b][0]-P[a][0])*c*3600+P[b][2]-P[a][2]; y=(P[b][1]-P[a][1])*3600+P[b][3]-P[a][3]; print(a,b,'shift E',np.percentile(x,[2.5,50,97.5]).round(2),'N',np.percentile(y,[2.5,50,97.5]).round(2))
sh('r1','z1'); sh('g1','g2'); sh('r1','g1')
