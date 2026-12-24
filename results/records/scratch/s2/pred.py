from joint import *
f=np.load(sys.argv[1])
def at(m,site,n=300):
    q=sky(f[:n],[obs(m,site)],4.)[0]; c=np.cos(np.radians(np.median(q[1]))); e=np.c_[(q[0]-np.median(q[0]))*c,q[1]-np.median(q[1])]*3600; return np.median(q,1),np.sqrt(np.linalg.eigvalsh(np.cov(e.T)))
if __name__=='__main__':
    for s in (42,44):
        T_=known.mids()[s]; T_=T_ if T_<1e5 else T_-2457000
        for c in (1,2,3,4):
            for k in (1,2,3,4):
                try: fd=known.field(s,c,k)
                except Exception: continue
                w=known.wcs_of(fd); o=[]
                for t in (fd['t0'],(fd['t0']+fd['t1'])/2,fd['t1']):
                    p,_=at(t,f'tess{s}',50); c0=known.sky2unit(*[np.array([v]) for v in w.all_pix2world([[1024,1024]],0)[0]])[:,0]
                    if c0@known.sky2unit(p[:1],p[1:])[:,0]>np.cos(np.radians(10)): o.append(w.all_world2pix([p],0,quiet=True)[0].round(0).tolist())
                if any(0<a<2048 and 0<b<2048 for a,b in o): print(s,c,k,o,fd['t0'],fd['t1'])
    for d in (-2900,-2500,-1500,-1100,-700,-365,-40,60,320,397.36,398.3,700,1000,1440,2200,3030): p,e=at(J0-2400000.5+d,'geo'); print(d,Time(J0+d,format='jd').iso[:10],p.round(4),e.round(1))
