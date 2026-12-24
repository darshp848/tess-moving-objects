import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects'); from pathlib import Path
from search import orbit,known,clean; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field(S+'s0019_1_1','fast'); h,P=pickle.load(open(S+'peak.pkl','rb')); nm=orbit.tile_norm(F,h); M=orbit.Model(F,h['x'],h['y']); Q=M.path(P['best']['p'])[0]; z=lambda q: orbit.zscore(F,q,nm)
print('peak',z(Q[None]))
g=np.arange(-6,6.1,.5); G=np.stack([a.ravel() for a in np.meshgrid(g,g)],1)
R=np.random.default_rng(0); 
def local(q): v=z(q+G[:,None]); return v.max().round(2)
print('max z in a 13x13 px box; ghost places:')
for k in (1,2,3): print('  same column in output -%d'%k,local(Q-[512*k,0]))
X=Q[:,0]; 
for b in (1536,1024,512): q=Q.copy(); q[:,0]=2*b-1-X; print('  mirror about column',b,'x at tref',q[len(q)//2,0].round(1),local(q))
for k in (1,2): q=Q.copy(); q[:,0]=2*1536-1-X-512*k; print('  mirror then shift -',512*k,local(q))
c=[]
for i in range(300):
    o=np.array([-R.uniform(20,1550),R.uniform(-90,110)]); q=Q+o
    if i%2: q[:,0]=2*q[len(q)//2,0]-q[:,0]
    c.append(local(q))
print('  control boxes: percentiles 50 95 99 100',np.percentile(c,[50,95,99,100]).round(2))
# same row, any column
d=np.arange(-1620,-14,.5); v=z(Q+np.c_[d,0*d][:,None]); print('same path moved along the row: n',len(d),'sd',v.std().round(2),'max',v.max().round(2),'at dx',d[v.argmax()])
# time pattern: peak series against the row it sits on and against ghost places
k=np.arange(len(F.t)); y=np.rint(Q[:,1]).astype(int); x=np.rint(Q[:,0]).astype(int); on=(x>4)&(x<2043)
row=np.array([np.asarray(F.N[i,y[i]-1:y[i]+2]).astype(float).mean(0) for i in k]); wt=np.array([np.asarray(F.D[i,y[i]]).astype(float) for i in k])
mask=np.ones((len(k),2048),bool)
for i in k: mask[i,max(0,x[i]-10):x[i]+11]=False
rm=(row*mask).sum(1)/mask.sum(1); s=np.array([row[i,min(x[i],2047)] for i in k]); q=np.array([(np.r_[row[i,1536:2048]][mask[i,1536:]]).mean() for i in k])
print('peak bin value: mean',s[on].mean().round(3),' row mean (whole row)',rm[on].mean().round(4),'(same output)',q[on].mean().round(4),' correlation with row',np.corrcoef(s[on],rm[on])[0,1].round(3),'with same-output row',np.corrcoef(s[on],q[on])[0,1].round(3))
o=np.argsort(-s*on)[:5]; print('largest bins',s[o].round(1),'S/N without the top 10% bins'); 
from search.clib import direct
bt=s.argsort()[::-1][:58]; m=np.zeros(len(k),'i4'); m[bt]=1; a,b=direct(F.N,F.D,Q[None,:,0],Q[None,:,1],m,2,clean.UN,clean.UD); print(a[0,0]/np.sqrt(b[0,0])/.804)
for nme in ('fwd','rev'):
    H=[h for t in json.load(open(F.d/f'peaks_fast_{nme}.json')).values() for h in t['hits']]; print(nme,'hits with z>7:',[(round(h['x']),round(h['y']),round(h['vx'],1),round(h['vy'],1),round(h['z'],1)) for h in H if h['z']>7])
    print('   within 6 rows:',[(round(h['x']),round(h['y'],1),round(h['vx'],1),round(h['vy'],1),round(h['z'],1)) for h in H if abs(h['y']-1506.7)<6 and h['z']>4.5])
    I=[h for h in H if h['z']>6.5]; print('   |vy|<0.3:',sum(abs(h['vy'])<.3 for h in I),'of',len(I),'above 6.5')
# moving parents: known bright bodies on the four CCDs of camera 1
known.OUT=Path(S)/'known'; known.OUT.mkdir(exist_ok=True)
import shutil; [shutil.copy(f'/home/user/tess-moving-objects/known/s0019_c1_ccd{c}.json',known.OUT) for c in (1,2,4)]
t=F.t; xx,yy=Q[:,0],Q[:,1]
for c in (1,2,3,4):
    K=[o for o in known.load_known(19,1,c,log=lambda *a,**k:0) if o['V']<16 and len(o.get('track',[]))>3]; near=[]
    for o in K:
        A=np.array(o['track']); a,b=[np.interp(t,A[:,0],A[:,j],np.nan,np.nan) for j in (1,2)]
        for rn,ry in (('row',b),('mirrored row',2047-b)):
            for cn,cx in (('same',a%512),('mirror',511-a%512)):
                D=np.hypot((cx-xx%512+256)%512-256,ry-yy); 
                if np.isfinite(D).any() and (D<4).sum()>5: near.append((o['name'],o['V'],rn,cn,int((D<4).sum()),'bins within 4 px'))
    print('CCD',c,'bodies V<16:',len(K),'crossing a ghost place of the track:',near)
