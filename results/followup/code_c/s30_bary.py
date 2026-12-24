"""Barycentric elements of the fitted chain at several epochs beside the published GCT0088 numbers."""
import s30_orb as orb,sys,numpy as np; from s30_orb import link
MT=link.GM*link.MASS.sum(); ch=np.load(orb.W+(sys.argv[1] if __name__=='__main__' else 'ch3.npy')); C=ch[::max(1,len(ch)//300)]; eps=np.radians(23.4392911); Rx=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]])
def el(s,mu):
    r,v=Rx@s[:3],Rx@s[3:]; h=np.cross(r,v); R=np.linalg.norm(r); a=1/(2/R-v@v/mu); e_=np.cross(v,h)/mu-r/R; e=np.linalg.norm(e_); n=np.array([-h[1],h[0],0]); i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))); w=np.degrees(np.arctan2(np.cross(n,e_)@h/np.linalg.norm(h),n@e_))%360
    E=np.arctan2(r@v/np.sqrt(mu*a),1-R/a); return a,e,i,np.degrees(np.arctan2(n[1],n[0]))%360,w,np.degrees(E-e*np.sin(E))
if __name__=='__main__': print('GCT0088 published: a 24.163 e 0.4885 i 29.193 node 44.377 peri 294.616')
for ep in () if __name__!='__main__' else (2456885.5,2458800.5,orb.T0,2460653.5,2461200.5):
    L=[]
    for p in C: s=orb.state(p); L.append(el(link.propagate(s[:3],s[3:],orb.T0,np.array([ep]),orb.TG[0],orb.PG,link.MASS)[0] if ep!=orb.T0 else s,MT))
    L=np.array(L); print('%.1f'%ep,' '.join('%s %.4f+-%.4f'%(k,m,s) for k,m,s in zip(('a','e','i','node','peri','M'),np.median(L,0),L.std(0))))
