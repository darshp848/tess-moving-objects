import numpy as np, sys
sys.path.insert(0,'/home/user/review7'); import orb, tess
name=sys.argv[1]; S=np.load(name+'_state.npy'); t0,s=S[0],S[1:]; cov=np.load(name+'_cov.npy')
rng=np.random.default_rng(2); D=rng.multivariate_normal(s,cov,40)
for a in sys.argv[2:]:
    sec,cam,ccd,tref,x,y,x0,y0,x1,y1,ta,tb=map(float,a.split(',')); sec,cam,ccd=int(sec),int(cam),int(ccd)
    px,py,ra,de=tess.pix(s,t0,sec,cam,ccd,[ta,tref,tb]); q=np.array([tess.pix(d,t0,sec,cam,ccd,[tref])[:2] for d in D])[:,:,0]
    print('S%d %d-%d my ground-only orbit at tref %.3f: pixel (%.2f, %.2f) +- (%.2f, %.2f); peak (%.2f, %.2f); difference (%.2f, %.2f) px; sky %.5f %.5f'%(sec,cam,ccd,tref,px[1],py[1],q[:,0].std(),q[:,1].std(),x,y,px[1]-x,py[1]-y,ra[1],de[1]))
    print('   track ends predicted (%.1f, %.1f) (%.1f, %.1f); peak ends (%.1f, %.1f) (%.1f, %.1f)'%(px[0],py[0],px[2],py[2],x0,y0,x1,y1))
