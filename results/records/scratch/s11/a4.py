import ap                       # masks as in rule 8 (narrow)
from mf import *
R=json.load(open(SC/'dec_all.json')); T={r['ref']:r for r in R}; SETS=dict(A=['c4d_210301_075203','c4d_210302_064519'],B=[r['ref'] for r in R if '180523' in r['ref']],C=[r['ref'] for r in R if '1704' in r['ref']],D=['c4d_200202_082433']); NT=int(sys.argv[2])
h,S=pickle.load(open(SC/sys.argv[1],'rb')); C=f.Cloud(S,600,-900,850,h=4.); M={}
for nm,L in SETS.items():
    for ref in L:
        r=T[ref]; p=SC/f'fr_{ref}.pkl'
        try:
            if p.exists(): F=pickle.load(open(p,'rb'))
            else: F=Frame(decam(ref,r['ra'],r['de']),r['ra'],r['de'],r['band']); F.T=None; pickle.dump(F,open(p,'wb'))
        except Exception as e: print(ref,'failed',str(e)[:60],flush=True); continue
        E,N=f.offsets(C.at(r['mjd'],'decam'),r['ra'],r['de'])
        for fw in (5,10): A=amp(F,fw,10**(-.4*(EXP[r['band']]-22.5))); q=(np.abs(F.X)<110)&(np.abs(F.Y)<110)&np.isfinite(A); md=np.median(A[q]); M.setdefault((nm,fw),[]).append((ref[:10],A-md,1.48*np.median(np.abs(A[q]-md)),E,N))
def best(key,sh):
    num=den=0; L=M[key]
    for n,A,s,E,N in L:
        ox,oy=sh[n]; i=np.clip(np.rint((E+ox+HALF)/PX).astype(int),0,A.shape[1]-1); j=np.clip(np.rint((N+oy+HALF)/PX).astype(int),0,A.shape[0]-1); a=A[j,i]; g=np.isfinite(a)&(np.abs(E+ox)<130)&(np.abs(N+oy)<130); num=num+np.where(g,a,0)/s**2; den=den+g/s**2
    z=np.where(den>.4*sum(1/x[2]**2 for x in L),num/np.sqrt(np.maximum(den,1e-9)),-9); k=z.argmax(); return z[k],num[k]/max(den[k],1e-9)
keys=sorted(M); nights=sorted({x[0] for v in M.values() for x in v}); obs={k:best(k,{n:(0,0) for n in nights}) for k in keys}; rng=np.random.default_rng(11); Z=np.empty((NT,len(keys)))
for t in range(NT):
    sh={}
    for n in nights: a,b=rng.uniform(20,80),rng.uniform(0,2*np.pi); sh[n]=(a*np.cos(b),a*np.sin(b))
    Z[t]=[best(k,sh)[0] for k in keys]
o=np.array([obs[k][0] for k in keys]); pk=(1+(Z>=o).sum(0))/(1+NT)
for k,z,p,c in zip(keys,o,pk,Z.T): print(f'set {k[0]} FWHM {k[1]}: frames {len(M[k])} S/N {z:.1f} A {obs[k][1]:.2f} p {p:.4f} control median {np.median(c):.1f} 99% {np.percentile(c,99):.1f}')
rk=np.array([[(1+(Z[:,j]>=Z[t,j]).sum()-1+0)/NT for j in range(len(keys))] for t in range(NT)]); mp=rk.min(1); print(sys.argv[1],'smallest p of the 8 tests',pk.min().round(4),'; share of shifted trials whose smallest p is as low:',round((1+(mp<=pk.min()).sum())/(1+NT),4))
