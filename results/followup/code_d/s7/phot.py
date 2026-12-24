import sys,io,contextlib; sys.argv=['dec2.py']
src=open('/home/user/tess-moving-objects/results/followup/code_d/s7/dec2.py').read(); src=src[:src.index("U=[C.at(s.mjd")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
a,b=P[0][0],P[1][0]; t=cKDTree(np.c_[b[:,0]*cd,b[:,1]]*3600); d,k=t.query(np.c_[a[:,0]*cd,a[:,1]]*3600); g=d<.5; dc,kc=tr.query(np.c_[a[:,0]*cd,a[:,1]]*3600); psf=(dc<.5)&(cat[kc,4]>0)
m1=a[:,3]+I[0].dm; m2=b[k,3]+I[1].dm; ic=cat[kc,2]-.6*(cat[kc,2]-cat[kc,3])
print('dm',I[0].dm,I[1].dm,'raw magnitudes with the header zero points')
for lo,hi in ((15,17),(17,18),(18,19),(19,20),(20,21),(21,21.7)): q=g&psf&(ic>lo)&(ic<hi); print(lo,hi,q.sum(),'night1-night2 %.3f +- %.3f'%(np.median((m1-m2)[q]),1.48*np.median(abs((m1-m2)[q]-np.median((m1-m2)[q])))),'night1-i %.3f night2-i %.3f'%(np.median((m1-ic)[q]),np.median((m2-ic)[q])),'sharp',np.median(a[q,4]).round(3),np.median(b[k][q,4]).round(3))
