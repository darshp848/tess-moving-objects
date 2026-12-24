"""Night 2 source: shape against stars, how often such a source falls in the region, what night 1 shows on the orbits that go through it, known asteroids."""
import sys,io,contextlib,requests,json; sys.argv=['dec2.py']
src=open('/home/user/tess-moving-objects/results/followup/code_d/s7/dec2.py').read(); src=src[:src.index("rng=np.random.default_rng(3); c=0")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
def shape(s,ra,de):
    X,Y=[float(v) for v in s.W.all_world2pix(ra,de,0)]; X-=s.x0; Y-=s.y0; a,b=int(round(Y)),int(round(X)); yy,xx=np.mgrid[a-9:a+10,b-9:b+10]; q=np.s_[a-9:a+10,b-9:b+10]; d=s.d[q]; g=2*s.sig**2; cx,cy=X,Y
    for _ in range(40):
        W=np.exp(-((xx-cx)**2+(yy-cy)**2)/g); t=(W*d).sum(); cx+= .7*2*((W*d*(xx-cx)).sum()/t); cy+=.7*2*((W*d*(yy-cy)).sum()/t)
        if np.hypot(cx-X,cy-Y)>4: return [np.nan]*4
    m=[(W*d*k).sum()/t for k in ((xx-cx)**2,(yy-cy)**2,(xx-cx)*(yy-cy))]; T=m[0]+m[1]; return T/s.sig**2,(m[0]-m[1])/T,2*m[2]/T,np.hypot(cx-X,cy-Y)
for j,s in enumerate(I):
    p,d=P[j]; of=np.array(s.off)/3600/np.array([cd,1]); r=np.hypot((p[:,0]-s.ra)*cd*3600,(p[:,1]-s.de)*3600); st=[q for q,e,z in zip(p,d,r) if e<.6 and 30<q[2]<200 and z<200]; k=tr.query(np.c_[np.array(st)[:,0]*cd,np.array(st)[:,1]]*3600)[1]; st=[q for q,i in zip(st,k) if cat[i,4]>0]; A=np.array([shape(s,*(q[:2]+of)) for q in st]); print('night',j+1,'stars',len(st),'size, e1, e2: median',np.nanmedian(A,0)[:3].round(3),'scatter',(1.48*np.nanmedian(abs(A-np.nanmedian(A,0)),0))[:3].round(3))
    for q in p[(r<9)]: print('   source',((q[0]-s.ra)*cd*3600).round(2),((q[1]-s.de)*3600).round(2),'S/N',q[2].round(1),'mag',q[3].round(2),'size,e1,e2,shift',np.round(shape(s,*(q[:2]+of)),3))
    v=trans(j)[0]; L=(np.abs((v[:,0]-s.ra)*cd*3600)<100)&(np.abs((v[:,1]-s.de)*3600)<200); ar=200*400.; g=L&(v[:,2]>10)&(abs(v[:,4]-1)<.3); print('   lone sources: S/N>5',L.sum(),'S/N>10 and star-like',g.sum(),'expected of the last kind within 8":',(g.sum()*np.pi*64/ar).round(4)); [print('      ',x[:5].round(5)) for x in v[g]]
src2=P[1][0]; r=np.hypot((src2[:,0]-I[1].ra)*cd*3600+1.92,(src2[:,1]-I[1].de)*3600+3.51); q=src2[r.argmin()]; print('night 2 source RA %.6f Dec %.6f MJD %.5f'%(q[0],q[1],I[1].mjd)); m=np.hypot(o[1][0]+1.92,o[1][1]+3.51)<.5; e=o[0][0][m]; n=o[0][1][m]; print('orbits through it',m.sum(),'night 1 place E',np.percentile(e,[2.5,50,97.5]).round(2),'N',np.percentile(n,[2.5,50,97.5]).round(2)); 
s=I[0]; v=np.array([(lambda t:(s.sn[t],s.zp-s.dm-2.5*np.log10(max(s.fl[t],1e-3)),s.err[t]/s.fl[t]))(np.unravel_index(np.argmin((s.E-s.off[0]-a)**2+(s.N-s.off[1]-b)**2),s.E.shape)) for a,b in zip(e[:300],n[:300])]); print('night 1 S/N along them 2.5/50/97.5',np.percentile(v[:,0],[2.5,50,97.5]).round(1),'flux at the median place as magnitude',np.median(v[:,1]).round(2)); print('expected S/N for i 21.59:',round(5*10**(.4*(22.66-21.59)),1))
for j,s in enumerate(I):
    try:
        t=s.mjd+2400000.5; hms=lambda ra,de:(f'{int(ra/15):02d}-{int(ra*4%60):02d}-{ra*240%60:05.2f}',f'{int(de):02d}-{int(de*60%60):02d}-{de*3600%60:04.1f}'); a,b=hms(s.ra,s.de)
        w=dict(sb_ns='asteroid') if 0 else {}; u=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'mpc-code':'807','obs-time':f'{t:.5f}','fov-ra-center':a,'fov-dec-center':b,'fov-ra-hwidth':'0.05','fov-dec-hwidth':'0.05','two-pass':'true','mag-required':'true'},timeout=(10,100)); J=u.json(); print('JPL night',j+1,{k:J.get(k) for k in ('n_first_pass','n_second_pass','error')},J.get('fields_second')); [print('   ',x) for x in (J.get('data_second_pass') or [])]
    except Exception as x: print('JPL',str(x)[:200],u.text[:200] if 'u' in dir() else '')
