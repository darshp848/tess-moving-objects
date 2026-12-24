"""Does light of neighbours pull the place? The fit again with a curved sky (plane plus three second-order terms) and a smaller circle. Shift in arcsec on the chip axes."""
import glob; from m5 import *; R={}
for p in sorted(glob.glob(S5+'meas_*.json')):
    if not any(t in p for t in('160303','190222','230123','230128','150308','200317')): continue
    m=json.load(open(p)); F=load(m['id']); P,*_=build(F); d,v,X,Y=F.cut(m['x'],m['y']); o=[]
    for rad in(2.,1.4):
        g=(np.hypot(xx-(m['x']-X),yy-(m['y']-Y))<rad*F.f)&(v>0); T=np.stack([np.ones_like(xx),xx,yy]+([xx*xx,xx*yy,yy*yy] if rad==2. else []),-1)[g]; e=np.sqrt(1/v[g]+np.clip(P.at(m['x']-X,m['y']-Y)[g],0,None)*m['flux']/F.gain)
        def r(q): A=np.c_[P.at(q[0],q[1])[g],T]/e[:,None]; c=np.linalg.lstsq(A,d[g]/e,rcond=None)[0]; return A@c-d[g]/e
        q=least_squares(r,[m['x']-X,m['y']-Y],x_scale=.1).x; o+=[(X+q[0]-m['x'])*PIX,(Y+q[1]-m['y'])*PIX]
    R[m['image']]=o; print(m['image'],'curved sky %+.3f %+.3f  plane, 1.4 widths %+.3f %+.3f'%tuple(o),'error %.3f'%m['e_ra'],flush=True)
json.dump(R,open(S5+'near.json','w'))
