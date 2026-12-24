import sys,glob,numpy as np; sys.path.insert(0,'/home/user/data/fu/review_s7/code'); from meas import *
P={'27':(120.666874,2.812684),'28':(120.644677,2.817535)}
def starmags(d):
    im,bad,sd=prep(d); fw=d['fwhm']; st=stars(im,bad,0,fw,lo=25); out=[]
    for x,y,amp,fwm,s in st:
        if abs(fwm/fw-1)>.25 or amp>30000: continue
        f1=aper(im,bad,x,y,0.75*fw,4*fw,6*fw); f3=aper(im,bad,x,y,3*fw,4*fw,6*fw)
        if f1 and f3 and f1>0 and f3>0:
            r,dd=d['w'].all_pix2world(x+d['x0'],y+d['y0'],0); out.append((float(r),float(dd),f1,f3))
    return np.array(out),im,bad,fw
R={}
for tag in ('j28i','j27i'):
    for fn in sorted(glob.glob(D+tag+'__datalab__*.pkl')):
        d=load(fn); night=d['c4d'][8:10]; S,im,bad,fw=starmags(d); zp=d['h']['MAGZERO']; apc=np.median(-2.5*np.log10(S[:,2]/S[:,3])); R[(tag,night)]=(S,zp,apc)
        print(f'\n== cutout {tag}, image of {night} Jan: FWHM {fw*0.2637:.2f}", MAGZERO {zp}, stars {len(S)}, aperture correction (0.75 FWHM to 3 FWHM) {apc:.3f} mag, scatter {np.std(-2.5*np.log10(S[:,2]/S[:,3])):.3f}')
        for pn,(ra,de) in P.items():
            sn,f,s,(x,y),im,bad,fw,F=snr(d,ra,de)
            if sn is None: print('  place of',pn,'Jan: masked or off the cutout'); continue
            line=f'  place of {pn} Jan: S/N {sn:+.1f}'
            if pn==night:
                p=gfit(im,x,y,fw); r2,d2=d['w'].all_pix2world(p[1]+d['x0'],p[2]+d['y0'],0); fo=aper(im,bad,p[1],p[2],0.75*fw,2.2*fw,3.6*fw); mag=zp-2.5*np.log10(fo)+apc*(-1) if fo>0 else np.nan
                # apc is negative-of-loss: m(0.75)-m(3) >0 means the small aperture is fainter; total mag = m(0.75) - apc
                mag=zp-2.5*np.log10(fo)-apc; err=2.5/np.log(10)*s/fo
                print(line+f' | fit RA {float(r2):.6f} Dec {float(d2):.6f} (E {(float(r2)-ra)*np.cos(np.radians(de))*3600:+.2f} N {(float(d2)-de)*3600:+.2f}" from claim), FWHM {p[3]*2.355*0.2637:.2f}", S/N at fitted centre {fo/s:.1f}, i = {mag:.2f} +- {err:.2f} (header zero point), 5 sigma depth i {zp-2.5*np.log10(5*s)-apc:.2f}')
                R[('obj',night)]=(mag,err,fo/s)
            else: print(line)
# zero-point check between the nights with stars common to both images
for tag in ('j28i','j27i'):
    A,za,ca=R[(tag,'27')]; B,zb,cb=R[(tag,'28')]; dm=[]
    for r,d_,f1,f3 in A:
        k=np.argmin(np.hypot((B[:,0]-r)*np.cos(np.radians(d_)),B[:,1]-d_))
        if np.hypot((B[k,0]-r)*np.cos(np.radians(d_)),B[k,1]-d_)*3600<0.5: dm.append((za-2.5*np.log10(f3))-(zb-2.5*np.log10(B[k,3])))
    print(f'\nstars common to both nights in cutout {tag}: {len(dm)}, mag(27 Jan) - mag(28 Jan) median {np.median(dm):+.3f}, scatter {1.4826*np.median(abs(np.array(dm)-np.median(dm))):.3f}')
m27,e27,_=R[('obj','27')]; m28,e28,_=R[('obj','28')]; print(f'\nobject: i(27 Jan) - i(28 Jan) = {m27-m28:+.2f} +- {np.hypot(e27,e28):.2f}  ({(m27-m28)/np.hypot(e27,e28):.1f} sigma)')
