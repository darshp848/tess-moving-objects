import sys; sys.path[:0]=['/home/user/tess-moving-objects/tools/n']
from orbit3 import *
q,D,P=third.cloud(tr); E=elem(D,P,0); GM=.01720209895**2
a,e,qq=(np.median(E[k]) for k in ('a','e','q')); Me={}
r0=25.159; Ec=-np.arccos((1-r0/a)/e); M0=Ec-e*np.sin(Ec); n=np.sqrt(GM/a**3); tp=D.t0-M0/n; print('perihelion JD',tp, known.__name__)
import astropy.time as at; print(at.Time(tp,format='jd').iso)
V=[]
for t,v in zip(tr,(21.845987798801282,21.62446149816434,21.392343775415874)):
    m=(t['line']['start']+t['line']['stop'])/2; M=n*(m-tp); F=M
    F=M/(1-e)
    for _ in range(200): F=F-(F-e*np.sin(F)-M)/(1-e*np.cos(F))
    r=a*(1-e*np.cos(F)); o=ephem.tess(np.array([m])).reshape(-1,3)[0]; k=int(round(m-link.PT[0])); s=link.PP[k,0]; ra,de,_=sky(D,P,np.array([m]),o[None]); u=np.median(ra),np.median(de); u=np.array([np.cos(np.radians(u[1]))*np.cos(np.radians(u[0])),np.cos(np.radians(u[1]))*np.sin(np.radians(u[0])),np.sin(np.radians(u[1]))]); R=o-s; b=R@u; d=-b+np.sqrt(b*b-(R@R)+r*r); print(round(m-2457000,2),'r %.2f delta %.2f 5log %.3f V %.2f H-ish %.2f'%(r,d,5*np.log10(r*d),v,v-5*np.log10(r*d)))
