import sys,io,contextlib; sys.argv=['dec2.py']
src=open('/home/user/tess-moving-objects/results/followup/code_d/s7/dec2.py').read(); src=src[:src.index("U=[C.at(s.mjd")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
rng=np.random.default_rng(1)
for s,(x,y),(p,d) in zip(I,((-1.46,-3.98),(-1.92,-3.51)),P):
    st=p[(p[:,2]>40)&(p[:,2]<200)&(d<.6)&(abs(p[:,4]-1)<.1)]
    def ap(x,y,R):
        r=np.hypot(s.E-s.off[0]-x,s.N-s.off[1]-y); g=(r<R)&~s.bad; b=(r>5)&(r<9)&~s.bad; z=s.d[b]; m=np.median(z); z=z[abs(z-m)<3*1.48*np.median(abs(z-m))]; return (s.d[g]-z.mean()).sum()
    for R in (1.,1.5,2.,2.5):
        c=np.median([ap((q[0]-s.ra)*cd*3600,(q[1]-s.de)*3600,R)/10**(.4*(s.zp-s.dm-q[3])) for q in st[:40]]); e=[ap(*rng.uniform(-120,120,2),R) for _ in range(300)]; e=1.48*np.median(abs(np.array(e)-np.median(e))); v=ap(x,y,R); print('day %.2f radius %.1f" flux/total %.2f S/N %.1f mag %.2f'%(s.mjd-m0,R,c,v/e,s.zp-s.dm-2.5*np.log10(max(v/c,1e-3))))
    r=np.hypot(s.E-s.off[0]-x,s.N-s.off[1]-y); print('  masked within 3":',int(s.bad[r<3].sum()),'weight min/median there',(s.w[r<3].min()/np.median(s.w[s.w>0])).round(2))
