"""R3 and R4: star-shape flux at the measured sky place on every other night (highest S/N within 0.5 arcsec), the S/N a fixed source of the object's brightness would have there, and Legacy DR10 sources near the place."""
import os,glob; from m5 import *; from concurrent.futures import ProcessPoolExecutor as PP
from run5 import J as CL
COL=dict(V=0.,g=.6,r=0.,i=-.3,z=-.5)
def crop(p):
    d=np.load(p); mk=lambda s:fits.Header.fromstring(str(s)); return Frame(d['a'],d['dq'],d['iv'],mk(d['h0']),mk(d['h1']),int(d['x0']),int(d['y0'])),json.loads(str(d['e']))
def one(p):
    im=os.path.basename(p).split('__')[0]
    try:
        m=json.load(open(S5+f'meas_{im}.json')); F,e=crop(p); P,ob,sn,r=build(F); b=e['filt'][0]; c=[o for o in CL if o['image']==im][0]; zp,zs,nz,_=ps1zp(F,P,c['ra'],c['dec'],b); x,y=map(float,F.pix(m['ra'],m['dec']))
        if not(6<x<F.a.shape[1]-7 and 6<y<F.a.shape[0]-7): return dict(im=im,other=e['name'],band=b,note='off chip or at its edge')
        q=seek(F,P,x,y,.5)
        if q[0]<=-9: return dict(im=im,other=e['name'],band=b,note='masked or off chip')
        near=seek(F,P,x,y,2.); ff=fit(F,P,q[1],q[2],fixed=True); q0=fit(F,P,x,y,fixed=True); E,k,s,_=empty(F,P,x,y,200,450); er=max(ff[1]*max(k,1),s); mg=m['mag']-COL[m['band']]+COL[b]; X,Y=int(round(x)),int(round(y))
        return dict(im=im,other=e['name'],id=e['id'],band=b,exptime=e['exptime'],sn_max=ff[0]/er,sn_at=q0[0]/er,off=((q[1]-x)*PIX,(q[2]-y)*PIX),near_sn=near[0],near_off=((near[1]-x)*PIX,(near[2]-y)*PIX),expect=10**((zp-mg)/2.5)/er,mag5=zp-2.5*np.log10(5*er),mag_there=zp-2.5*np.log10(max(ff[0],1e-3)),flag=int(F.dq[max(0,Y-3):Y+4,max(0,X-3):X+4].sum()),k=k,nps=nz)
    except Exception as ex: return dict(im=im,other=p[-25:],note=repr(ex)[:120])
if __name__=='__main__':
    L=[p for p in sorted(glob.glob(S5+'oth/*.npz')) if os.path.exists(S5+'meas_'+os.path.basename(p).split('__')[0]+'.json') and (len(sys.argv)<2 or any(a in p for a in sys.argv[1:]))]; R=[]
    with PP(2) as x:
        for r in x.map(one,L): R.append(r); print(r['im'][4:10],r['other'][4:],r['band'] if 'band' in r else '',r.get('note') or 'S/N max %.1f at place %.1f (expected if fixed %.1f, limit %.2f, light there %.2f) off %+.2f %+.2f flag %d within 2 arcsec %.1f k %.2f nps %d'%(r['sn_max'],r['sn_at'],r['expect'],r['mag5'],r['mag_there'],*r['off'],r['flag'],r['near_sn'],r['k'],r['nps']),flush=True)
    json.dump(R,open(S5+'nights.json','w'),indent=1,default=float)
