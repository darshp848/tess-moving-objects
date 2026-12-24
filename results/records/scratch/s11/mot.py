from mf import *
h,S=pickle.load(open(SC/'orbit_g2.pkl','rb')); C=f.Cloud(S,1500,-900,850,h=4.); R=[r for r in json.load(open(SC/'dec_all.json')) if '180523' in r['ref']]
Fr=[pickle.load(open(SC/f"fr_{r['ref']}.pkl",'rb')) for r in R]; t=np.array([r['mjd'] for r in R]); t0=t.mean(); ra0,de0,_,_=C.middle(t0,'decam'); a,b=C.middle(t0+1/24,'decam')[:2]; c=np.cos(np.radians(de0)); vo=((a-ra0)*c*3600,(b-de0)*3600); print('orbit motion arcsec/h',np.round(vo,2),'time span min',round((t[-1]-t[0])*1440,1))
off=np.array([((r['ra']-ra0)*c*3600,(r['dec' if 'dec' in r else 'de']-de0)*3600) for r in R])          # frame centres
for fw in (1.3,3,5):
    MM=[]
    for r,F in zip(R,Fr):
        A=amp(F,fw,10**(-.4*(EXP[r['band']]-22.5))); q=(np.abs(F.X)<110)&(np.abs(F.Y)<110)&np.isfinite(A); md=np.median(A[q]); MM.append((A-md,1.48*np.median(np.abs(A[q]-md))))
    def sn(x,y,vx,vy,sel=slice(None)):
        n=d=0
        for (A,s),o,tt in list(zip(MM,off,t))[sel]:
            X=x+vx*(tt-t0)*24-o[0]; Y=y+vy*(tt-t0)*24-o[1]; v=map_coordinates(np.nan_to_num(A),[[(Y+HALF)/PX],[(X+HALF)/PX]],order=1)[0]; n+=v/s**2; d+=1/s**2
        return n/np.sqrt(d)
    g=[(sn(x,y,*vo),x,y) for x in np.arange(-12,2,.4) for y in np.arange(-4,4,.4)]; b0=max(g); x,y=b0[1:]; print('FWHM',fw,'on the orbit motion: S/N',round(b0[0],1),'at',round(x,1),round(y,1),'RA',round(ra0+x/3600/c,5),round(de0+y/3600,5))
    V=[(max(sn(x+i,y+j,vx,vy) for i in (-.8,-.4,0,.4,.8) for j in (-.8,-.4,0,.4,.8)),vx,vy) for vx in np.arange(-24,13,3.) for vy in np.arange(-15,16,3.)]; bb=max(V); print('   best motion',bb,' no motion',round(max(sn(x+i,y+j,0,0) for i in np.arange(-2,2.1,.4) for j in np.arange(-2,2.1,.4)),1),' reversed',round(max(sn(x+i,y+j,-vo[0],-vo[1]) for i in np.arange(-2,2.1,.4) for j in np.arange(-2,2.1,.4)),1))
    if fw==1.3: best=(x,y)
ra,de=ra0+best[0]/3600/c,de0+best[1]/3600; T=cat(ra,de); d=np.hypot((T[:,0]-ra)*c,T[:,1]-de)*3600; k=np.argsort(d)[:5]; print('DR10 sources near',[(round(d[i],2),np.round(T[i,2:6],2).tolist()) for i in k]); print('position',ra,de,'mjd',t0)
# the same place on other nights
L=f.legacy_at(ra,de); oth={}
for ch,r in L:
    if '180523' not in r: oth[r]=ch
print('other nights here',len(oth))
for r,ch in list(oth.items())[:14]:
    try:
        import re
        page=known.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10'),tries=3).text; m=re.search(ch+r'\.xhtml.*?>decam (\w) .*?, ([\d.]+) sec',page,re.S); F=Frame([f.ccd_image(ch,'ls-dr10',SC/'ccd')],ra,de,m[1]); o=measure(F,EXP[m[1]],(1.3,5),rad=1.2); print('  ',r,m[1],m[2],{k:(v['sn'],v['A'],v['sA']) for k,v in o.items()},flush=True)
    except Exception as e: print('  ',r,'failed',str(e)[:60])
    if ch: (SC/'ccd'/f'{ch}.fits').unlink(missing_ok=True)
