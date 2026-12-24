from gc_ import *; import datetime
f=pickle.load(open(D9+'a1.pkl','rb')); f['g']=c.M(37,tr(X0))
def others(ra,de,day,mx=7):
    L=pix.lst(ra,de); o=[]
    for i,v in sorted(L.items(),key=lambda q:'irzg'.find(q[1][2])):
        if i[4:10]==day or len(o)>=mx: continue
        try:
            q=pix.cut(v[0],v[1],ra,de)
            if q is None: continue
            s,x,y,*_=q; G,b=pix.snmap(s); iy,ix=np.indices(s.shape); m=np.hypot(ix-x,iy-y)*.262<.6
            if m.sum()<5 or b[m].any(): continue
            o.append((i[4:10]+v[2],round(float(G[m].max()),1)))
        except Exception: pass
    return o
print('1 March place, other nights',others(189.34166,-30.44750,'210301')); print('2 March place, other nights',others(189.31271,-30.44725,'210302'),flush=True)
D=draws(f,4000); S2=orbit.pack(f['fr'],D,np.zeros(1)); B=[]
for t in ((10,1,1),(10,1,2),(64,1,1),(64,1,2),(11,1,1),(63,1,2)):
    h=known.field(*t); W=known.wcs_of(h); m=(h['t0']+h['t1'])/2; Tt=known.tess(t[0]); O=orbit.Orbits(S2['bary'],S2['jd'],min(S2['jd'].min(),m+2457000)-5,max(m+2457000,S2['jd'].max())+5); P=[np.array(known.sky2pix(W,*known.unit2sky(O.seen(m+a+2457000,Tt(m+a))[0]))) for a in (-.5,0,.5)]; x,y=P[1]; v=P[2]-P[0]; on=np.isfinite(v).all(0)&(x>-50)&(x<2098)&(y>-50)&(y<2098)
    if on.mean()<.03: continue
    C=np.polyfit(x[on],y[on],2); p=lambda u:[round(float(z),2) for z in np.percentile(u[on],[.5,50,99.5])]; B.append(dict(sector=t[0],cam=t[1],ccd=t[2],btjd=round(float(m),3),share=round(float(on.mean()),3),x=p(x),y=p(y),y_poly_in_x=[float('%.6g'%q) for q in C],tol_px=round(float(np.percentile(abs(y[on]-np.polyval(C,x[on])),99)+4),1),vx=p(v[0]),vy=p(v[1]),speed=p(np.hypot(*v)))); print(B[-1],flush=True)
F='/home/user/tess-moving-objects/results/followup/predictions_s0037_1_1.json'; Jn=json.load(open(F)); Jn['peaks']['a']['if_the_DECam_pair_is_real']=dict(written_utc=datetime.datetime.utcnow().isoformat(timespec='seconds'),note='TESS track plus the pair of 1 and 2 March 2021 (chance of an accidental pair about 0.2). A blind hit in this narrow box supports the pair; a hit elsewhere in the wide box rejects it.',boxes=B); json.dump(Jn,open(F,'w'),indent=1)
Sx=orbit.pack(f['fr'],D[:50],np.zeros(1)); ok=[j for j in range(50) if Sx['el']['e'][j]<.97][0]; e_=A.state_to_elements(Sx['helio'][ok,:3],Sx['helio'][ok,3:],Sx['jd'][ok]-2400000.5-.0008)
for lab,a,b in (('near','2021 01 01','2021 08 15'),('2020','2020 01 01','2020 08 30'),('2022','2022 01 01','2022 08 30')):
    p=dict(lang='en',search='orbel',epoch=f"{e_['epoch']+2400000.5:.5f}",a=f"{e_['a']:.7f}",e=f"{e_['e']:.7f}",i=f"{e_['i']:.6f}",longi=f"{e_['node']:.6f}",peri=f"{e_['peri']:.6f}",anom=f"{e_['M']:.6f}",epoch1=a,epoch2=b,eellipse='',eunits='arcseconds',extres='no',xyres='no',format='tsv')
    try: s=A.get(A.SSOIS,p,timeout=60).text
    except Exception as x: print(lab,'fail',str(x)[:80]); continue
    seen=set()
    for r in csv.DictReader(io.StringIO(s),delimiter='\t'):
        k=(r['Telescope/Instrument'],r['MJD'][:9])
        if k not in seen: seen.add(k); print(lab,k[0],r['Image'][:28],r['MJD'][:11],r['Filter'],r['Exptime'],flush=True)
