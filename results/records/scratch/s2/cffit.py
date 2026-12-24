import pickle,numpy as np; from scipy.optimize import least_squares; from scipy.ndimage import gaussian_filter
out,n=pickle.load(open('cfl2.pkl','rb')); E,N=np.meshgrid(n,n); sel=(abs(E-1)<5)&(abs(N-2)<4.5); res=[]
mof=lambda r2,w:(1+r2/w**2/3)**-3/(np.pi*1.5*w**2)
for k,im,zp,wd,nb,p in out:
    f=lambda m:10**(-.4*(m-zp)); w=wd*.187; ps=.185**2
    def mod(q,obj=True):
        s=q[0]*mof((E-q[1])**2+(N-q[2])**2,w); 
        if obj: S=np.sqrt(w**2+q[6]**2); s=s+q[3]*mof((E-q[4])**2+(N-q[5])**2,S)
        return (s*ps*1.0+q[7])
    sig=nb; F0=f(22.4); g=lambda q:((mod(q*sc)-im)[sel]/sig)
    sc=np.array([F0,1,1,F0,1,1,1,sig]); b=None
    for x in ((1.1,2.8,1.,1.4),(1.1,2.8,.5,1.)):
        r=least_squares(g,[1,x[0],x[1],.4,x[2],x[3],.7,0],bounds=([0,-1,1,0,-3,-2,0,-5],[3,3,5,5,4,2.6,4,5])); 
        if b is None or r.cost<b.cost: b=r
    q=b.x*sc; g1=lambda q:((mod(np.r_[q[:3],0,0,0,1,q[3]]*sc)-im)[sel]/sig); r1=least_squares(g1,[1,1.1,2.8,0]); C=np.linalg.pinv(b.jac.T@b.jac)*2.5; e=np.sqrt(np.diag(C)) # neighbouring samples are correlated
    print(k,'star r %.2f at %.2f %.2f | object r %.2f +- %.2f at %.2f+-%.2f %.2f+-%.2f, extra width %.2f+-%.2f | chi2 star only %.0f, both %.0f (n %d)'%(zp-2.5*np.log10(q[0]),q[1],q[2],zp-2.5*np.log10(q[3]),1.09*e[3]/b.x[3],q[4],e[4],q[5],e[5],q[6],e[6],2*r1.cost,2*b.cost,sel.sum())); res.append((q,e,p))
d=np.array([[a[0][4]-a[0][1],a[0][5]-a[0][2]] for a in res]); print('object minus star, arcsec E N',d.round(2).tolist(),' predicted change 1->4: -0.32 -0.30')
print('object minus prediction with star as tie (star at 1.03/1.14/1.25/1.35, 2.66/2.76/2.86/2.96):',[(round(a-0+s,2),round(b+t,2)) for (a,b),s,t in zip(d,(1.03,1.14,1.25,1.35),(2.66,2.76,2.86,2.96))])
