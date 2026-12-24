"""Measure every claimed exposure: run.py [part n parts]. One JSON per image in S/a24/res/ ; repeat runs skip finished ones unless FORCE=1."""
import sys,json,os,traceback; from m24 import *
from concurrent.futures import ProcessPoolExecutor as PP
L=json.load(open(W+'pre.json')); os.makedirs(W+'res',exist_ok=True); os.makedirs(W+'stamp',exist_ok=True)
def one(t):
    if os.path.exists(W+f'res/{t}.json') and not os.environ.get('FORCE'): return t,json.load(open(W+f'res/{t}.json'))
    try:
        o=L[t]; F=Frame(o['id']); P,obj,sn,r,r0,nb=build(F); R=stars(F,P,gaia(o['ra'],o['dec'],F.mid)); cd=np.cos(np.radians(o['dec'])); x,y=map(float,F.w.all_world2pix(o['ra'],o['dec'],0)); T=tie(R,x,y); x,y=map(float,F.w.all_world2pix(o['ra']-T['E']/3600/cd,o['dec']-T['N']/3600,0))
        # source inside 1.0 arcsec: start at the highest star-shape-filter value, then fit
        best=None
        for dx in(-2,0,2):
            for dy in(-2,0,2):
                q=pfit(F,P,x+dx,y+dy,lim=4)
                if q is None or np.hypot(q[0]-x,q[1]-y)*PX>1.0 or q[2]<=0: continue
                if best is None or q[6]<best[6]-1e-6: best=q
        out=dict(image=t,id=o['id'],lay=o['lay'],filt=o['filt'],expnum=int(F.h0['EXPNUM']),program=F.h0['PROPID'],exptime=float(F.exp),date_obs=F.h0['DATE-OBS'],openshut=F.h0.get('OPENSHUT'),mjd_obs=F.h0['MJD-OBS'],mjd_end=F.h0.get('MJD-END'),mid=F.mid,utc_mid=Time(F.mid,format='mjd').isot,fwhm_as=F.f*PX,n_psf=nb,x_pred=x,y_pred=y)
        out['time_check_ms']=[(F.h0['MJD-OBS']-F.t0)*8.64e7,((F.h0.get('MJD-END',np.nan)-F.h0['MJD-OBS'])*86400-F.exp)*1e3]
        if best is None: out['fail']='no positive source inside 1.0 arcsec'
        else:
            q=best; T=tie(R,q[0],q[1]); ra,de=sky(F,T,q[0],q[1]); inj,emp=inject(F,P,q[0],q[1],q[2]); ok=np.hypot(inj[:,0],inj[:,1])<4; ix,iy=[rob(inj[ok,k]) for k in(0,1)]; se=rob(emp); em=np.median(emp)
            jx,jy=max(ix,q[4]),max(iy,q[5]); ce,cn=xy2en(F,jx,jy); fl=.02 if T['color'] else .04 if o['filt']=='g' else .02; er=[float(np.sqrt(c**2+t**2+fl**2)) for c,t in((ce,T['tie'][0]),(cn,T['tie'][1]))]
            ks=np.exp(np.linspace(np.log(.4),np.log(2.5),25)); cc=[]
            for k in ks:
                z=pfit(F,P,q[0],q[1],k=k,rad=1.8*F.f); cc.append(z[6]*((rr<1.8*F.f).sum()-4))
            cc=np.array(cc); kb=ks[cc.argmin()]; lo=ks[cc<cc.min()+max(1,q[6])]; 
            X,Y=int(round(q[0])),int(round(q[1])); n=int(np.ceil(F.f)); b=np.s_[max(0,Y-n):Y+n+1,max(0,X-n):X+n+1]; by,bx=np.mgrid[b]; dqn=int((F.bad[b]&(np.hypot(bx-q[0],by-q[1])<=F.f)).sum()); zp=zero(R,o['filt']); alt={}
            for nm,a in(('deg1',dict(deg=1)),('deg3',dict(deg=3)),('near',dict(deg=1,rad=1300)),('nocolor',dict(color=False))):
                try: z=tie(R,q[0],q[1],**a); alt[nm]=[z['E']-T['E'],z['N']-T['N'],z['n']]
                except Exception as e: alt[nm]=None
            out.update(ra=ra,dec=de,x=q[0],y=q[1],flux=q[2],eflux_fit=q[3],sn_fit=q[2]/q[3],sn=(q[2]-em)/max(se,q[3]),sn_empty=(q[2]-em)/se,chi2=q[6],width=float(kb),width_1s=[float(lo.min()),float(lo.max())],flag_px=dqn,edge=float(min(q[0],q[1],F.n[1]-1-q[0],F.n[0]-1-q[1])),fit_xy=[q[4]*PX,q[5]*PX],inj_xy=[ix*PX,iy*PX],inj_bias=[float(np.median(inj[ok,0])*PX),float(np.median(inj[ok,1])*PX)],n_inj=len(inj),n_inj_ok=int(ok.sum()),cen=[float(ce),float(cn)],tie=T['tie'],floor=fl,rms=er,n_gaia=T['n'],star_rms=T['rms'],star_mad=T['med'],deg=T['deg'],color=T['color'],color_err=T['color_err'],off=[T['E'],T['N']],alt=alt,zp_rough=zp,mag_rough=float(zp-2.5*np.log10(q[2])),d_claim=[(ra-o['ra'])*cd*3600,(de-o['dec'])*3600])
            c=F.cut(q[0],q[1]); np.savez(W+f'stamp/{t}.npz',a=F.a[max(0,Y-20):Y+21,max(0,X-20):X+21],s=1/np.sqrt(F.ivm),psf=P.m)
            np.save(W+f'res/{t}_stars.npy',R)
            # rule R3
            O=[]
            for u in json.load(open(W+'others.json'))[t]:
                fn=W+f"oth/{u['key']}.npz"
                if not os.path.exists(fn): O.append(dict(name=u['name'],status='no cut-out')); continue
                try:
                    G=Frame(npz=fn); p2=build(G)[0]; R2=stars(G,p2,gaia(o['ra'],o['dec'],G.mid)); T2=tie(R2,500,500,deg=1 if len(R2)>=8 else 0,color=False); x2,y2=map(float,G.w.all_world2pix(ra-T2['E']/3600/cd,de-T2['N']/3600,0)); m=matched(G,p2,x2,y2); z2=zero(R2,u['filt']); g_r=dict(g=.6,r=0,i=-.3,z=-.5); mg=out['mag_rough']-g_r[o['filt']]+g_r[u['filt']]; ex=10**(-.4*(mg-z2))
                    O.append(dict(name=u['name'],filt=u['filt'],mjd=u['mjd'],sn=m['sn'],sn_if_fixed=ex/m['noise'],bad=m['bad'],fwhm=G.f*PX,n=T2['n'])); 
                    np.savez(W+f"stamp/{t}__{u['name']}.npz",a=G.a[max(0,int(y2)-20):int(y2)+21,max(0,int(x2)-20):int(x2)+21],s=1/np.sqrt(G.ivm))
                except Exception as e: O.append(dict(name=u['name'],filt=u['filt'],status=repr(e)[:80]))
            out['others']=O
        json.dump(out,open(W+f'res/{t}.json','w'),indent=1,default=float); return t,out
    except Exception as e: traceback.print_exc(); return t,None
if __name__=='__main__':
    T=sys.argv[1:] or list(json.load(open(W+'pre.json'))); order=[c['image'] for c in json.load(open(f.D+'../claimed.json'))['A24']]; T.sort(key=order.index)
    with PP(2) as p:
        for t,o in p.map(one,T):
            if o is None or 'fail' in o: print(t,o and o['fail'],flush=True); continue
            print(t,o['filt'],'S/N %.1f (fit %.1f empty %.1f) chi2 %.2f w %.2f [%.2f %.2f] flag %d edge %d | dE %+.3f dN %+.3f err %.3f %.3f (cen %.3f %.3f tie %.3f %.3f) n %d deg %d rms %.3f %.3f off %+.2f %+.2f col %s | inj %d/%d | mag~%.2f'%(o['sn'],o['sn_fit'],o['sn_empty'],o['chi2'],o['width'],*o['width_1s'],o['flag_px'],o['edge'],*o['d_claim'],*o['rms'],*o['cen'],*o['tie'],o['n_gaia'],o['deg'],*o['star_rms'],*o['off'],np.round(o['color'],3).tolist(),o['n_inj_ok'],o['n_inj'],o['mag_rough']),'|',' '.join('%s%s:%.1f/%.0f%s'%(q['name'][4:10],q['filt'],q['sn'],q['sn_if_fixed'],'*' if q['bad'] else '') if 'sn' in q else '?'+q['status'][:30] for q in o['others']),flush=True)
