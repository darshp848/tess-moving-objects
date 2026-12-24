import ap; ap.MK=(1.,1.25)
from mf import *
R=json.load(open(SC/'dec_all.json')); h,S=pickle.load(open(SC/sys.argv[1],'rb')); lo,hi=-1010,850; C=f.Cloud(S,1200,lo,hi,h=4.); mj0=C.T0-2400000.5; W=3.
fr=[dict(ref=r['ref'],band=r['band'],mjd=r['mjd'],src='D') for r in R if not (r['ref'][4:10] in ('190215','190227','190715','190814') )]+[dict(ref='31.890',band='r',mjd=58555.39218,src='V',night='VST 190313'),dict(ref='32.044',band='g',mjd=58560.38992,src='V',night='VST 190318')]+[dict(ref=r['ref'],band=r['band'],mjd=r['mjd'],src='D') for r in R if r['ref'][4:10] in ('190215','190227','190715','190814')]
N_={}
for r in fr: N_.setdefault(r.get('night') or 'DECam '+r['ref'][4:10],[]).append(r)
only=sys.argv[2:]; 
for nm,L in N_.items():
    if only and not any(o in nm for o in only): continue
    M=[]
    for r in L:
        ra,de,A_,B_=C.middle(r['mjd'],'decam'); E,N=f.offsets(C.at(r['mjd'],'decam'),ra,de)
        try: F=Frame(vst(SC/'vst'/f"IMG.{r['ref']}.fits",ra,de) if r['src']=='V' else decam(r['ref'],ra,de),ra,de,r['band'])
        except Exception as e: print('  ',r['ref'],r['band'],'failed',type(e).__name__,str(e)[:60]); continue
        A=amp(F,W,10**(-.4*(EXP[r['band']]-22.5))); q=(np.abs(F.X)<110)&(np.abs(F.Y)<110)&np.isfinite(A); md=np.median(A[q]); M.append((r,A-md,1.48*np.median(np.abs(A[q]-md)),E,N,ra,de,F.nz,F))
    if not M: continue
    J=[(a,b) for a in np.arange(-1.6,1.7,.8) for b in np.arange(-1.6,1.7,.8)]; s0=1/np.sqrt(sum(1/m[2]**2 for m in M))
    def best(ox,oy):
        o=(-9,0,0,0,0,0)
        for a,b in J:
            num=den=0
            for r,A,s,E,N,*_ in M: i=np.clip(np.rint((E+ox+a+HALF)/PX).astype(int),0,A.shape[1]-1); j=np.clip(np.rint((N+oy+b+HALF)/PX).astype(int),0,A.shape[0]-1); v=A[j,i]; g=np.isfinite(v); num=num+np.where(g,v,0)/s**2; den=den+g/s**2
            z=np.where(den>.5/s0**2,num/np.sqrt(np.maximum(den,1e-9)),-9); k=z.argmax()
            if z[k]>o[0]: o=(z[k],num[k]/den[k],1/np.sqrt(den[k]),k,a,b)
        return o
    v=best(0,0); rng=np.random.default_rng(6); c=[]; t=0
    while len(c)<300 and t<2000:
        t+=1; a,b=rng.uniform(20,80),rng.uniform(0,2*np.pi); z=best(a*np.cos(b),a*np.sin(b))[0]
        if z>-8: c.append(z)
    c=np.array(c); r0=M[0]; k,a,b=v[3],v[4],v[5]; cc=np.cos(np.radians(r0[6])); per=[]
    for m in M: j,i=int(round((m[4][k]+b+HALF)/PX)),int(round((m[3][k]+a+HALF)/PX)); per.append((m[0]['band'],round(float(m[1][j,i]),2),round(float(m[2]),2)))
    ra_,de_=r0[5]+(r0[3][k]+a)/3600/cc,r0[6]+(r0[4][k]+b)/3600; L_,W_=C.middle(r0[0]['mjd'],'decam')[2:]
    print(f"{nm} day {r0[0]['mjd']-mj0:.0f} region {L_*60:.0f}x{W_*60:.1f}\" frames {len(M)} S/N {v[0]:.1f} A {v[1]:.2f}+-{v[2]:.2f} p {(1+(c>=v[0]).sum())/(1+len(c)):.4f} (99% {np.percentile(c,99):.1f}, n {len(c)}) expected S/N {.27/s0:.1f} at {ra_:.5f} {de_:.5f} (mjd {r0[0]['mjd']:.5f}) off region centre {r0[3][k]+a:.1f} {r0[4][k]+b:.1f} per frame {per}",flush=True)
