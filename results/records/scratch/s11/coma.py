from ap import *
from scipy.signal import fftconvolve
h,S=pickle.load(open(SC/'orbit_h.pkl','rb')); C=f.Cloud(S,1500,-100,115)
L=[('DECam 15 Feb g',58529.3215,'190215_074213','g',21.05),('DECam 27 Feb i',58541.3918,'190227_092325','i',20.35),('VST 13 Mar r',58555.39218,'31.890','r',20.55),('VST 18 Mar g',58560.38992,'32.044','g',21.05)]
Fr=[]
for n,m,src,b,mg in L:
    p=SC/f'fh_{src}.pkl'
    if p.exists(): F,E,N=pickle.load(open(p,'rb'))
    else:
        ra,de,_,_=C.middle(m,'decam'); E,N=f.offsets(C.at(m,'decam'),ra,de); F=Frame(vst(SC/'vst'/f'IMG.{src}.fits',ra,de) if 'VST' in n else decam(src,ra,de),ra,de,b); pickle.dump((F,E,N),open(p,'wb'))
    k=np.polyfit(E,N,1); t=(E-np.median(E))
    Fr.append((n,F,E,N,k,10**(-.4*(mg-22.5)))); print(n,'zp stars',F.nz,'sky',round(F.sb,2),'good',F.good.mean().round(2),'line half length 95%',np.percentile(np.abs(t),95).round(1),flush=True)
# along-line coordinate of one orbit is nearly the same (scaled) in all frames: scale by the size of each cloud
sc=[np.std(E) for _,F,E,N,k,_ in Fr]; print('scale',np.round(np.array(sc)/sc[0],2),'rank correlation',[round(float(np.corrcoef(Fr[0][2],x[2])[0,1]),3) for x in Fr])
res={}
def maps(F,fw,ex):
    """Amplitude and weight at each place: model = A*ex*profile + constant, on good pixels, box 75 arcsec."""
    s=fw/2.355; r=np.arange(-75,75+PX/2,PX); X,Y=np.meshgrid(r,r); R=np.hypot(X,Y); P=np.exp(-R**2/2/s**2)/(2*np.pi*s*s)*ex; P[R>75]=0; B=(R<75).astype(float); g=F.good.astype(float); V=np.where(F.good,F.V-np.median(F.V[F.good]),0); c=lambda a,b:fftconvolve(a,b,'same'); n=c(g,B); sp=c(g,P); spp=c(g,P*P); sv=c(V,B); spv=c(V,P); det=spp-sp*sp/np.maximum(n,1); num=spv-sp*sv/np.maximum(n,1); full=spp/np.maximum((P*P).sum(),1e-30); return num,np.where(full>.35,det,0)
for fw in (1.3,5,10,15,20,30):
    M=[]
    for n,F,E,N,k,ex in Fr:
        num,det=maps(F,fw,ex); sd=1.48*np.median(np.abs(F.V[F.good]-np.median(F.V[F.good])))
        A=np.where(det>0,num/np.maximum(det,1e-30),np.nan); q=np.abs(F.X)<70; q&=np.abs(F.Y)<70; a=A[q&np.isfinite(A)]; s=1.48*np.median(np.abs(a-np.median(a))); M.append((A-np.median(a),s))          # empirical scatter of A per frame
    def best(off):
        b=(-9,)
        for u in np.arange(-18,18.1,1.5):
            for v in (-3,-1.5,0,1.5,3):
                num=den=0; per=[]
                for (n,F,E,N,k,ex),(A,s),(ox,oy),z in zip(Fr,M,off,sc):
                    e=np.median(E)+u*z/sc[0]; y=np.polyval(k,e)+v; i=int(round((e+ox+HALF)/PX)); j=int(round((y+oy+HALF)/PX)); a=A[j,i]; per.append(a)
                    if np.isfinite(a): num+=a/s**2; den+=1/s**2
                if den>0 and num/np.sqrt(den)>b[0]: b=(num/np.sqrt(den),num/den,1/np.sqrt(den),u,v,per)
        return b
    r=best([(0,0)]*4); rng=np.random.default_rng(1); c=[]
    while len(c)<300:
        o=rng.uniform(-50,50,(4,2))
        if (np.hypot(*o.T)>25).all(): c.append(best(o))
    cs=np.array([x[0] for x in c]); ca=np.array([x[1] for x in c]); print(f'FWHM {fw}: best S/N {r[0]:.1f} A {r[1]:.2f} +- {r[2]:.2f} at u {r[3]} v {r[4]}, per frame A',np.round(r[5],2),'scatter',[round(float(m[1]),2) for m in M],'| controls: median S/N',np.median(cs).round(1),'99%',np.percentile(cs,99).round(1),'p',round((1+(cs>=r[0]).sum())/301,3),'| A upper 95%',round(float(r[1]+1.65*np.std(ca)),2),flush=True)
