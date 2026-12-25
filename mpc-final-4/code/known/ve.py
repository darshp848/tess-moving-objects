import json,numpy as np,core,ours,re
D=core.DL; src=open(D.parent/'code/near.py').read(); exec(src[src.index('def p80'):src.index("d,g,_=place(np.array([r[0]")])
jj=np.array([r[0] for r in R]); u=core.unit(np.array([r[1] for r in R]),np.array([r[2] for r in R])); T=core.Set(core.utc2tdb(jj),core.ground(jj,'X05'),u,np.full(len(R),.1)); S,j=ours.data(D/'TMOA35.psv')
def go(n,J): fr,p,c,ok,_=ours.solve(J); e=core.off(p,J,fr); el=core.elements(core.tostate(p,fr.F,fr.o0),fr.t0); print(n,ok,'rms',round(float(np.sqrt((e**2).mean())),3),'max',round(float(abs(e).max()),2),{k:round(float(v),3) for k,v in el.items()}); return dict(rms_arcsec=float(np.sqrt((e**2).mean())),max_arcsec=float(abs(e).max()),el={k:float(v) for k,v in el.items()})
y=j>2460500; z=(j>2460100)
out={'ve39_alone':go('VE39',T),'with_2024':go('VE39+2024 nights',T+S.pick(y)),'with_2023_2024':go('VE39+2023+2024',T+S.pick(z)),'with_all':go('all',T+S)}
json.dump(out,open(D/'ve.json','w'))
