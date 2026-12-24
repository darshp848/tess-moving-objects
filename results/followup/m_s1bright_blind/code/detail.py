# close look at one set: place, S/N, width, brightness per image; stack against stars
from ana import *
from scipy.optimize import least_squares
import sys
s=int(sys.argv[1]); use=sys.argv[2] if len(sys.argv)>2 else 'A'; SP=setpos(); D={k:pickle.load(open(f'p_{k}.pkl','rb')) for k in KS}; r0=[q for q in json.load(open('sets.json')) if q['set']==s][0]; sh=np.array(r0[use+'_shift'])
d=pd.read_csv('places.csv'); L=json.load(open('lists.json')); rows=[]; W=16; stS=0;stP=0;stW=0
def samp1(M,u,v):
    a,b=(v+110)/.25,(u+110)/.25; f=np.isfinite(M); return float(map_coordinates(np.where(f,M,0),[[a],[b]],order=1)[0]) if f[int(round(a)),int(round(b))] else np.nan
yy,xx=np.mgrid[-W:W+1,-W:W+1]; ST=[]
def ker(P,sa,sb,th):
    if sa<.05 and sb<.05: return P
    c,q=np.cos(th),np.sin(th); a=(xx*c+yy*q)/max(sa,.15); b=(-xx*q+yy*c)/max(sb,.15); g=np.exp(-(a*a+b*b)/2); return fftconvolve(P,g/g.sum(),'same')
for i,k in enumerate(KS):
    p=D[k]; u,v=SP[s,i]+sh; q=d[(d.set==s)&(d.image==k)].iloc[0]; best_=None
    for I in p['sci']:
        x,y=I.bwd([u],[v])[0]; xi,yi=int(round(x)),int(round(y))
        if not(W<xi<2*H-W and W<yi<2*H-W): continue
        dd=I.sky(I.raw); st=dd[yi-W:yi+W+1,xi-W:xi+W+1].astype(float); cr=I.crays(dd)[yi-W:yi+W+1,xi-W:xi+W+1]
        if np.isfinite(st).mean()<.9: continue
        best_=(I,st,cr,xi,yi,x,y); break
    row=dict(image=k,band=I.band,listed=[float(q.ra_deg),float(q.dec_deg)],snA=samp1(p['A'],u,v),snB=samp1(p['B'],u,v),fixed_SN=samp1(p['Ft']/p['Et'],u,v),n_other=int(samp1(p['N'].astype(float),u,v)),fixed_3sig_mag=22.5-2.5*np.log10(3*samp1(p['Et'],u,v)))
    if best_ is None: row['note']='no data'; rows.append(row); ST.append(None); print(row); continue
    I,st,cr,xi,yi,x,y=best_; g=np.isfinite(st)&~cr; fitr=(np.hypot(xx,yy)<9)&g; z=np.nan_to_num(st); Pp=np.pad(I.psf.astype(float),W-R0); sd=np.sqrt(I.sig**2)
    mod=lambda t,ext: t[0]*ndshift(ker(Pp,abs(t[4]),abs(t[5]),t[6]) if ext else Pp,(t[2],t[1]),order=3)+t[3]
    f0=(Pp*z).sum()/(Pp**2).sum(); f0=max(f0,3*sd/np.sqrt((Pp**2).sum()))
    bestf=None
    for ix,iy in((0,0),(2,0),(-2,0),(0,2),(0,-2)):
        o=least_squares(lambda t:((z-mod(t,0))/sd)[fitr],[f0,x-xi+ix,y-yi+iy,0],diff_step=1e-3,x_scale=[abs(f0),1,1,sd],bounds=([-np.inf,x-xi-5,y-yi-5,-.3*sd],[np.inf,x-xi+5,y-yi+5,.3*sd]))
        if bestf is None or o.cost<bestf.cost: bestf=o
    o=bestf; C=np.linalg.pinv(o.jac.T@o.jac); e=np.sqrt(np.diag(C)); e2=None
    for th in(0,.8,1.6,2.4):
        w=least_squares(lambda t:((z-mod(t,1))/sd)[fitr],[*o.x,1.5,.7,th],diff_step=1e-3,x_scale=[abs(o.x[0])+1,1,1,sd,1,1,1],bounds=([-np.inf,x-xi-6,y-yi-6,-.31*sd,0,0,-9],[np.inf,x-xi+6,y-yi+6,.31*sd,8,8,9]))
        if e2 is None or w.cost<e2.cost: e2=w
    px=xi+o.x[1]; py=yi+o.x[2]; U,V=I.fwd([px],[py])[0]; cd=np.cos(np.radians(L[k]['de'])); ra=L[k]['ra']+U/3600/cd; de=L[k]['de']+V/3600
    fl=o.x[0]*I.sc; ef=e[0]*I.sc; tx=e2.x; sg=sorted([(abs(tx[4]),tx[6]),(abs(tx[5]),tx[6]+np.pi/2)],reverse=True)
    # sky direction of the long axis
    U2,V2=I.fwd([px+5*np.cos(sg[0][1])],[py+5*np.sin(sg[0][1])])[0]; pa=np.degrees(np.arctan2(U2-U,V2-V))%180
    row.update(place=[ra,de],off_from_listed=[float(U-SP[s,i,0]),float(V-SP[s,i,1])],err=float(np.hypot(*e[1:3])/np.sqrt(2)*PX),SN=float(fl/ef),mag=float(22.5-2.5*np.log10(fl)) if fl>0 else None,mag_err=float(1.0857*ef/fl) if fl>0 else None,star_fwhm=float(I.fwhm),dchi2_wide=float(2*(o.cost-e2.cost)),extra_sig_major=float(sg[0][0]*PX),extra_sig_minor=float(sg[1][0]*PX),pa=float(pa),flux_wide=float(tx[0]*I.sc),mag_wide=float(22.5-2.5*np.log10(tx[0]*I.sc)) if tx[0]>0 else None)
    apm=np.hypot(xx-(px-xi),yy-(py-yi))<=2.5/PX; af=(z*apm*g).sum()*apm.sum()/max((apm&g).sum(),1)*I.sc-np.nan_to_num(samp1(p['Bt'],u,v)); ae=I.sig*I.sc*np.sqrt(apm.sum())*p['norm'][1]
    row.update(ap5_mag=float(22.5-2.5*np.log10(af)) if af>0 else None,ap5_mag_err=float(1.0857*ae/af) if af>0 else None,seeing_fwhm_header=float(np.load(I.f)['fwhm']*PX))
    # error check: same star shape and flux planted at 30 empty places of this image, same fit
    rg=np.random.default_rng(3); q_=[]
    while len(q_)<30:
        uu,vv=rg.uniform(-95,95,2)
        if not(abs(samp1(p['A'],uu,vv))<2.5): continue
        X_,Y_=I.bwd([uu],[vv])[0]; a_,b_=int(round(X_)),int(round(Y_))
        if not(W<a_<2*H-W and W<b_<2*H-W): continue
        t_=dd[b_-W:b_+W+1,a_-W:a_+W+1]
        if not np.isfinite(t_).all(): 
            q_.append((np.nan,)*3); continue
        t_=t_+o.x[0]*ndshift(Pp,(Y_-b_,X_-a_),order=3); f_=(np.hypot(xx,yy)<9)
        o_=least_squares(lambda t:((t_-mod(t,0))/sd)[f_],[o.x[0],X_-a_+.5,Y_-b_-.5,0],diff_step=1e-3,x_scale=[abs(f0),1,1,sd],bounds=([-np.inf,X_-a_-5,Y_-b_-5,-.3*sd],[np.inf,X_-a_+5,Y_-b_+5,.3*sd])); q_.append((o_.x[1]-X_+a_,o_.x[2]-Y_+b_,o_.x[0]/o.x[0]))
    q_=np.array(q_); mm=lambda z_:1.4826*np.nanmedian(abs(z_-np.nanmedian(z_))); row['err_planted']=float(np.hypot(mm(q_[:,0]),mm(q_[:,1]))/np.sqrt(2)*PX); row['flux_err_planted']=float(mm(q_[:,2]))
    rows.append(row); print({a:(np.round(b,5).tolist() if not isinstance(b,(str,type(None))) else b) for a,b in row.items()},flush=True)
    ST.append((I,k,u,v,U,V))
g=[r for r in rows if 'off_from_listed' in r and r['SN']>3]; O=np.array([r['off_from_listed'] for r in g]); e=np.array([np.hypot(max(r['err'],r['err_planted']),.02) for r in g]); w=1/e**2
for _ in range(5):
    m=(O*w[:,None]).sum(0)/w.sum(); R=O-m; bad=np.hypot(*R.T)>np.maximum(6*e,1.2); w=np.where(bad,0,1/e**2)
print('common shift E,N',m.round(3),'residuals'); [print(r['image'],r['band'],a.round(2),'err %.2f'%x,'out' if b else '') for r,a,x,b in zip(g,R,e,bad)]
print('rms of kept',np.sqrt((R[~bad]**2).mean(0)).round(3),'chi2',((R[~bad]/e[~bad,None])**2).sum().round(1),'dof',2*(~bad).sum()-2)
# stack at the common shift place, on sky axes, 0.2 arcsec grid; same for stars
gg=np.arange(-8,8.01,.2); GU,GV=np.meshgrid(gg,gg); S=np.zeros(GU.shape);Wt=np.zeros(GU.shape);PS=np.zeros(GU.shape);FX=np.zeros(GU.shape);tiles=[]
for i,k in enumerate(KS):
    if ST[i] is None: tiles.append(None); continue
    I=ST[i][0]; u,v=SP[s,i]+m; dd=I.sky(I.raw); bad_=~np.isfinite(dd)|I.crays(dd); xy=I.bwd((GU+u).ravel(),(GV+v).ravel()); a=map_coordinates(np.where(bad_,0,dd),[xy[:,1],xy[:,0]],order=1).reshape(GU.shape)*I.sc; f=map_coordinates((~bad_).astype(float),[xy[:,1],xy[:,0]],order=1).reshape(GU.shape)>.9
    tiles.append((a/(I.sig*I.sc),f)); w=1/(I.sig*I.sc)**2*f; S+=a*w; Wt+=w; x0,y0=I.bwd([u],[v])[0]; pp=map_coordinates(I.psf,[xy[:,1].reshape(GU.shape)-y0+R0,xy[:,0].reshape(GU.shape)-x0+R0],order=3); PS+=pp*w
S/=Wt; PS/=Wt; np.savez(f'stack_{s}.npz',S=S,PS=PS,Wt=Wt)
def prof(M):
    rr=np.hypot(GU,GV); bg=np.median(M[(rr>6)&(rr<8)]); return np.array([(M[rr<r]-bg).sum() for r in(1,1.5,2,2.5,3,4,5)])
a,b=prof(S),prof(PS); print('growth curve r=1,1.5,2,2.5,3,4,5 arcsec: source',(a/a[0]).round(2),'stars',(b/b[0]).round(2)); 
def mom(M,sg=1.2):
    rr=np.hypot(GU,GV); q=M-np.median(M[(rr>6)&(rr<8)]); w=np.exp(-rr**2/2/sg**2)*q; t=w.sum(); cx,cy=(w*GU).sum()/t,(w*GV).sum()/t; w=np.exp(-((GU-cx)**2+(GV-cy)**2)/2/sg**2)*q; t=w.sum(); return (w*(GU-cx)**2).sum()/t,(w*(GV-cy)**2).sum()/t,(w*(GU-cx)*(GV-cy)).sum()/t
for n,M in(('source',S),('stars',PS)): print(n,'weighted moments EE NN EN',np.round(mom(M),3))
# stack fit: star stack convolved with an elliptical Gaussian, sky axes (x=E,y=N)
def fitst(M,Q,Wm,lab):
    f=(np.hypot(GU,GV)<5); n=np.sqrt(1/Wm); h=np.arange(-8,8.01,.2)
    def md(t):
        c,q=np.cos(t[4]),np.sin(t[4]); a=((GU)*c+(GV)*q)/max(t[2],.1); b=(-(GU)*q+(GV)*c)/max(t[3],.1); g=np.exp(-(a*a+b*b)/2); return t[0]*ndshift(fftconvolve(Q,g/g.sum(),'same'),(t[6]/.2,t[5]/.2),order=1)+t[1]
    R_=None
    for th in(0,.8,1.6,2.4):
        o=least_squares(lambda t:((M-md(t))/n)[f]*.2/PX,[M.max()/Q.max(),0,1,.5,th,0,0],diff_step=1e-3,x_scale=[M.max()/Q.max(),np.median(n),1,1,1,1,1],bounds=([0,-np.inf,0,0,-9,-2,-2],[np.inf,np.inf,8,8,9,2,2]))
        if R_ is None or o.cost<R_.cost: R_=o
    t=R_.x; p0=least_squares(lambda t:((M-t[0]*ndshift(Q,(t[3]/.2,t[2]/.2),order=1)-t[1])/n)[f]*.2/PX,[M.max()/Q.max(),0,0,0],diff_step=1e-3,x_scale=[M.max()/Q.max(),np.median(n),1,1]); e=np.sqrt(np.diag(np.linalg.pinv(R_.jac.T@R_.jac))); a,b,th=(t[2],t[3],t[4]) if t[2]>t[3] else (t[3],t[2],t[4]+np.pi/2)
    out=dict(extra_fwhm_major=2.3548*a,extra_fwhm_minor=2.3548*b,fwhm_err=[2.3548*e[2],2.3548*e[3]],pa_E_of_N=float((90-np.degrees(th))%180),pa_err=float(np.degrees(e[4])),dchi2_point_vs_wide=float(2*(p0.cost-R_.cost)),total_over_point=float(t[0]/p0.x[0])); print('stack fit',lab,{a:np.round(b,2).tolist() for a,b in out.items()}); return out
SF=dict(all=fitst(S,PS,Wt,'all'))
for lab,ii in(('September',range(0,7)),('October',range(7,10)),('g',[1,7,9]),('r+i',[2,4,6,8]),('z',[0,3,5])):
    a=b=c=0
    for i in ii:
        if tiles[i] is None: continue
        I=ST[i][0]; q=1/(I.sig*I.sc)**2*tiles[i][1]; a=a+tiles[i][0]*I.sig*I.sc*q; c=c+q; u,v=SP[s,i]+m; xy=I.bwd((GU+u).ravel(),(GV+v).ravel()); x0,y0=I.bwd([u],[v])[0]; b=b+map_coordinates(I.psf,[xy[:,1].reshape(GU.shape)-y0+R0,xy[:,0].reshape(GU.shape)-x0+R0],order=3)*q
    c=np.maximum(c,1e-9); SF[lab]=fitst(a/c,b/c,c,lab)
json.dump(dict(stack_fit=SF,set=s,common_shift=m.tolist(),images=rows,residuals={r['image']:a.tolist() for r,a in zip(g,R)},growth_source=(a/a[0]).tolist() if 0 else (prof(S)/prof(S)[0]).tolist(),growth_star=(prof(PS)/prof(PS)[0]).tolist()),open(f'detail_{s}.json','w'),default=float); pickle.dump(tiles,open(f'tiles_{s}.pkl','wb'))
