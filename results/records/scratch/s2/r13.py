import sys; sys.argv=['x','j20.npy']
from pred import *; import lsq
for nm,st in (('191008',58764+(4*3600+28*60+5)/86400),('191009',58765+(3*3600+2*60+9)/86400)):
    for o in ('j20','jf'):
        F=np.load(o+'.npy')[:1000]; q=sky(F,[obs(st+45/86400,'decam')],4.)[0]; r,d=np.median(q,1); c=np.cos(np.radians(d)); e=np.c_[(q[0]-r)*c,q[1]-d]*3600; C2=np.cov(e.T); ev,U_=np.linalg.eigh(C2); s=sky(np.load(o+'_x.npy')[None],[obs(st+45/86400,'decam'),obs(st+45/86400+1/24,'decam')],4.)[:,:,0]; print(nm,o,'%.5f %.5f'%(r,d),'sigma %.2f x %.2f PA %.0f'%(ev[1]**.5,ev[0]**.5,np.degrees(np.arctan2(U_[0,1],U_[1,1]))%180),'motion "/h E %.2f N %.2f'%((s[1,0]-s[0,0])*3600*c,(s[1,1]-s[0,1])*3600))
    if o=='jf':
        t=lsq.q('ls_%s.csv'%nm,f"SELECT ra,dec,type,mag_g,mag_r,mag_i,mag_z,shape_r FROM ls_dr10.tractor WHERE ra BETWEEN {r-.006} AND {r+.006} AND dec BETWEEN {d-.006} AND {d+.006}")
        for l in t.strip().split('\n')[1:]:
            v=l.split(','); E,N=(float(v[0])-r)*c*3600,(float(v[1])-d)*3600
            if np.hypot(E,N)<15: print('   catalogue E %.1f N %.1f'%(E,N),v[2:])
