from c11 import *; import pred11,archives as A; A.SITES['paranal']=(-24.6272,-70.4048,2635.)
def site(jd): m=jd-2400000.5-69.184/86400; return known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU+A.topo('paranal',(float(m),))[0]
IMV=[('OMEGA.2019-03-13T09:23:37.586',58555.3917,'r'),('OMEGA.2019-03-13T09:25:06.717',58555.3927,'r'),('OMEGA.2019-03-17T08:53:22.629',58559.3707,'g'),('OMEGA.2019-03-17T08:54:56.729',58559.3718,'g'),('OMEGA.2019-03-18T09:20:17.177',58560.3894,'g'),('OMEGA.2019-03-18T09:21:51.417',58560.3905,'g')]
if __name__=='__main__':
    for lab,S,m in pred11.clouds('X'):
        for (n,mj,b),(ra,de) in zip(IMV,c.places(S,[x[1]+2400000.5+69.184/86400 for x in IMV],site)):
            ra,de=ra[m],de[m]; a,d=np.median(ra),np.median(de); V=np.cov(np.array([(ra-a)*np.cos(np.radians(d)),de-d])*3600); w=np.sqrt(np.linalg.eigvalsh(V)); print(lab,n,b,'RA %.5f Dec %.5f axes %.1f x %.1f'%(a,d,w[1],w[0]))
