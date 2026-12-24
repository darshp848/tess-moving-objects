"""Share of the allowed orbits on a CCD, from the header of every CCD of the exposure (headers via the WCS of one CCD and the layout)."""
from getccd import *
C,S=cloud(4000,-120,160,h=2.); LY=json.load(open(D+'layout.json'))
for ref in sys.argv[1:]:
    q,_=head(ref,30,229.,-40.9); t=q.header['MJD-OBS']+q.header['EXPTIME']/2/86400; a,b=known.unit2sky(C.at(t,'decam')); a0,b0=q.header['CRVAL1'],q.header['CRVAL2']; x,y=(np.median(a)-a0)*np.cos(np.radians(b0)),np.median(b)-b0; tot=np.zeros(len(a),bool); print(ref,'MJD-OBS',q.header['MJD-OBS'],q.header['DATE-OBS'],'offset deg',round(x,3),round(y,3))
    for k in sorted(LY,key=lambda k:max(abs(LY[k][0]-x)/2,abs(LY[k][1]-y)))[:4]:
        h=head(ref,int(k),229.,-40.9)[0].header; X,Y=WCS(h).all_world2pix(a,b,0); s=(X>8)&(X<h['NAXIS1']-8)&(Y>8)&(Y<h['NAXIS2']-8); tot|=s; print('  CCD',k,h.get('EXTNAME'),'x y',np.median(X).round(),np.median(Y).round(),'share',s.mean().round(3),flush=True)
    print('  TOTAL',tot.mean().round(3))
