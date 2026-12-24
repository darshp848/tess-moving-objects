"""Measures the claimed exposures of A5 -> S/a5/meas_<image>.json"""
import os; from m5 import *; from concurrent.futures import ProcessPoolExecutor as PP
J=json.load(open(f.D+'../claimed.json'))['A5']+[dict(image=k,ra=v['ra'],dec=v['dec'],id=v['id'],filt='VR') for k,v in json.load(open(f.D+'../a5_vr_images.json'))['images'].items()]
def one(o):
    try:
        L=dict(o,lay='Data Lab') if 'id' in o else [e for e in f.list_exposures(o['ra'],o['dec']) if e['name']==o['image']][0]; F=load(L['id'])
        if L['id'].endswith('-N2') and L['lay']=='Data Lab': F.align(o['ra'],o['dec'])
        P,ob,sn,r=build(F); x0,y0=map(float,F.pix(o['ra'],o['dec'])); b=seek(F,P,x0,y0); q=fit(F,P,b[1],b[2],2.); R=tierows(F,P,ob,sn,r,gaia(F,o['ra'],o['dec'])); T={k:tie(R,q[0],q[1],n,d,c) for k,n,d,c in(('all',1e9,1,True),('quad',1e9,2,True),('near',1300,1,True),('nocol',1e9,1,False))}; t=T['all']
        E,k,s,md=empty(F,P,q[0],q[1]); I=inject(F,P,E,q[2]); rr,dd=map(float,F.sky(q[0],q[1])); cd=np.cos(np.radians(dd)); ra,de=rr+t['dE']/3600/cd,dd+t['dN']/3600
        W=F.w.pixel_scale_matrix; east_y=abs(W[0,1])>abs(W[0,0]); a,c=(1,0) if east_y else (0,1); jx,jy=rob(I[:,a])*PIX,rob(I[:,c])*PIX; fx,fy=(q[5],q[4]) if east_y else (q[4],q[5]); fx,fy=fx*PIX,fy*PIX
        wd=width(F,P,q[0],q[1]); wi=[]
        for (a1,b1) in E[:40]:
            d,_,X,Y=F.cut(a1,b1); m=np.clip(P.at(a1-X,b1-Y),0,None)*q[2]; wi.append(width(F,P,a1,b1,d=d+m))
        band=L['filt'][0]; zp,zs,nz,zc=ps1zp(F,P,o['ra'],o['dec'],'r' if band=='V' else band); X,Y=int(round(q[0])),int(round(q[1])); yyb,xxb=np.mgrid[0:F.a.shape[0],0:F.a.shape[1]][:,max(0,Y-20):Y+21,max(0,X-20):X+21]; bd=F.dq[max(0,Y-20):Y+21,max(0,X-20):X+21]; bdist=float(np.hypot(xxb[bd]-q[0],yyb[bd]-q[1]).min()) if bd.any() else 99.
        fE,fN=.02,.02
        if band=='g' and t['ecol']>.02: fE=fN=.04
        ex=np.sqrt(max(jx,fx)**2+t['eE']**2+fE**2); ey=np.sqrt(max(jy,fy)**2+t['eN']**2+fN**2)
        out=dict(image=o['image'],id=L['id'],band=band,filter=F.h0['FILTER'],mjd_mid=F.mid,utc_mid=Time(F.mid,format='mjd',scale='utc').isot,date_obs=F.h0['DATE-OBS'],mjd_obs=F.h0['MJD-OBS'],mjd_end=F.h0.get('MJD-END'),mid_check_s=(F.h0['MJD-OBS']+F.t/2/86400-F.mid)*86400,end_minus_start_minus_exp_s=(F.h0.get('MJD-END',np.nan)-F.h0['MJD-OBS'])*86400-F.t,exptime=F.t,propid=F.h0['PROPID'],expnum=F.h0['EXPNUM'],ccdnum=F.h1['CCDNUM'],plver=F.h0.get('PLVER'),ra=ra,dec=de,raw=(rr,dd),x=q[0],y=q[1],edge=float(min(q[0],q[1],F.a.shape[1]-1-q[0],F.a.shape[0]-1-q[1])),flag_dist_px=bdist,fwhm_px=F.f,flux=q[2],eflux_fit=q[3],noise_k=k,eflux_empty=s,sn_fit=q[2]/q[3],sn=q[2]/max(q[3]*max(k,1),s),chi2=q[6],width=wd,width_inj=(float(np.median(wi)),rob(np.array(wi))) if wi else None,cen_inj=(jx,jy),cen_fit=(fx,fy),bias_inj=(float(np.median(I[:,a]))*PIX,float(np.median(I[:,c]))*PIX),flux_inj=(float(np.median(I[:,2])),rob(I[:,2])),n_inj=len(I),chi2_inj=[float(v) for v in np.percentile(I[:,3],[16,50,84,98])],tie=T,e_ra=float(ex),e_dec=float(ey),floor=fE,n_psf=P.n,off_claim=((ra-o['ra'])*cd*3600,(de-o['dec'])*3600),mag=zp-2.5*np.log10(q[2]),mag_err=float(np.hypot(np.hypot(rob(I[:,2])*1.0857,.02),1.25*zs/np.sqrt(max(nz,1)))),zp=zp,zp_scatter=zs,n_ps1=nz,zp_color=zc,lay=L['lay'])
        json.dump(out,open(S5+f'meas_{o["image"]}.json','w'),indent=1,default=float); return out
    except Exception as e:
        import traceback; return dict(image=o['image'],err=traceback.format_exc()[-600:])
if __name__=='__main__':
    sel=[o for o in J if len(sys.argv)<2 or any(a in o['image'] for a in sys.argv[1:])]
    with PP(2) as x:
        for r in x.map(one,sel):
            if 'err' in r: print(r['image'],r['err'],flush=True); continue
            t=r['tie']; print(r['image'][4:],r['band'],'%.7f %.7f e %.3f %.3f | S/N %.1f fit %.1f k %.2f w %.2f inj %.2f+-%.2f chi2 %.2f edge %.0f flag %.1f fwhm %.2f | cen %.3f %.3f fit %.3f %.3f | n %d/%d rms %.3f %.3f tie %.3f %.3f col %.3f %.3f+-%.3f | quad %+.3f %+.3f near %+.3f %+.3f(n%d) nocol %+.3f %+.3f | claim %+.2f %+.2f | mag %.2f %.2f nps %d sc %.3f mid %.4f %.2f'%(r['ra'],r['dec'],r['e_ra'],r['e_dec'],r['sn'],r['sn_fit'],r['noise_k'],r['width'],*r['width_inj'],r['chi2'],r['edge'],r['flag_dist_px'],r['fwhm_px'],*r['cen_inj'],*r['cen_fit'],t['all']['n'],t['all']['ntot'],t['all']['rmsE'],t['all']['rmsN'],t['all']['eE'],t['all']['eN'],t['all']['cE'],t['all']['cN'],t['all']['ecol'],*[t[k][z]-t['all'][z] for k in('quad','near') for z in('dE','dN')],t['near']['n'],t['nocol']['dE']-t['all']['dE'],t['nocol']['dN']-t['all']['dN'],*r['off_claim'],r['mag'],r['mag_err'],r['n_ps1'],r['zp_scatter'],r['mid_check_s'],r['end_minus_start_minus_exp_s']),flush=True)
