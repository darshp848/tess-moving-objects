# rule 4: stretch along the motion of the unknown and of known points, Sector 2
from sclean import *; from scipy.optimize import least_squares
if not (d/'R.npy').exists(): cl('cube.npy','',keep=True)
R=np.load(d/'R.npy',mmap_mode='r'); IV=np.load(d/'IV.npy',mmap_mode='r'); h=6; F=json.load(open(W+'known.json'))['fwd']; from scipy.interpolate import CubicSpline
for id_ in ('fwd x1545 y1356','fwd x171 y420','fwd x1475 y532','fwd x1410 y378','fwd x1068 y127'):
    q=[a for a in F if a['id']==id_][0]['track']; xy=CubicSpline(q['btjd'],w.all_world2pix(np.c_[q['ra'],q['dec']],0))(t); dv=np.gradient(xy,t,axis=0)/24; ok=(xy>h+2).all(1)&(xy<2040).all(1); A=prf.model(s,c,k,*xy[T//2]); y_=[];i_=[];pp=[]
    # template: PRF smeared by s along the motion, summed with weights in the frame of the track, all bins fitted together by matched sums
    v=xy[-1]-xy[0]; v/=np.hypot(*v); gx=np.array([-1.5,-1,-.5,0,.5,1,1.5]); sm=lambda sg: np.exp(-.5*gx**2) if sg==0 else np.exp(-.5*gx**2)
    J=[b for b in np.where(ok)[0] if m[tuple((np.rint(xy[b])//128).astype(int)[::-1])]]; J=J[::2]
    def z(sg,da,dc,full=False):
        a=b=0.
        for blk in (0,):
            for b_ in J:
                cx,cy=np.rint(xy[b_]).astype(int); px,py=xy[b_]+da*v+dc*np.array([-v[1],v[0]])-[cx,cy]; o=np.concatenate([g*sg*v[None]+u*dv[b_][None] for g in gx for u in (-1/3,0,1/3)]); wt=np.repeat(np.exp(-.5*gx**2),3); wt/=wt.sum()
                K=np.tensordot(wt,prf.stamp(A,px+o[:,0],py+o[:,1],h),1); a+=(K*R[b_,cy-h:cy+h+1,cx-h:cx+h+1]).sum(); b+=(K*K*IV[b_,cy-h:cy+h+1,cx-h:cx+h+1]).sum()
        return (a,b)
    best=None; tab=[]
    for sg in (0,.35,.7,1.,1.4,1.9,2.5):
        cur=(-1,)
        for da in (-1,-.5,0,.5,1):
            for dc in (-.4,0,.4):
                a,b=z(sg,da,dc); 
                if a/np.sqrt(b)>cur[0]: cur=(a/np.sqrt(b),da,dc,a/b)
        tab.append((sg,*cur))
    Z=np.array([r[1] for r in tab]); S_=np.array([r[0] for r in tab]); dchi=(Z.max()**2-Z**2); print(id_,'bins',len(J),[(r[0],round(r[1],2),r[2],r[3],round(r[4],2)) for r in tab],'best s',S_[Z.argmax()],'1-sigma set',S_[dchi<1],flush=True)
