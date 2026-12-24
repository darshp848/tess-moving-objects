S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,io,os,csv,time,pickle,numpy as np,requests; sys.path.insert(0,S); import d18; from scipy.optimize import least_squares
I=[('c4d_170316_070319','z',194.73069,24.70939),('c4d_170329_051349','g',194.47895,24.82802),('c4d_170329_051504','r',194.47881,24.82807),('c4d_170522_013310','g',193.51070,24.93196),('c4d_180214_080406','r',196.55373,23.80414),('c4d_180314_062626','r',196.14043,24.14351),('c4d_180314_062753','g',196.14028,24.14349),('c4d_210220_090216','i',200.53772,22.16663),('c4d_210601_010217','i',198.80092,22.69747),('c4d_210601_010557','i',198.80089,22.69741)]
def cat(ra,de):
    f=S+f'lz_{ra:.2f}.csv'
    if not os.path.exists(f):
        q=f"SELECT ra,dec,flux_g,flux_r,flux_i,flux_z,type FROM ls_dr10.tractor WHERE ra BETWEEN {ra-.06} AND {ra+.06} AND dec BETWEEN {de-.05} AND {de+.05} AND type='PSF' AND flux_r BETWEEN 5 AND 600"
        for k in range(4):
            r=requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=(20,90))
            if r.ok and r.text.startswith('ra'): open(f,'w').write(r.text); break
            time.sleep(3)
        else: raise RuntimeError(r.text[:200])
    return np.genfromtxt(f,delimiter=',',names=True,dtype=None,encoding=None)
out=[]
for k,b,ra,de in I:
    c=[l for l in d18.lst(ra,de) if l[1]==k][0][0]; a,w=d18.ccd(c); a=np.array(a,float); a[a==0]=np.nan; K=cat(ra,de); f=K['flux_'+b]; ok=np.isfinite(f)&(f>5)
    def shape(x,y,free=True,p0=None,n=11):
        X,Y=int(round(x)),int(round(y)); s=a[Y-n:Y+n+1,X-n:X+n+1]; 
        if s.shape!=(2*n+1,2*n+1) or not np.isfinite(s).all(): return None
        yy,xx=np.mgrid[-n:n+1,-n:n+1]; e=1.48*np.median(abs(s-np.median(s)))
        def m(p): 
            sx=p[3];sy=p[4] if free else p[3]; th=p[5] if free else 0; u=(xx-p[1])*np.cos(th)+(yy-p[2])*np.sin(th); v=-(xx-p[1])*np.sin(th)+(yy-p[2])*np.cos(th); return p[0]*(1+(u/sx)**2/3+(v/sy)**2/3)**-3+p[-1]
        g=lambda p:((m(p)-s)/np.sqrt(e**2+np.maximum(s-np.median(s),0)*.25)).ravel(); q=[max(s[n-1:n+2,n-1:n+2].max()-np.median(s),e),x-X,y-Y]+([2.2,2.2,.3] if free else [2.2])+[np.median(s)]
        r=least_squares(g,q,x_scale=np.maximum(np.abs(q),.3),loss='soft_l1'); J=np.linalg.pinv(r.jac.T@r.jac); return r.x,np.sqrt(np.diag(J)),X,Y,e
    st=[]
    for r in K[ok]:
        x,y=w.all_world2pix(r['ra'],r['dec'],0); q=shape(float(x),float(y),False) if 15<x<a.shape[1]-15 and 15<y<a.shape[0]-15 else None
        if q and q[0][0]/q[1][0]>8 and 1<q[0][3]<5: st.append((q[0][3],q[0][0]*q[0][3]**2,r['flux_'+b],(q[2]+q[0][1]-x),(q[3]+q[0][2]-y)))
    st=np.array(st); wd=np.median(st[:,0]); zp=np.median(st[:,2]/st[:,1]); zs=1.48*np.median(abs(st[:,2]/st[:,1]/zp-1)); x,y=map(float,w.all_world2pix(ra,de,0)); q=shape(x,y,False); qe=shape(x,y,True)
    fl=q[0][0]*q[0][3]**2*zp
    # flux at fixed star width
    n=11;X,Y=q[2],q[3];s=a[Y-n:Y+n+1,X-n:X+n+1];yy,xx=np.mgrid[-n:n+1,-n:n+1];pf=(1+((xx-q[0][1])**2+(yy-q[0][2])**2)/wd**2/3)**-3;Z=np.c_[pf.ravel(),np.ones(pf.size)]; m_=(np.hypot(xx,yy)<9).ravel(); 
    if k=='c4d_210220_090216': m_&=~((s>pf*q[0][0]*1.5+q[0][4]+4*q[4])&(np.hypot(xx,yy)>3)).ravel()
    co=np.linalg.lstsq(Z[m_],s.ravel()[m_],rcond=None)[0]; er=q[4]/np.sqrt((pf.ravel()[m_]**2).sum()); fx=co[0]*wd**2*zp; mg=22.5-2.5*np.log10(fx); px,py=X+q[0][1]-np.median(st[:,3]),Y+q[0][2]-np.median(st[:,4]); r2,d2=map(float,w.all_pix2world(px,py,0))
    sg=(np.hypot(q[1][1],q[1][2])/1.41+0.0)*.262; print(k,b,'mag %.2f +- %.2f'%(mg,1.086*er/co[0]),'stars',len(st),'zp scatter %.2f'%zs,'width px obj %.2f +- %.2f, stars %.2f (sd %.2f)'%(q[0][3],q[1][3],wd,1.48*np.median(abs(st[:,0]-wd))),'elongation %.2f'%(max(qe[0][3:5])/min(qe[0][3:5])),'RA %.6f Dec %.6f'%(r2,d2),'centroid err %.2f, frame shift removed %.2f %.2f px'%(sg,np.median(st[:,3]),np.median(st[:,4])),flush=True)
    out.append(dict(image=k,band=b,mag=float(mg),err=float(1.086*er/co[0]),ra=r2,dec=d2,sig=float(np.hypot(sg,.04))))
json.dump(out,open(S+'phot3.json','w'))
