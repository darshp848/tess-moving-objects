from d0 import *; import pix,re,datetime; pix.D='/root/work/fu37/img/'; from concurrent.futures import ThreadPoolExecutor
out=dict(written_utc=datetime.datetime.utcnow().isoformat(timespec='seconds'),by='survey worker E follow-up',model='bound orbits through the S37 track, 10 arcsec per point, N-body, seen from TESS; pointings from image headers; x, y at btjd; percentiles 0.5, 50, 99.5',rule='match if z >= 6.5, x inside x range, |y - poly(x)| <= tol_px, vx and vy inside their range +-0.5, joint fit chi2 p > 0.001; expected chance links < 0.05',peaks={}); EX={}
for nm,x0 in (('a',1215.6),('b',1868.8)):
    S=c.cloud(37,tr(x0),n=6000,sig=10.,seed=1,V=22.5); pickle.dump(S,open(D9+nm+'_cloud.pkl','wb')); e=S['el']; print('==',nm,{k:c.pc(e[k]) for k in 'raeiq'},'chi2min %.2f neff %.0f backward share %.2f'%(S['chi_min'],S['neff'],(e['i']>90).mean()),flush=True); B=[]
    for r in orbit.predict(S,sectors=[10,11,36,38,63,64,65,90,91],min_frac=.05,log=lambda *a,**b:None):
        t=(r['sector'],r['cam'],r['ccd']); h=known.field(*t); W=known.wcs_of(h); m=(h['t0']+h['t1'])/2; Tt=known.tess(t[0]); O=orbit.Orbits(S['bary'],S['jd'],min(S['jd'].min(),m+2457000)-5,max(m+2457000,S['jd'].max())+5); P=[np.array(known.sky2pix(W,*known.unit2sky(O.seen(m+a+2457000,Tt(m+a))[0]))) for a in (-.5,0,.5)]; x,y=P[1]; v=P[2]-P[0]; on=np.isfinite(v).all(0)&(x>-50)&(x<2098)&(y>-50)&(y<2098); C=np.polyfit(x[on],y[on],3); p=lambda u:[round(float(z),2) for z in np.percentile(u[on],[.5,50,99.5])]
        B.append(dict(sector=t[0],cam=t[1],ccd=t[2],btjd=round(float(m),3),share_on_ccd=r['frac'],share_some_time=r['frac_any'],region_len_deg=r['len_deg'],x=p(x),y=p(y),y_poly_in_x=[float('%.6g'%q) for q in C],tol_px=round(float(np.percentile(abs(y[on]-np.polyval(C,x[on])),99)+4),1),vx=p(v[0]),vy=p(v[1]),speed=p(np.hypot(*v)),V=r['V'])); print('  ',{k:B[-1][k] for k in ('sector','cam','ccd','share_on_ccd','x','y','tol_px','speed','V','region_len_deg')},flush=True)
    out['peaks'][nm]=dict(x=x0,r_au=c.pc(e['r']),i_deg=c.pc(e['i']),boxes=B); json.dump(out,open('/home/user/tess-moving-objects/results/followup/predictions_s0037_1_1.json','w'),indent=1)
    m0=S['t0']+56999.5; G=np.arange(m0-75,m0+76,2.5); PP=c.places(S,[T0(g) for g in G],l.site); off=[0,-1.5,1.5]
    def one(k):
        ra,de=PP[k]; o=[]; j=np.argsort(ra)
        for q in (.5,.1,.9):
            a,d=ra[j[int(q*len(j))]],de[j[int(q*len(j))]]
            try: L=pix.lst(a,d)
            except Exception: o.append(('ERR',)); continue
            for i,v in L.items():
                g=re.match(r'c4d_(\d\d)(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)',i); t=Time(f'20{g[1]}-{g[2]}-{g[3]}T{g[4]}:{g[5]}:{g[6]}').mjd
                if abs(t-G[k])<=1.3: o.append((i,v[2],t))
        return o
    with ThreadPoolExecutor(4) as ex: R=sum(ex.map(one,range(len(G))),[])
    E_=sorted({r for r in R if r[0]!='ERR'},key=lambda r:r[2]); print('  viewer errors',sum(r[0]=='ERR' for r in R),'exposures',len(E_))
    if E_:
        for (i,b,t),(ra,de) in zip(E_,c.places(S,[T0(x[2]+.0005) for x in E_],l.site)): cd=np.cos(np.radians(np.median(de))); w=np.sqrt(np.linalg.eigvalsh(np.cov(np.array([(ra-np.median(ra))*cd,de-np.median(de)])*3600))); print('  ',i,b,'%.4f %+.1f d RA %.5f Dec %.5f 1 sigma %.0f x %.0f'%(t,t-m0,np.median(ra),np.median(de),w[1],w[0]),flush=True)
    EX[nm]=E_; json.dump(EX,open(D9+'ex.json','w'))
