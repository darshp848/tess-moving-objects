"""Rule 6: images of one night added up along the predicted motion, S/N map in offsets from the predicted place, catalog veto, shifted ellipses.
stackt.py PREDFILE ref ref ..."""
import sys; AR=sys.argv[:]; sys.argv=['test1.py']
exec(open('/home/user/tess-moving-objects/results/followup/code_d/s7/test1.py').read().split("if __name__=='__main__':")[0])
from scipy.ndimage import map_coordinates,binary_dilation
def cfht_im(ref,q):
    """CFHT cutout as an Im: CCD that holds most of the region."""
    H=fits.open(O+f'raw_{ref[5:]}.fits'); best=max((h for h in H if h.data is not None and h.data.ndim==2),key=lambda h:(lambda X,Y:min(X,h.data.shape[1]-X,Y,h.data.shape[0]-Y))(*map(float,WCS(h.header).all_world2pix(q['ra'],q['de'],0)))); d=best.data.astype(float); m=np.median(d[d>0]); sd=1.48*np.median(abs(d[d>0]-m)); bad=(d<m-12*sd)|(d>55000); bad=binary_dilation(bad,iterations=2); h=best.header.copy(); h['FWHM']=FW.get(ref,6.); h['MAGZERO']=26.; h['MJD-OBS']=q['mjd']-q['exp']/2/86400
    for t,z in (('i',d),('d',bad.astype('i2')),('w',np.full(d.shape,1/sd**2))): fits.PrimaryHDU(z,h).writeto(O+f'{ref}_{t}_1.fits',overwrite=True)
    return Im(ref+'_%s_1',q['ra'],q['de'],q['exp'])
FW={}
_cat=catalog
def catalog(ra,de,r=.055):
    """Legacy DR10; where it has no sources, NSC DR2 objects seen on more than one night."""
    c=_cat(ra,de,r)
    if len(c[0]): return c
    fn=Path(O+f'nsc_{ra:.3f}_{de:.3f}.csv')
    for _ in range(12):
        if fn.exists(): break
        try:
            t=A.get('https://datalab.noirlab.edu/tap/sync',dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=f"SELECT ra,dec,gmag,rmag,imag,zmag,vrmag,ndet,deltamjd,class_star FROM nsc_dr2.object WHERE ra BETWEEN {ra-r:.5f} AND {ra+r:.5f} AND dec BETWEEN {de-r:.5f} AND {de+r:.5f}"),timeout=60,tries=1).text
            if t.startswith('ra,'): fn.write_text(t)
        except Exception: time.sleep(4)
    R=[q for q in csv.DictReader(open(fn)) if float(q['deltamjd'])>.5]; g=lambda v: float(v) if v and round(float(v),2)!=99.99 else np.nan; A_=np.array([[g(q[k]) for k in ('ra','dec','gmag','vrmag','imag','zmag','class_star')] for q in R]); return A_[:,:2],dict(g=A_[:,3],r=A_[:,3],i=A_[:,4],z=A_[:,5]),np.where(A_[:,6]>.8,'PSF','EXT')
def prepare(q,ref):
    e=None
    if ref.startswith('cfht'): s=cfht_im(ref,q)
    else: e=sorted(Path(O).glob(ref+'_[0-9]*.fits'))[0].stem.split('_')[-1]; s=Im(ref.replace('_ooi_','_oo%s_')+'_'+e,q['ra'],q['de'],q['exp'])
    cd=np.cos(np.radians(q['de'])); rd,mg,ty=catalog(q['ra'],q['de']); b=q['filt']; rm={'g':mg['g'],'r':mg['r'],'z':mg['z'],'i':mg['r']-.6*(mg['r']-mg['z'])}.get(b,(mg['g']+mg['r'])/2 if not ref.startswith('cfht') else mg['r']); ps=np.isin(ty,['PSF'])&(rm>(16.5 if ref.startswith('cfht') else 18.2))&(rm<21.5)
    p=s.peaks(10.); dx=(p[:,None,0]-rd[None,ps,0])*cd*3600; dy=(p[:,None,1]-rd[None,ps,1])*3600; W_=2 if ref.startswith('cfht') else 4; k=(abs(dx)<W_)&(abs(dy)<W_); h,xe,ye=np.histogram2d(dx[k],dy[k],bins=W_*8,range=[[-W_,W_]]*2); hs=np.sort(gaussian_filter(h,1).ravel()); print('     match peak %.2f next median %.2f'%(hs[-1],hs[len(hs)//2])); i,j=np.unravel_index(gaussian_filter(h,1).argmax(),h.shape); g=np.hypot(dx-(xe[i]+.125),dy-(ye[j]+.125))<.6; ox,oy=np.median(dx[g]),np.median(dy[g]); g=np.hypot(dx-ox,dy-oy)<.5; ox,oy=np.median(dx[g]),np.median(dy[g]); s.off=(float(ox),float(oy)); a,c=np.where(g); s.dm=float(np.median(p[a,3]-rm[ps][c])); sh=np.median(p[a,4]); r=np.hypot(s.E-ox,s.N-oy); lin=[round(float(np.median((p[a,3]-rm[ps][c])[(rm[ps][c]>x)&(rm[ps][c]<x+1.1)])),2) for x in (18.2,19.3,20.4)]
    print('  ',ref,b,'day %.2f'%q['day'],'stars',len(a),'offset',np.round(s.off,2),'scatter %.2f'%(1.48*np.median(np.hypot(dx[g]-ox,dy[g]-oy))),'mag step by brightness',lin,'sharp %.2f'%sh,'FWHM" %.2f'%(s.sig*2.355*abs(np.median(np.diff(s.N[:,0])))),'depth5 %.2f'%(s.zp-s.dm-2.5*np.log10(5*np.median(s.err[r<8]))),'bad within 3" %d'%s.bad[r<3].sum(),flush=True); return s,rd,mg,cd
def night(P,refs,half=60.,st=.25,veto_r=1.):
    n=np.arange(-half,half+st/2,st); GE,GN=np.meshgrid(n,n); A_=np.zeros(GE.shape); B_=A_.copy(); each=[]; print('NIGHT',refs)
    for ref in refs:
        q=next(z for z in P if ref.startswith(z['ref'])); s,rd,mg,cd=prepare(q,ref); X,Y=s.W.all_world2pix(q['ra']+(GE+s.off[0])/3600/cd,q['de']+(GN+s.off[1])/3600,0); X-=s.x0; Y-=s.y0; ok=np.isfinite(s.err); a=np.where(ok,s.fl/s.err**2,0); b=np.where(ok,1/s.err**2,0); sc=10**(-.4*(s.zp-s.dm-25.)); a=a/sc; b=b/sc**2; a=map_coordinates(a,[Y,X],order=1,cval=0); b=map_coordinates(b,[Y,X],order=1,cval=0); A_+=a; B_+=b; each.append((ref,a,b))
    good=B_>.3*np.median(B_[B_>0]); Z=np.where(good,A_/np.sqrt(np.maximum(B_,1e-12)),0); q=next(z for z in P if refs[0].startswith(z['ref'])); cx,cy=(rd[:,0]-q['ra'])*cd*3600,(rd[:,1]-q['de'])*3600; g=(abs(cx)<half)&(abs(cy)<half); cx,cy=cx[g],cy[g]; cr=mg['r'][g]
    nz=Z[good]; print('   noise of the map',round(1.48*np.median(abs(nz-np.median(nz))),2),'median',round(float(np.median(nz)),2),'depth5 of the sum %.2f'%(25-2.5*np.log10(5/np.sqrt(np.median(B_[good])))))
    j,i=np.where((Z==maximum_filter(Z,5))&(Z>=3.5)); x,y=GE[j,i],GN[j,i]; dc=np.array([np.hypot(cx-a,cy-b).min() for a,b in zip(x,y)]); cv=np.array(q['cov'])+np.eye(2)*.12**2; iv=np.linalg.inv(cv); L=np.sqrt(np.linalg.eigvalsh(cv)[::-1]); lim=max(5.99,(.5/L[1])**2); chi=lambda x,y: iv[0,0]*x*x+2*iv[0,1]*x*y+iv[1,1]*y*y; lone=(Z[j,i]>=5)&(dc>veto_r); rng=np.random.default_rng(1); R=half-10; tr=rng.uniform(-R,R,(200,2)); tr=tr[chi(*tr.T)>4*lim]; cnt=sum((chi(x[lone]-a,y[lone]-b)<lim).any() for a,b in tr); print('   lone sources',lone.sum(),'shifted ellipses that pass %d/%d'%(cnt,len(tr)),'ellipse 1 sigma %.2f x %.2f'%tuple(L),'share of the ellipse usable %.2f'%good[chi(GE,GN)<lim].mean()); out=[]
    for k in np.argsort(chi(x,y)):
        if chi(x[k],y[k])<lim*1.5: a=A_[j[k],i[k]]; b=B_[j[k],i[k]]; w=dc.argmin(); m=np.hypot(cx-x[k],cy-y[k]).argmin(); print('     E %.2f N %.2f chi2 %.1f S/N %.1f mag %.2f, nearest catalog source %.1f" r %.1f, single images'%(x[k],y[k],chi(x[k],y[k]),Z[j[k],i[k]],25-2.5*np.log10(max(a/b,1e-9)),dc[k],cr[m]),[round(float(u[j[k],i[k]]/np.sqrt(max(v[j[k],i[k]],1e-12))),1) for _,u,v in each],'RA %.6f Dec %.6f'%(q['ra']+x[k]/3600/cd,q['de']+y[k]/3600),'PASS' if lone[k] and chi(x[k],y[k])<lim else ''); out.append((x[k],y[k],Z[j[k],i[k]]))
    return dict(Z=Z,GE=GE,GN=GN,cat=(cx,cy,cr),chi=chi,lim=lim,q=q,out=out)
def show(r,fn,half=30):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    k=(abs(r['GE'][0])<=half); Z=r['Z'][np.ix_(k,k)]; fig,ax=plt.subplots(figsize=(9,9)); ax.pcolormesh(r['GE'][np.ix_(k,k)],r['GN'][np.ix_(k,k)],Z,cmap='gray_r',vmin=-2,vmax=8); ax.contour(r['GE'],r['GN'],r['chi'](r['GE'],r['GN']),[r['lim']],colors='c'); g=(abs(r['cat'][0])<half)&(abs(r['cat'][1])<half); ax.plot(r['cat'][0][g],r['cat'][1][g],'r+'); ax.set_xlim(half,-half); ax.set_ylim(-half,half); ax.set_aspect('equal'); plt.savefig(fn,dpi=60,bbox_inches='tight')
if __name__=='__main__':
    P=json.load(open(D+AR[1])); r=night(P,AR[2:]); show(r,D+'night_'+AR[2][:18]+'.png')
