"""Pixels around the place: both DECam nights at full scale and the Legacy viewer images of other nights."""
import sys; sys.argv=['dec2.py']
import re,io,contextlib
src=open('/home/user/tess-moving-objects/results/followup/code_d/s7/dec2.py').read(); src=src[:src.index("t1,n1=trans(0)")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,2,figsize=(11,11))
for a,s,q in zip(ax,I,o):
    r=(abs(s.E)<16)&(abs(s.N)<16); j,i=np.where(r); sl=np.s_[j.min():j.max()+1,i.min():i.max()+1]; sd=1.48*np.median(abs(s.d[sl]-np.median(s.d[sl])))
    for b,z,v in ((a[0],s.d[sl]/sd,6),(a[1],s.sn[sl],10)):
        b.pcolormesh(s.E[sl],s.N[sl],z,cmap='gray_r',vmin=-v/3,vmax=v); b.plot(q[0][::40],q[1][::40],'c.',ms=1.5); b.invert_xaxis(); b.set_aspect('equal'); b.set_title(('day %.2f '%(s.mjd-m0))+('pixels' if b is a[0] else 'S/N map')); c=(abs((cat[:,0]-s.ra)*cd*3600)<16)&(abs(cat[:,1]-s.de)*3600<16); b.plot((cat[c,0]-s.ra)*cd*3600,(cat[c,1]-s.de)*3600,'r+')
plt.tight_layout(); plt.savefig(D+'look.png',dpi=70)
for s,(x,y) in zip(I,((-1.46,-3.98),(-1.92,-3.51))):
    k=np.unravel_index(np.argmin((s.E-x)**2+(s.N-y)**2),s.E.shape); print('pixels (sigma), rows north up' if s.N[k[0]+1,k[1]]>s.N[k] else 'rows south up','E increases with column' if s.E[k[0],k[1]+1]>s.E[k] else 'E decreases with column'); w=np.s_[k[0]-8:k[0]+9,k[1]-8:k[1]+9]; sg=1/np.sqrt(s.w[w].max()); print(np.round(s.d[w]*np.sqrt(s.w[w])).astype(int)); print('S/N'); print(s.sn[w].round(1)[::2,::2])
