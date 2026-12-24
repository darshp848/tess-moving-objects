"""Cutouts, 24" wide, centred on the place of the final orbit, north up and east left. Lower row: another night at the same place."""
import sys; sys.argv=['x']; sys.path[:0]=['/home/user/tess-moving-objects/results/followup/code_d/s7']
exec(open('/home/user/tess-moving-objects/results/followup/code_d/s7/stackt.py').read().split("def night(")[0])
from astropy.time import Time; from check import cloud,smap; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from scipy.interpolate import griddata
o,s=pickle.load(open(D+'fit6.pkl','rb')); C=cloud(s[:200],-1480,1850); T=lambda a,e: Time(a).mjd+e/2/86400
E_=[('10 Jan 2015 z','c4d_150110_072643',T('2015-01-10T07:26:43',66),None),('8 Mar 2015 VR','c4d_150308_032751',T('2015-03-08T03:27:51',150),'c4d_150308_032751_oo%s_VR_v1_57'),('13 Nov 2017 r','c4d_171113_055716',58070.248366,None),('17 Oct 2018 g','c4d_181017_073736',58408.318943,None),('17 Oct 2018 z','c4d_181017_084624',58408.366497,None),('3 Nov 2018 z','c4d_181103_073354',58425.316036,None),('4 Nov 2018 r','c4d_181104_061929',58426.263945,None),('27 Jan 2019 i','c4d_190127_042247',58510.18319,'c4d_190127_042247_oo%s_i_vx_21'),('28 Jan 2019 i','c4d_190128_050202',58511.21041,'c4d_190128_050202_oo%s_i_v1_37'),('30 Jan 2024 z','c4d_240130_024411',T('2024-01-30T02:44:11',94),None)]
OT={'8 Mar 2015 VR':None,'10 Jan 2015 z':None,'27 Jan 2019 i':'c4d_190128_050202_oo%s_i_v1_37','28 Jan 2019 i':'c4d_190127_042247_oo%s_i_vx_21'}
fig,ax=plt.subplots(2,10,figsize=(21,4.8)); n=np.arange(-12,12.1,.27); GE,GN=np.meshgrid(n,n)
def draw(a,X,Y,Z): 
    m=(abs(X)<14)&(abs(Y)<14)&np.isfinite(Z); z=griddata((X[m],Y[m]),Z[m],(GE,GN),method='linear',fill_value=0) if m.sum()>50 else np.zeros(GE.shape); a.imshow(z,origin='lower',extent=(-12,12,-12,12),cmap='gray_r',vmin=-2.5,vmax=8); a.set_xlim(12,-12); a.set_xticks([]); a.set_yticks([]); 
    for q in (1,-1): a.plot([q*2.2,q*4.2],[0,0],'r',lw=1.2)
for k,(t,ref,mjd,im) in enumerate(E_):
    ra,de,_,_=C.middle(mjd,'decam'); cd=np.cos(np.radians(de)); lay='ls-dr11' if '2024' in t else 'ls-dr10'; near=[] if im else f.legacy_at(ra,de,lay)
    if im: q=Im(im,ra,de,1.); draw(ax[0,k],q.E,q.N,gaussian_filter(q.d,1.2)/(1.48*np.median(abs(gaussian_filter(q.d,1.2)))))
    else: m=smap([z[0] for z in near if z[1]==ref][0],ra,de,100,lay); draw(ax[0,k],(m[1]-ra)*cd*3600,(m[2]-de)*3600,m[0])
    ax[0,k].set_title(t,fontsize=10); done=False
    if im and OT.get(t): q=Im(OT[t],ra,de,1.); r_=np.hypot(q.E,q.N).min(); draw(ax[1,k],q.E,q.N,gaussian_filter(q.d,1.2)/(1.48*np.median(abs(gaussian_filter(q.d,1.2))))); ax[1,k].set_xlabel('other night, i',fontsize=9); done=True
    elif not im:
        for z in near:
            if abs(int(z[1][4:10])-int(ref[4:10]))==0: continue
            m=smap(z[0],ra,de,100,lay)
            if m is None or m[4].mean()>.02 or np.hypot((m[1]-ra)*cd,m[2]-de).min()*3600>.3: continue
            draw(ax[1,k],(m[1]-ra)*cd*3600,(m[2]-de)*3600,m[0]); ax[1,k].set_xlabel(z[1][4:10],fontsize=9); done=True; break
    if not done:
        fn=Path(O+('ps1_jan15_r.fits' if '2015 z' in t else 'ps1_mar15A_i.fits'))
        if fn.exists(): h=fits.open(fn)[0]; w=WCS(h.header); d=np.nan_to_num(h.data.astype(float)); G=gaussian_filter(d-np.median(d),1.6); yy,xx=np.indices(d.shape); R,Q_=w.all_pix2world(xx,yy,0); draw(ax[1,k],(R-ra)*cd*3600,(Q_-de)*3600,G/(1.48*np.median(abs(G)))); ax[1,k].set_xlabel('PS1 stack %s, 2010-14'%('r' if '2015 z' in t else 'i'),fontsize=9)
        else: ax[1,k].axis('off')
ax[0,0].set_ylabel('night of the object',fontsize=9); ax[1,0].set_ylabel('same place, other date',fontsize=9); plt.tight_layout(); plt.savefig('/home/user/tess-moving-objects/results/followup/s7_1_3_1666_1977.png',dpi=75)
