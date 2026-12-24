"""Places and errors by date. where.py ORBIT.json MJD[:site] ..."""
from lib import *
x,c,ep=load(sys.argv[1]); X=draw(x,c,500)
for a in sys.argv[2:]:
    m,_,s=a.partition(':'); r,d=sky(X,ep,[float(m)],s or None,8.); r2,d2=sky(X[:1],ep,[float(m)+1],s or None,8.); e,n=off(r[0],d[0],r[0,0],d[0,0]); w,v=np.linalg.eigh(np.cov(e,n)); mo=off(r2[0,0],d2[0,0],r[0,0],d[0,0]); print(a,Time(float(m),format='mjd').iso[:16],'%.5f %+.5f'%(r[0,0],d[0,0]),'1 sigma %.1f x %.1f" PA %.0f'%(w[1]**.5,w[0]**.5,np.degrees(np.arctan2(v[0,1],v[1,1]))%180),'motion "/day %.1f %.1f'%mo)
