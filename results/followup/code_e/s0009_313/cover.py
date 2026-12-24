import jl; from jl import *
K=list(M); P1=c.places(S,[T0(M[k][3]) for k in K],l.site); zp=json.load(open(D9+'zp.json')) if os.path.exists(D9+'zp.json') else {}
idx=np.random.default_rng(1).choice(4000,1500,replace=False); V=np.array([[at(k,P1[n][0][i],P1[n][1][i],.6) for i in idx] for n,k in enumerate(K)])
for n,k in enumerate(K): print(k,M[k][4],'usable at the places of %.2f of the orbits; highest S/N there %.1f; share of places above 4: %.3f'%(np.isfinite(V[n]).mean(),np.nanmax(V[n]),(V[n]>4).mean()),flush=True)
N_={'28 Jan r':[1],'29 Jan r':[2,3],'16 Feb i':[4],'23 Feb z':[5,6]}; U=np.array([np.isfinite(V[v]).any(0) for v in N_.values()]); print('orbits with >=1, 2, 3 usable nights',[(U.sum(0)>=q).mean().round(2) for q in (1,2,3)],'28 Jan or 29 Jan r: %.2f'%(U[0]|U[1]).mean(),'with 16 Feb i too: %.2f'%((U[0]|U[1])&U[2]).mean())
for lim in (5,6): W=np.array([np.where(np.isfinite(V[v]),V[v],-9).max(0) for v in N_.values()]); print('orbits not ruled out for S/N %d in every usable night (0 usable nights or all above): %.3f'%(lim,((W>=lim)|~U).all(0).mean()))
