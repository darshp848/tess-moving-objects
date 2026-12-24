"""Finds the CCD that holds a place (from the WCS of whole-CCD answers) and saves image, mask, weight."""
from getdec import *; from astropy.wcs import WCS
def head(ref,x,ra,de):
    q,b=cut(ref,x,ra,de,.004,3); return q,b
def on(q,ra,de,edge=0):
    X,Y=map(float,WCS(q.header).all_world2pix(ra,de,0)); return edge<X<q.header['NAXIS1']-edge and edge<Y<q.header['NAXIS2']-edge,X,Y
def get(ref,ra,de,log=print):
    """Uses one CCD to place the field, then tries the nearest ones (offset of CCD centres from the header of other CCDs)."""
    LF=D+'layout.json'; L=json.load(open(LF)) if os.path.exists(LF) else {}
    done=[fn for fn in os.listdir(O) if fn.startswith(ref[:17]+'_i_') and fn.endswith('.fits')]
    for fn in done:
        q=next(z for z in fits.open(O+fn) if z.data is not None and z.data.ndim==2)
        if on(q,ra,de)[0]: return fn
    q,b=head(ref,30,ra,de); W=WCS(q.header); a0,b0=map(float,q.header['CRVAL1':'CRVAL1'] if False else (q.header['CRVAL1'],q.header['CRVAL2']))
    if len(L)<61:
        def one(x):
            z=head(ref,x,ra,de)[0]; c=WCS(z.header).all_pix2world(z.header['NAXIS1']/2,z.header['NAXIS2']/2,0); return str(x),[(float(c[0])-a0)*np.cos(np.radians(b0)),float(c[1])-b0]
        with ThreadPoolExecutor(4) as p: L=dict(p.map(one,range(1,62)))
        json.dump(L,open(LF,'w'))
    x,y=(ra-a0)*np.cos(np.radians(b0)),de-b0; o=sorted(L,key=lambda k:max(abs(L[k][0]-x)/2,abs(L[k][1]-y)))[:4]; log(ref,'field centre',round(a0,3),round(b0,3),'try',o,flush=True)
    for k in o:
        q,b=head(ref,int(k),ra,de); ok,X,Y=on(q,ra,de)
        if ok:
            fn=f'{ref[:17]}_i_{k}.fits'; open(O+fn,'wb').write(b)
            for t in 'dw':
                try: z,b=cut(re.sub('_ooi_',f'_oo{t}_',ref),int(k),ra,de,.004); open(O+f'{ref[:17]}_{t}_{k}.fits','wb').write(b)
                except Exception as e: log('fail',t,str(e)[:100])
            log('   on',k,q.header.get('EXTNAME'),round(X),round(Y),q.data.shape,{j:q.header.get(j) for j in('DATE-OBS','MJD-OBS','MAGZERO','FWHM','SEEING','EXPTIME')},flush=True); return fn
        log('   not on',k,round(X),round(Y),flush=True)
if __name__=='__main__':
    J=[a.split(',') for a in sys.argv[1:]]
    for r,ra,de in J:
        try: get(r,float(ra),float(de))
        except Exception as e: print(r,'failed',str(e)[:200],flush=True)
