"""band.py IDX : sources in the band of the joint cloud in image IDX of vw_57970.json (rule 3, item 1). Other-night images stay in memory."""
import runt,tst,sys,json,io,numpy as np; from tst import *; from scipy.ndimage import binary_dilation
def other(cc):
    b=A.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{cc}',timeout=120).content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
    h=fits.open(io.BytesIO(b))[-1]; a,bad=bgsub(np.array(h.data,'f4')); G=gaussian_filter(a,1.7); G/=1.48*np.median(abs(G[~bad])); return G,WCS(h.header),bad
def main(i,src='vw_57970.json',arr='S17.npy',tag='band'):
    I=json.load(open(S+src)); SS=np.load(S+arr); o=I[i]; k=o['image']; r_,d_=SS[i]; ra0,de0=r_.mean(),d_.mean(); c=np.cos(np.radians(de0)); out=[]
    q=lambda r,d:np.c_[(np.asarray(r)-ra0)*c*3600,(np.asarray(d)-de0)*3600]
    Cc=q(r_,d_); po=np.polyfit(Cc[:,0],Cc[:,1],3); rs=(Cc[:,1]-np.polyval(po,Cc[:,0])).std(); lo,hi=np.percentile(Cc[:,0],[1,99]); inb=lambda e:(e[:,0]>lo)&(e[:,0]<hi)&(abs(e[:,1]-np.polyval(po,e[:,0]))<2.24*rs)
    for ch in o['chips']:
        G,w,a,bad,sd=snmap(ch); cr,cd=map(float,w.all_pix2world(a.shape[1]/2,a.shape[0]/2,0)); cal=runt.calib(ch,o['band'],cr,cd); print('==',k,ch,o['band'],{z:round(v,3) for z,v in cal.items()},flush=True)
        yy,xx=np.where((G==maximum_filter(G,7))&(G>=5)); rr,dd=w.all_pix2world(xx-cal['dx'],yy-cal['dy'],0); m=inb(q(rr,dd)); xx,yy,rr,dd=xx[m],yy[m],rr[m],dd[m]
        nb=binary_dilation(bad,iterations=4)[yy,xx]; print('  sources in band',len(xx),'next to bad pixels',nb.sum()); xx,yy,rr,dd=[z[~nb] for z in (xx,yy,rr,dd)]
        if not len(xx): continue
        n=np.zeros(len(xx),int); mx=np.full(len(xx),-9.); tot=np.zeros(len(xx)); L={}
        for j in np.argsort(rr)[np.linspace(0,len(xx)-1,6).astype(int)]:
            for l in lst(rr[j],dd[j]):
                if l[1][4:10]!=k[4:10]: L.setdefault(l[1],[l,0,set()]); L[l[1]][2].add(l[0]); L[l[1]][1]+=1
        pr=sorted(L.values(),key=lambda v:(v[0][2]!=o['band'],-v[1],-{'g':2,'r':3,'i':4,'z':1}.get(v[0][2],0)))
        for l,cnt,chs in pr[:18]:
            al=mx<3.5
            if (n[al]>=12).all(): break
            for cc in chs:
                try: g,w2,b2=other(cc)
                except Exception as x: print('  other failed',cc,repr(x)[:60]); continue
                X,Y=w2.all_world2pix(rr,dd,0); X=np.round(X).astype(int); Y=np.round(Y).astype(int)
                for j in np.where((X>=3)&(Y>=3)&(X<g.shape[1]-3)&(Y<g.shape[0]-3))[0]:
                    if b2[Y[j],X[j]] or n[j]>=12: continue
                    mx[j]=max(mx[j],g[Y[j]-2:Y[j]+3,X[j]-2:X[j]+3].max()); tot[j]+=g[Y[j],X[j]]; n[j]+=1
        print('  other images per source: median',np.median(n),'fewer than 3:',(n<3).sum())
        for j in np.where((mx<3.5)&(n>=3))[0]:
            p=fitpsf(a,xx[j],yy[j]); wd=p[2]/cal['width'] if p else np.nan; mean=tot[j]/np.sqrt(n[j]); r1,d1=map(float,w.all_pix2world(p[0]-cal['dx'],p[1]-cal['dy'],0)) if p else (rr[j],dd[j]); mg=22.5-2.5*np.log10(G[yy[j],xx[j]]*cal['nmgy_per_sn']); e=q([r1],[d1])[0]; ok=bool(mean<3.5 and .75<wd<1.35)
            out.append(dict(image=k,mjd=o['mjd'],chip=ch,band=o['band'],ra=r1,dec=d1,sn=float(G[yy[j],xx[j]]),mag=float(mg),width=float(wd),other_max=float(mx[j]),n=int(n[j]),mean=float(mean),ok=ok,depth=cal['depth'],perr=float(np.hypot(p[4][1],p[4][2])*.186) if p else 1.)); print('   ','PASS' if ok else 'no  ','%.6f %.6f'%(r1,d1),'along %.0f off %.0f'%(e[0],e[1]-np.polyval(po,e[0])),'S/N %.1f mag %.2f width %.2f others max %.1f of %d mean %.1f'%(G[yy[j],xx[j]],mg,wd,mx[j],n[j],mean),flush=True)
        tst._m.clear()
    json.dump(out,open(S+f'{tag}_{k}.json','w'))
if __name__=='__main__':
    for i in sys.argv[1:]: main(int(i))
