import sys,json; sys.path.insert(0,'/tmp/w/second'); sys.argv=['x']
import measure2 as m,numpy as np
D=np.pi/180
L={e['id']:e for e in json.load(open('/tmp/w/second/list_2.json'))}; R={r['id']:r for r in json.load(open('/tmp/w/second/result_2.json'))}
for i in ('789145p','789148p','789149p'):
    for h in m.fits.open(L[i]['files'][0])[1:]:
        x,y=m.WCS(h.header).all_world2pix([L[i]['place']],0)[0]; print(i,h.name,h.shape,'place x,y',round(x),round(y))
S={}
for i in ('789146p','789147p'):
    s=m.Img(L[i]); s.prepare(); s.sigf=R[i]['flux5']/5; S[i]=s
a,b=S['789146p'],S['789147p']; c=a.cat; P=[]
for o in c[c['flux']>15*a.sigf]:
    if min(o['x'],o['y'],a.nx-o['x'],a.ny-o['y'])<20 or a.codes(o['x'],o['y']) or o['a']/o['b']>1.4 or o['a']*2.35>1.7*a.fwhm: continue
    p=a.nl(o['x'],o['y']); ra,de,_=a.sky(p[0],p[1]); X,Y=b.pix(ra,de); r1,d1,_=b.sky(X[0],Y[0]); X,Y=b.pix(2*ra-r1,2*de-d1); X,Y=X[0],Y[0]
    if not(20<X<b.nx-20 and 20<Y<b.ny-20) or b.codes(X,Y): continue
    d=np.hypot(b.cat['x']-X,b.cat['y']-Y); j=np.argmin(d)
    if d[j]>5: continue
    q=b.nl(b.cat['x'][j],b.cat['y'][j]); P.append((p[0],p[1],q[0],q[1],p[2]/a.sigf))
P=np.array(P); print('common sources',len(P)); A=np.c_[P[:,0],P[:,1],np.ones(len(P))]; k=np.ones(len(P),bool)
for _ in range(10):
    M=np.linalg.lstsq(A[k],P[k,2:4],rcond=None)[0]; r=P[:,2:4]-A@M; k=(np.abs(r)<3*np.array([m.mad(r[k,0]),m.mad(r[k,1])])+.02).all(1)
print('kept',k.sum(),'rms px',r[k].std(0))
u=R['789146p']['sources'][0]; v=R['789147p']['sources'][0]; pred=np.array([u['x'],u['y'],1])@M; W=b.w.pixel_scale_matrix*3600; d=W@(np.array([v['x'],v['y']])-pred)
C=np.linalg.inv(A[k].T@A[k]); t=np.sqrt(np.array([u['x'],u['y'],1])@C@np.array([u['x'],u['y'],1])); e=np.sqrt(np.array(u['cen_err'])**2+np.array(v['cen_err'])**2+(r[k].std(0)*a.sc*t)**2)
dt=(R['789147p']['jd_mid']-R['789146p']['jd_mid'])*24; print('move E,N arcsec',d,'err',e,'hours',dt,'rate/h',d/dt,'PA',np.degrees(np.arctan2(*d))%360)
json.dump(dict(move_E_N=d.tolist(),err=e.tolist(),hours=dt,rate=np.hypot(*d)/dt,pa=float(np.degrees(np.arctan2(*d))%360),n_common=int(k.sum())),open('/tmp/w/second/reg.json','w'))
