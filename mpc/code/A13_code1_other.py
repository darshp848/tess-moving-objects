import sys,json,glob,os; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code'); sys.argv=['x']
from A13_code1 import *
M={os.path.basename(f)[2:-5]:json.load(open(f)) for f in sorted(glob.glob(W+'/log/m_*.json'))}
own=[(f"{W}/img/{k.replace('_','-',1).rsplit('-',1)[0]}.im.fits" if k[0]!='c' else f"{W}/img/{k.replace('_','-',1).split('-ccd')[0]}.fits") for k in M]
files=sorted(set(own+glob.glob(W+'/oth/*.fits'))); part=int(os.environ['PART']); out={}
TYP={'g':23.1,'r':22.45,'z':22.0}
for f in files[part::2]:
    H=fits.open(f)
    for ext in range(1,len(H)):
        w=WCS(H[ext].header); nx,ny=H[ext].header.get('ZNAXIS1',H[ext].header['NAXIS1']),H[ext].header.get('ZNAXIS2',H[ext].header['NAXIS2'])
        hit=[]
        for k,m in M.items():
            x,y=w.all_world2pix(m['ra_deg'],m['dec_deg'],0)
            if 25<x<nx-25 and 25<y<ny-25: hit.append((k,m,float(x),float(y)))
        if not hit: continue
        dq=f.replace('.im.','.dq.'); I=None
        for k,m,x,y in hit:
            try:
                if I is None: I=Img(f,ext,dq if dq!=f and os.path.exists(dq) else None); I.shape(x,y); I.blanks(x,y); I.stars()
                if abs(I.mid.mjd-Time(m['utc_mid'][:-1]).mjd)<.4: continue
                fl=str(I.g('FILTER')).strip(); b='z' if fl[0]=='z' else 'r' if fl.startswith('bokr') or fl[0]=='r' else 'g'
                X,Y=I.inv(m['ra_deg'],m['dec_deg']); I.blanks(X,Y,200); Z=I.zp(b); g=np.arange(-1,1.01,I.px/2 if I.px>.3 else I.px); S=sorted([((I.fit(X+u/I.px,Y+v/I.px,free=False)-I.fmed)/I.sig,round(float(u),2),round(float(v),2)) for u in g for v in g if u*u+v*v<=1],reverse=True)[0]; ctr=(I.fit(X,Y,free=False)-I.fmed)/I.sig
                bright=S[0]; d5=Z[0]-2.5*np.log10(5*I.sig) if Z else None
                # nearest detected source > 5 sigma within 4 arcsec of the object's place, for the blend question
                ring=sorted([((I.fit(X+r*np.cos(t)/I.px,Y+r*np.sin(t)/I.px,free=False)-I.fmed)/I.sig,round(r,1),round(float(np.degrees(t)))) for r in (1.2,1.6,2,2.5,3,4) for t in np.arange(0,6.28,.35)],reverse=True)[0]
                out.setdefault(k,[]).append(dict(image=os.path.basename(f).replace('.im.fits','').replace('.fits','')+(('-'+I.h.get('EXTNAME','')) if 'cfht' in f else ''),date=I.mid.isot[:10],band=b,sn=round(float(bright),2),sn_centre=round(float(ctr),2),sn_forced_frac_err=None,depth5_mag=round(float(d5),2) if d5 else None,depth_ok=bool(d5 and d5>=TYP[b]),fwhm_arcsec=round(float(I.fw*I.px),2),ring_1p2_to_4arcsec_max_sn=round(float(ring[0]),1),ring_where=[ring[1],ring[2]])); print(k,out[k][-1],flush=True)
                j,i=int(round(Y)),int(round(X)); h=int(7/I.px); s=I.a[max(0,j-h):j+h+1,max(0,i-h):i+h+1]; np.save(f"{W}/log/o_{k}__{out[k][-1]['image']}.npy",s)
            except Exception as ex: print('ERR',f,k,repr(ex)[:150],flush=True)
    json.dump(out,open(f'{W}/log/other{part}.json','w'))
print('DONE')
