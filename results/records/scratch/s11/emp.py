import ap; ap.MK=(1.,1.25)
from mf import *
import re
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter, median_filter
RA0,DE0=218.24406,-29.08664; c0=np.cos(np.radians(DE0)); vo=np.array([-11.17,2.99])
# (1) place empty on other dates, i band (rule 13a)
page=known.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{RA0:.5f}',dec=f'{DE0:.5f}',layer='ls-dr10'),tries=5).text; L={}
for ch,b,e,ref in re.findall(r'/viewer/ccd/ls-dr10/([\w-]+)\.xhtml.*?>decam (\w) .*?, ([\d.]+) sec.*?(c4d_\d{6}_\d{6})',page,re.S):
    if '180523' not in ref: L[ref]=(ch,b,float(e))
use=[(r,*v) for r,v in sorted(L.items()) if v[1]=='i']; print('i frames of other dates',len(use),'| all bands',{b:sum(v[1]==b for v in L.values()) for b in 'grizY'},flush=True)
if len(use)<2: use=[(r,*v) for r,v in sorted(L.items()) if v[1]=='r' and v[2]>=40]; print('fewer than 2 in i: r used, as the rule says')
use=[]; n=0; w=1; N_=0
def at(F,b,x=0,y=0):
    A=amp(F,3.,10**(-.4*(EXP[b]-22.5))); q=(np.abs(F.X)<110)&(np.abs(F.Y)<110)&np.isfinite(A); md=np.median(A[q]); s=1.48*np.median(np.abs(A[q]-md)); j,i=int(round((y+HALF)/PX)),int(round((x+HALF)/PX)); return A-md,s,A[j,i]-md
for r,ch,b,e in use[:8]:
    try: F=Frame([f.ccd_image(ch,'ls-dr10',SC/'ccd')],RA0,DE0,b); A,s,v=at(F,b)
    except Exception as ex: print('  ',r,'not used',str(ex)[:50]); continue
    print('  ',r,b,e,'A',round(float(v),3),'+-',round(float(s),3),flush=True); (SC/'ccd'/f'{ch}.fits').unlink(missing_ok=True)
    if np.isfinite(v): n+=v/s**2; w+=1/s**2; N_+=1
print('mean A',round(float(n/w),3),'+-',round(float(w**-.5),3),'frames',N_)
# (b),(d): archive versions of all twelve frames, one position each
P=[]
mj=dict(zip('044748 044935 045122 045310 045458 045645 045832 050003 050134'.split(),(58261.19986963,58261.20110523,58261.20234446,58261.20359694,58261.20483982,58261.20608497,58261.20731657,58261.20837693,58261.20942327)))
old={q['image'][-6:]:q for q in json.load(open(SC/'may.json'))['frames']}; t0=58261.20733663; ra1,de1=218.24367,-29.08665
s_=open(SC/'j12.py').read(); exec(s_[s_.index('class Tied'):s_.index('def clouds')]); exec(s_[s_.index('def hdu'):s_.index('def put')])
for k,m in mj.items():
    b='z' if k<'045200' else 'i' if k<'045800' else 'r'; m+=(63. if b=='r' else 78.)/172800; a,h=hdu(SC/'archm'/f'c4d_180523_{k}_ooi_hdu56.fits.fz'); t=Tied(a,h,ra1,de1,b); F=Frame([(a,t)],ra1,de1,b); A=amp(F,2.5,10**(-.4*(EXP[b]-22.5))); q=(np.abs(F.X)<110)&(np.abs(F.Y)<110)&np.isfinite(A); md=np.median(A[q]); s=1.48*np.median(np.abs(A[q]-md)); Z=(A-md)/s; g=np.hypot(F.X-vo[0]*(m-t0)*24,F.Y-vo[1]*(m-t0)*24)<3.2; Y=np.where(g,Z,-9); j,i=np.unravel_index(np.nanargmax(Y),Y.shape); yy,xx=np.mgrid[-2:3,-2:3]; B=np.c_[np.ones(25),xx.ravel()*PX,yy.ravel()*PX,(xx.ravel()*PX)**2,(xx*yy).ravel()*PX**2,(yy.ravel()*PX)**2]; cf=np.linalg.lstsq(B,Z[j-2:j+3,i-2:i+3].ravel(),rcond=None)[0]; H=np.array([[2*cf[3],cf[4]],[cf[4],2*cf[5]]]); o=np.linalg.solve(H,-cf[1:3]); er=np.sqrt(np.diag(np.linalg.inv(-H*Z[j,i]))); x,y=F.X[j,i]+o[0],F.Y[j,i]+o[1]; P.append((k,b,m,x,y,*er)); c=np.cos(np.radians(de1)); O=old.get(k); print(k,b,'zp',round(float(F.zp)),'gain',h.get('GAINA'),h.get('BUNIT'),round(m,6),'RA',round(ra1+x/3600/c,5),'Dec',round(de1+y/3600,5),'+-',er.round(2),'S/N',round(float(Z[j,i]),1),'A',round(float(Z[j,i]*s),2),'| Legacy version: d place',(round(x-O['E'],2),round(y-O['N'],2)) if O else '-','A',round(O['A'],2) if O else '',flush=True)
def fit(P,nm):
    T=np.array([(p[2]-t0)*24 for p in P]); X=np.array([p[3:5] for p in P]); e=np.hypot(np.array([p[5:7] for p in P]),.05); wt=1/e**2
    def chi(v): m=((X-np.outer(T,v))*wt).sum(0)/wt.sum(0); return round(float((((X-np.outer(T,v)-m)/e)**2).sum()),1)
    v=[]; 
    for k in (0,1): B=np.c_[np.ones(len(T)),T]/e[:,k:k+1]; C=np.linalg.inv(B.T@B); s=C@B.T@(X[:,k]/e[:,k]); v+=[(round(float(s[1]),1),round(float(np.sqrt(C[1,1])),1))]
    print(nm,'numbers',2*len(P),'chi2 orbit motion',chi(vo),'fixed',chi(np.zeros(2)),'reversed',chi(-vo),'| fitted motion E, N arcsec/h',v)
fit(P,'i, z, r archive version'); fit([p for p in P if p[1]=='i'],'i only')
