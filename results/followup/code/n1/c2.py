"""Rule C2: CFHT r frames of 13 and 14 December 2009. c2.py WORK"""
from frame import *; from scipy.ndimage import map_coordinates, maximum_filter
W=sys.argv[1]; of=R+'n1_orbit3.json'; NI={13:[1147813,1147814,1147815,1147816,1147817],14:[1148015,1148016,1148017,1148018,1148019]}; LAY='ls-dr10'; ST=.2; HW=125.; g=np.arange(-HW,HW+ST/2,ST); GE,GN=np.meshgrid(g,g); cen=(28.9634,16.7347)
FR={}
for n,ids in NI.items():
    for i in ids:
        H=fits.open(f'{W}/cfht/{i}.fits'); hd=H[0].header; mj=hd['MJD-OBS']+hd['EXPTIME']/2/86400; zp=hd['PHOT_C']+hd['PHOT_K']*(hd['AIRMASS']-1)+2.5*np.log10(hd['EXPTIME']); ch=[]; G=gaia(*cen,.07,W,LAY); G=G[G['Gmag']<22.5]
        for x in H[1:]:
            if x.data is None or min(x.data.shape)<60: continue
            A=x.data.astype(float); w=WCS(x.header); st=stars(A,w,G,mj); 
            m=np.median(st[:,:2],0) if len(st)>=3 else None; bad=~np.isfinite(A)|(A<=0); A=np.where(bad,np.nan,A-np.median(A[~bad])); ch.append((x.name,A,w,m,st))
        k=max(range(len(ch)),key=lambda q:len(ch[q][4])); sig=np.median(np.concatenate([q[4][:,2] for q in ch])); FR[i]=dict(night=n,mjd=mj,zp=zp,sig=sig*.186,ch=ch); print(i,hd['FILTER'],Time(mj,format='mjd').iso[:19],'fwhm %.2f'%(sig*.186*2.355),'chips',[(q[0],len(q[4]),None if q[3] is None else q[3].round(2).tolist(),(1.48*np.median(abs(q[4][:,:2]-q[3]),0)).round(2).tolist() if len(q[4])>2 else None) for q in ch],flush=True)
def onto(f,ra0,de0):
    """Frame on the E, N grid centred at ra0, de0, flux scaled to zero point 30."""
    ra=ra0+GE/3600/np.cos(np.radians(de0)); de=de0+GN/3600; o=np.full(GE.shape,np.nan)
    for _,A,w,m,_s in f['ch']:
        X,Y=w.all_world2pix(ra,de,0); m=m if m is not None else np.zeros(2); X,Y=X+m[0],Y+m[1]; ok=(X>1)&(X<A.shape[1]-2)&(Y>1)&(Y<A.shape[0]-2)
        if ok.any(): v=map_coordinates(np.nan_to_num(A,nan=-1e9),[Y[ok],X[ok]],order=1); v[v<-1e4]=np.nan; o[ok]=v
    med=np.nanmedian(o); return (o-med)*10**(.4*(30-f['zp']))
def sn_map(I,sig):
    bad=~np.isfinite(I); s=sig/ST; d=np.where(bad,0,I); c=1.48*np.median(abs(d[~bad])); u_=((~bad)&(abs(d)<4*c)).astype(float); bg=gaussian_filter(d*u_,30)/np.maximum(gaussian_filter(u_,30),.05); d=np.where(bad,0,d-bg); F=gaussian_filter(d,s)*4*np.pi*s**2; ok=gaussian_filter((~bad).astype(float),s)>.98; n=1.48*np.median(abs(F[ok]-np.median(F[ok]))); return np.where(ok,F/n,0),F,n,d
def main():
    P={}; X_,c_,ep=load(of); Xd=draw(X_,c_,3000)
    for n,ids in NI.items():
        t=[FR[i]['mjd'] for i in ids]; tm=float(np.mean(t)); r,d=sky(Xd,ep,t+[tm],'cfht',8.); sig=float(np.median([FR[i]['sig'] for i in ids])); I=[onto(FR[i],r[k,0],d[k,0]) for k,i in enumerate(ids)]; e,q=off(r[-1],d[-1],r[-1,0],d[-1,0]); S_,F,nz,D=sn_map(np.nanmedian(np.array(I),0),sig); each=[sn_map(v,FR[i]['sig'])[0] for v,i in zip(I,ids)]; o=[i for m,k in NI.items() if m!=n for i in k]; O=sn_map(np.nanmedian(np.array([onto(FR[i],r[-1,0],d[-1,0]) for i in o]),0),float(np.median([FR[i]['sig'] for i in o])))[0]
        C=lsraw(r[-1,0],d[-1,0],HW+5,LAY,W); C=C[[str(z).strip()!='DUP' for z in C['type']]]; ce,cn=off(C['ra'],C['dec'],r[-1,0],d[-1,0]); P[n]=dict(ra=float(r[-1,0]),dec=float(d[-1,0]),t=tm,cov=np.cov(e,q),S=S_,F=F,nz=nz,D=D,each=each,O=O,sig=sig,ce=np.array(ce),cn=np.array(cn),cr=22.5-2.5*np.log10(np.maximum(C['flux_r'],1e-3)),I=I); print('night',n,'place %.5f %+.5f'%(r[-1,0],d[-1,0]),'depth5 r %.2f'%(30-2.5*np.log10(5*nz)),'fwhm %.2f'%(sig*2.355))
        pk=np.argwhere((S_==maximum_filter(S_,9))&(S_>=8)); L=[]
        for a,b in pk:
            E,N=g[b],g[a]; oth=O[max(0,a-2):a+3,max(0,b-2):b+3].max(); near=np.hypot(ce-E,cn-N); ne=sum(m[max(0,a-3):a+4,max(0,b-3):b+4].max()>=3 for m in each); p=D[max(0,a-15):a+16,max(0,b-15):b+16]; wd=np.nan
            if p.shape==(31,31): y,x=np.mgrid[-15:16,-15:16]; z=np.arange(.8,12,.2); wd=z[int(np.argmax([(p*np.exp(-(x*x+y*y)/2/v**2)).sum()/v for v in z]))]*ST/sig
            L.append(dict(E=float(E),N=float(N),sn=float(S_[a,b]),other=float(oth),cat=float(near.min()) if len(near) else 99.,frames=int(ne),width=float(wd),mag=float(30-2.5*np.log10(F[a,b]))))
        P[n]['L']=L; q_=[l for l in L if l['other']<3.5 and l['cat']>1 and l['frames']>=4 and .7<=l['width']<=1.4]; P[n]['C']=q_; print('  peaks',len(L),'candidates anywhere on the grid',len(q_))
    iv={n:np.linalg.inv(P[n]['cov']+np.eye(2)*.09) for n in P}
    def inside(n,o): return [l for l in P[n]['C'] if (v:=np.array([l['E']-o[0],l['N']-o[1]]))@iv[n]@v<5.99]
    def pairs(o): return [(a,b) for a in inside(13,o) for b in inside(14,o) if abs(a['E']-b['E'])<=.5 and abs(a['N']-b['N'])<=.5]
    for n in P: print('night',n,'candidates in the region:',[{k:round(v,2) for k,v in l.items()} for l in inside(n,(0,0))])
    print('PAIRS at the predicted place:',len(pairs((0,0)))); [print('  ',a,b) for a,b in pairs((0,0))]
    w,v=np.linalg.eigh(P[13]['cov']); ac=v[:,0]; rng=np.random.default_rng(13); s=rng.uniform(15,60,50)*rng.choice([-1,1],50); c=[len(pairs(ac*x)) for x in s]; print('control: shifted lines with a pair',sum(q>0 for q in c),'of 50; candidates per shifted line',np.mean([len(inside(13,ac*x)) for x in s]).round(2),np.mean([len(inside(14,ac*x)) for x in s]).round(2)); allp=[(a,b) for a in P[13]['C'] for b in P[14]['C'] if abs(a['E']-b['E'])<=.5 and abs(a['N']-b['N'])<=.5]; print('pairs anywhere on the 250 arcsec grid:',[(round(a['E'],1),round(a['N'],1),round(a['sn'],1),round(b['sn'],1),round(a['mag'],2),round(b['mag'],2)) for a,b in allp]); pickle.dump(P,open(W+'/c2.pkl','wb')); return P
if __name__=='__main__': main()
