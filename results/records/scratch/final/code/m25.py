import json,runpy,sys,numpy as np; import measA as A, measB as B
K,T='250601_032153','1392531-S19'; A.V2[K]=dict(image='c4d_'+K,ra_deg=204.161369,dec_deg=20.273472,filter='r'); A.LIST[:]=[(K,T)]; D=A.D
if __name__=='__main__':
    P=(204.1613443,20.2734523); c=np.cos(np.radians(P[1])); dat=A.load(T); a=A.solve(K,T,3,5000,data=dat); al=A.solve(K,T,2,2200,data=dat); a['alt']=dict(ra=al['ra'],dec=al['dec']); b,F,Ps,R=B.one(K,T,204.161369,20.273472,None,True)
    for n,q in (('A',a),('A quad',al),('B',b)): print(n,'%.7f %.7f x %.2f y %.2f'%(q['ra'],q['dec'],q['x'],q['y']),'minus own prediction %+.3f %+.3f; minus rule place %+.3f %+.3f'%((q['ra']-P[0])*c*3600,(q['dec']-P[1])*3600,(q['ra']-204.161369)*c*3600,(q['dec']-20.273472)*3600),{k:(round(float(v),4)) for k,v in q.items() if k in('n_gaia','rms_E','rms_N','tie_E','tie_N','color_E','color_N','snr','chi2','fit_ex','fit_ey')})
    for f,q in (('A',a),('B',b)): m=json.load(open(D+f'dat/{f}.json')); m[K]=q; json.dump(m,open(D+f'dat/{f}.json','w'),indent=1,default=float)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; d,v,X,Y=F.cut(b['x'],b['y'],12); m=Ps.at(b['x']-X,b['y']-Y)*b['flux']; X,Y=int(b['x']),int(b['y']); w=F.a[max(0,Y-60):Y+61,max(0,X-60):X+61]; s=1/np.sqrt(F.ivm); fg,ax=plt.subplots(1,3,figsize=(15,5))
    for z,i in zip(ax,(w,d,d-m)): z.imshow(i,origin='lower',cmap='gray',vmin=-3*s,vmax=8*s)
    plt.savefig('../look25.png',dpi=60)
