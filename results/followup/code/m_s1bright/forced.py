"""TEST F: highest S/N of the 6 arcsec map within max(5, 5 + ... ) of the predicted place, chance from 300 random places of the same chip."""
import json; from orb import *; import det; from spotpos import lmap; import spotpos
rng=np.random.default_rng(11); J=json.load(open(D+'out/predF.json')); COUNT='c4d_170912_014009 c4d_170923_000316 c4d_170924_235635 c4d_171011_003101 c4d_171017_020508 c4d_171017_020708'.split(); tot=0; null=np.zeros(1000); n=0; out=[]
import shutil
for q in J:
    for c in q['chips']:
        if not __import__('os').path.exists(D+f"out/binF_{q['image']}_{c}.npz"): print(q['image'],c,'no file, not measured'); continue
        src=D+f"out/binF_{q['image']}_{c}.npz"; tmp=D+f"out/bin_F{q['image']}_{c}.npz"; shutil.copy(src,tmp); M,good,E,N,z,u=lmap('F'+q['image'],c,(3,6,12)); S=M[6]; R=max(5.,2.45*q['sd'][1]); Sg=np.where(good,S,np.nan)
        stat=lambda e,n_:np.nanmax(np.where((np.hypot(E-e,N-n_)<R),Sg,np.nan)) if (good&(np.hypot(E-e,N-n_)<R)).sum()>.5*np.pi*R*R/1.1 else np.nan
        s0=stat(0,0); share=good[np.hypot(E,N)<R].mean() if (np.hypot(E,N)<R).any() else 0; ri=int(R/1.048)+2; H,W=S.shape; V=[]; t=0
        yy,xx=np.mgrid[-ri:ri+1,-ri:ri+1]; dk=np.hypot(yy,xx)*1.048<R
        while len(V)<300 and t<20000:
            t+=1; j,i=rng.integers(ri,H-ri),rng.integers(ri,W-ri)
            if np.hypot(E[j,i],N[j,i])<30: continue
            b=Sg[j-ri:j+ri+1,i-ri:i+ri+1][dk]; 
            if np.isfinite(b).mean()>=.5: V.append(np.nanmax(b))
        V=np.array(V); p=(V>=s0).mean() if np.isfinite(s0) else np.nan; cnt=q['image'] in COUNT
        print(q['image'],q['band'],c,'share on good pixels %.2f'%share,'S/N %.2f'%s0,'chance median %.2f, p = %.3f'%(np.median(V),p),'3 arcsec map %.1f, 12 arcsec map %.1f'%tuple(np.nanmax(np.where(good&(np.hypot(E,N)<R),M[k],np.nan)) if share>0 else np.nan for k in (3,12)),'' if cnt else '(does not count: seen before)')
        out.append(dict(image=q['image'],chip=c,share=float(share),sn=float(s0),p=float(p),counts=cnt))
        if cnt and np.isfinite(s0): tot+=s0; null+=rng.choice(V,1000); n+=1
print('counted images on good pixels:',n,'sum %.2f'%tot,'share of random sums at least as high: %.4f'%(null>=tot).mean()); json.dump(out,open(D+'out/forced.json','w'),indent=0)
