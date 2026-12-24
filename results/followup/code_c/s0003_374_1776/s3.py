import joint,orb,numpy as np,sys
G=[(58410.18479,25.215138,-6.550192,.12,'decam'),(58452.16795,24.264752,-6.738673,.08,'decam'),(58452.16932,24.264724,-6.738670,.09,'decam')]
if __name__=='__main__':
    for l,g in (('Nov only + track',G[1:]),('all',G)):
        P,x=joint.cloud(g,n=800,verbose=True,rlim=(20,60)); print(l,joint.show(P)); np.save(orb.W+f'cloudB{len(g)}.npy',P)
        if len(g)==2: s=orb.sky(P,[orb.obs(G[0][0],'decam')])[0]; print('  Nov+track predicts Oct: E,N offset of measured from median',((G[0][1]-np.median(s[0]))*3576,(G[0][2]-np.median(s[1]))*3600),'sd',s.std(1)*3600)
    s=orb.sky(P,[orb.obs(58382.35872,'decam')])[0]; print('Sep 21',np.median(s,1),s.std(1)*3600)
    for y in ('2013-10-04','2014-10-14','2015-11-16','2016-10-28','2017-09-14','2017-11-23','2019-10-01','2020-10-01'):
        m=orb.Time(y).mjd; s=orb.sky(P,[orb.obs(m,'decam')])[0]; print(y,np.median(s,1).round(4),'sd arcsec',(s.std(1)*3600).round(0))
