from nights import *; import re,requests; from scipy.ndimage import gaussian_filter; from scipy.spatial import cKDTree; import det2
def cat_(ra,de):
    h=.05; t=requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.json',params=dict(ralo=ra-h,rahi=ra+h,declo=de-h,dechi=de+h),timeout=(10,90)).text; o={}
    for r in re.findall(r'<tr>(.*?)</tr>',t,re.S):
        n=re.search(r'<th>(.*?)</th>',r,re.S)
        if n: o[n[1].strip()]=[x.strip() for x in re.findall(r'<td>(.*?)</td>',r,re.S)]
    return o
P=c.places(S,[T0(t[1]) for t in T],l.site); out={}
for k,cc in (('c4d_190128_035636',('ls-dr11','decam-816646-N2')),('c4d_190129_025055',('ls-dr11','decam-817041-S25')),('c4d_190216_023302',('ls-dr10','decam-823875-S15')),('c4d_190223_054347',('ls-dr11','decam-826578-S4'))):
    n=[t[0] for t in T].index(k); b=T[n][2]; ra,de=np.median(P[n][0]),np.median(P[n][1]); C=cat_(ra,de); 
    if n==1 or not C.get('ra'): print(k,'catalogue objects',len(C.get('ra',[])),[x for x in C][:12])
    f=np.array([float(x) if x not in('','nan') else np.nan for x in C['flux_'+b]]); m=22.5-2.5*np.log10(np.maximum(f,1e-9)); R=np.array(C['ra'],float); D=np.array(C['dec'],float); s=(m>17.5)&(m<20.5)&np.array([x=='PSF' for x in C['type']])
    Aq,w,_=pix.ccd(*cc); a,bad=det2.prep(Aq); sg=pix.seeing(np.array(Aq,float)); G=gaussian_filter(a,sg); x,y=w.all_world2pix(R[s],D[s],0); xi,yi=np.rint(x).astype(int),np.rint(y).astype(int); ok=(xi>5)&(yi>5)&(xi<a.shape[1]-5)&(yi<a.shape[0]-5); x0,y0=map(float,w.all_world2pix(ra,de,0)); q=G[max(0,int(y0)-500):int(y0)+500,max(0,int(x0)-500):int(x0)+500]; no=1.48*np.median(abs(q-np.median(q))); pk=np.array([G[j-2:j+3,i-2:i+3].max() for i,j in zip(xi[ok],yi[ok])]); z=np.median(m[s][ok]+2.5*np.log10(np.maximum(pk,1e-3))); d5=z-2.5*np.log10(5*no); out[k]=(z,no,sg,d5); print(k,b,'stars',ok.sum(),'seeing %.2f arcsec'%(sg*.262*2.355),'5 sigma star depth %.2f'%d5,flush=True)
json.dump(out,open(D9+'zp.json','w'))
