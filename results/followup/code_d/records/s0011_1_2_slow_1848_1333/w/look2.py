from img import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ra,de=230.359905,-40.419516; G=gaia('feb',58530.); r=np.hypot((G['ra']-ra)*np.cos(np.radians(de)),G['de']-de)*3600; o=np.argsort(r)[:8]; print('Gaia nearest "',[(round(float(r[i]),1),round(float(G['G'][i]),1)) for i in o]); u=(r<40)&(G['G']<15); print('bright within 40"',[(round(float(r[i]),1),round(float(G['G'][i]),1),round(float((G['ra'][i]-ra)*2741),1),round(float((G['de'][i]-de)*3600),1)) for i in np.where(u)[0]])
L=[('c4d_190216_083251_%s_21','g','f 2019 g'),('decam-1110894-S11','g','2022 g S11'),('decam-1110894-S17','g','2022 g S17'),('decam-1110894-S18','g','2022 g S18')]+[(f'decam-{e}-{c}',b,t+' '+c) for e,b,t,cc in (('417595','r','2015 r',('S28','S24','S23')),('417596','r','2015 r2',('S28','S24','S23')),('620928','z','2017 z',('S3','S4','S10','S11','N4')),('651348','g','2017 g',('S3','S4','S10','S11','N4'))) for c in cc]
fig,ax=plt.subplots(2,4,figsize=(14,7.4)); n=0
for (nm,b,t) in L:
    try: q=Im(nm,ra,de,58530.,'feb',330,band=b)
    except Exception as e: continue
    if np.hypot(q.E,q.N).min()>1 or n>7: continue
    a=ax.flat[n]; n+=1; k=(abs(q.E)<25)&(abs(q.N)<25); s=q.d; g=~q.bad&k; v=1.48*np.median(abs(s[g])) if g.any() else 1; a.scatter(q.E[k],q.N[k],c=np.where(q.bad[k],-3,np.clip(s[k]/v,-3,10)),s=6,marker='s',cmap='gray_r'); a.plot([-4,-1.5,np.nan,1.5,4],[0]*5,'r'); a.set_xlim(25,-25); a.set_ylim(-25,25)
    try: z=q.at(0,0); z3=q.at(0,0,edge=1.)
    except Exception: z=z3=np.nan
    a.set_title(t+' S/N %.1f'%np.ravel(z)[0]); print(nm,z,z3,'bad share within 3"',q.bad[np.hypot(q.E,q.N)<3].mean().round(2))
plt.tight_layout(); plt.savefig(D+'look2.png',dpi=60)
