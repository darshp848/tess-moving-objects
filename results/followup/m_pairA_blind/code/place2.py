# places in one set after the fixed light is removed: peak of (science - other nights) PSF-flux map within 1 arcsec of listed + common shift
from ana import *
import sys
s=int(sys.argv[1]); SP=setpos(); L=json.load(open('lists.json')); J=json.load(open(f'detail_{s}.json')); sh=np.array(J['common_shift']); rows=[]
for it in range(2):
    rows=[]
    for i,k in enumerate(KS):
        p=ld(k); cd=np.cos(np.radians(L[k]['de'])); u,v=SP[s,i]+sh; a,b=int(round((v+110)*4)),int(round((u+110)*4)); w=4; M=p['F']-p['Ft']; E=np.hypot(p['E'],p['Et'])*p['norm'][0]; q=M[a-w:a+w+1,b-w:b+w+1]; r=J['images'][i]
        o=dict(image=k,band=p['sci'][0].band,forced_SN=float((M/E)[a,b]),forced_mag=float(22.5-2.5*np.log10(M[a,b])) if M[a,b]>0 else None,fixed_SN=float((p['Ft']/p['Et'])[a,b]),n_other=int(p['N'][a,b]),star_fwhm=float(np.load(p['sci'][0].f)['fwhm']*PX))
        if np.isfinite(q).sum()>60:
            j,l=np.unravel_index(np.nanargmax(q),q.shape); a1,b1=a-w+j,b-w+l; z=M[a1-2:a1+3,b1-2:b1+3]; yy,xx=np.mgrid[-2:3,-2:3]; T2=np.stack([np.ones(25),xx.ravel(),yy.ravel(),xx.ravel()**2,yy.ravel()**2,(xx*yy).ravel()],1)
            if np.isfinite(z).all():
                f=np.linalg.lstsq(T2,z.ravel(),rcond=None)[0]; d_=np.clip(np.linalg.solve([[2*f[3],f[5]],[f[5],2*f[4]]],[-f[1],-f[2]]),-2,2); U,V=G[b1]+d_[0]*.25,G[a1]+d_[1]*.25
                o.update(place=[L[k]['ra']+U/3600/cd,L[k]['de']+V/3600],SN=float((M/E)[a1,b1]),mag=float(22.5-2.5*np.log10(M[a1,b1])),err=float(np.hypot(max(r.get('err',.2),r.get('err_planted',.2)),.03)),off=[float(U-SP[s,i,0]),float(V-SP[s,i,1])],at_edge=bool(j in(0,8) or l in(0,8)))
        rows.append(o)
    g=[x for x in rows if 'off' in x and x['SN']>3.5]; O=np.array([x['off'] for x in g]); W=1/np.array([x['err'] for x in g])**2; sh=np.average(O,0,W)
es=1/np.sqrt(W.sum()); R=O-sh; c2=float((R**2*W[:,None]).sum()); print('common shift',sh.round(3),'+-%.3f'%es,'chi2 %.1f for %d'%(c2,2*len(g)-2),'rms',np.sqrt((R**2).mean(0)).round(3))
for x in rows:
    if 'off' in x: x['resid']=(np.array(x['off'])-sh).tolist()
    print({a:(np.round(b,5).tolist() if not isinstance(b,(str,bool,type(None))) else b) for a,b in x.items()})
json.dump(dict(set=s,common=sh.tolist(),common_err=es,chi2=c2,dof=2*len(g)-2,rows=rows),open(f'place2_{s}.json','w'),default=float)
