"""Finds the CCD of a DECam exposure that holds a place (layout from the NSC chip table) and gets image, mask and weight from Data Lab."""
import sys,csv,json; sys.path[:0]=['/home/user/tess-moving-objects/results/followup/code_d/s7']
from getdec import *
ch=[r for r in csv.DictReader(open(O/'chips.csv')) if r['exposure'].startswith('c4d_181104_061929')]; LAY={}
for c in ch: a=np.array([float(c[f'vertex_ra{i}']) for i in (1,2,3,4)]); b=np.array([float(c[f'vertex_dec{i}']) for i in (1,2,3,4)]); LAY[int(c['ccdnum'])]=(a,b)
def center(ref): h=cut(ref,30,120,2,.002 if 0 else .01,3).header; return h
def get(ref,ra,de,log=print):
    done=sorted(O.glob(ref+'_[0-9]*.fits'))
    if done: return done[0]
    r0=None; order=[]
    h=cut(ref,30,ra,de,.01,3).header; a0,b0=h['CRVAL1'],h['CRVAL2']; r0=(121.46997,2.524376); c0=np.cos(np.radians(r0[1])); ref0=REF0
    x,y=(ra-a0)*np.cos(np.radians(b0)),de-b0; d=sorted((np.hypot(((v[0].mean()-ref0[0])*c0-x)*.6,(v[1].mean()-ref0[1])-y),k) for k,v in LAY.items()); log(ref,'centre',round(a0,4),round(b0,4),'offset',round(x,3),round(y,3),'CCDs to try',[k for _,k in d[:3]],flush=True)
    for _,k in d[:3]:
        e=k if k<61 else k-1; q=cut(ref,e,ra,de,.002); X,Y=map(float,WCS(q.header).all_world2pix(ra,de,0))
        if 0<X<q.data.shape[1] and 0<Y<q.data.shape[0] and q.data.shape[0]>1000:
            for t in ('_ooi_','_ood_','_oow_'): z=q if t=='_ooi_' else cut(ref.replace('_ooi_',t),e,ra,de,.002); fits.PrimaryHDU(z.data,z.header).writeto(O/f"{ref.replace('_ooi_',t)}_{e}.fits",overwrite=True)
            log('   on',q.header['EXTNAME'],e,round(X),round(Y),{k:q.header.get(k) for k in('MAGZERO','FWHM','EXPTIME','FILTER')},flush=True); return O/f'{ref}_{e}.fits'
        log('   not on',e,round(X),round(Y),q.data.shape,flush=True)
h=cut('c4d_181104_061929_ooi_r_v1',30,121.47,2.52,.01,3).header; REF0=(h['CRVAL1'],h['CRVAL2'])
if __name__=='__main__':
    P={q['ref']:q for q in json.load(open(O.parent/sys.argv[1]))}
    for n in sys.argv[2:]:
        q=P[n[:17]]
        try: get(n,q['ra'],q['de'])
        except Exception as e: print(n,'failed',str(e)[:120],flush=True)
