# rule 4: stretch along the motion of the unknown and of known points, Sector 2
from sclean import *; from scipy.optimize import least_squares
if not (d/'R.npy').exists(): cl('cube.npy','',keep=True)
R=np.load(d/'R.npy',mmap_mode='r'); IV=np.load(d/'IV.npy',mmap_mode='r'); h=6; F=json.load(open(W+'known.json'))['fwd']; from scipy.interpolate import CubicSpline
for id_ in ('fwd x1545 y1356','fwd x171 y420','fwd x1475 y532','fwd x1410 y378','fwd x1068 y127'):
    q=[a for a in F if a['id']==id_][0]['track']; xy=CubicSpline(q['btjd'],w.all_world2pix(np.c_[q['ra'],q['dec']],0))(t); dv=np.gradient(xy,t,axis=0)/24; ok=(xy>h+2).all(1)&(xy<2040).all(1); A=prf.model(s,c,k,*xy[T//2]); y_=[];i_=[];pp=[]
    # template: PRF smeared by s along the motion, summed with weights in the frame of the track, all bins fitted together by matched sums
    v=xy[-1]-xy[0]; v/=np.hypot(*v); gx=np.array([-1.5,-1,-.5,0,.5,1,1.5]); sm=lambda sg: np.exp(-.5*gx**2) if sg==0 else np.exp(-.5*gx**2)
    J=[b for b in np.where(ok)[0] if m[tuple((np.rint(xy[b])//128).astype(int)[::-1])]]; 
    def z(sg,da,dc,full=False):
        a=b=0.
        for blk in (0,):
            for b_ in J:
                cx,cy=np.rint(xy[b_]).astype(int); px,py=xy[b_]+da*v+dc*np.array([-v[1],v[0]])-[cx,cy]; o=np.concatenate([g*sg*v[None]+u*dv[b_][None] for g in gx for u in (-1/3,0,1/3)]); wt=np.repeat(np.exp(-.5*gx**2),3); wt/=wt.sum()
                K=np.tensordot(wt,prf.stamp(A,px+o[:,0],py+o[:,1],h),1); a+=(K*R[b_,cy-h:cy+h+1,cx-h:cx+h+1]).sum(); b+=(K*K*IV[b_,cy-h:cy+h+1,cx-h:cx+h+1]).sum()
        return (a,b)
    v0=v; res_={}
    for lab,vv in (('along',v0),('across',np.array([-v0[1],v0[0]]))):
     v=vv; tab=[]
     for sg in (0,.25,.4,.55,.7,.85):
         cur=(-1,)
         for da in (-.3,0,.3):
             for dc in (-.2,0,.2):
                 a,b=z(sg,da,dc); 
                 if a/np.sqrt(b)>cur[0]: cur=(a/np.sqrt(b),da,dc,a/b)
         tab.append((sg,*cur))
     x=np.array([r[0]**2 for r in tab]); y=np.array([r[1]**2 for r in tab]); p=np.polyfit(x,y,2); pk=-p[1]/(2*p[0]); er=1/np.sqrt(max(-p[0],1e-9)); print(id_,lab,'bins',len(J),'z %.2f'%np.sqrt(y[0]),'slope/z0^2 %.3f'%(p[1]/y[0]),'best s^2 %.2f +- %.2f px^2'%(pk,er),'offsets',tab[0][2:4],flush=True)
