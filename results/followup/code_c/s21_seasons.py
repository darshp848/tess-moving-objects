"""Test 3: predict a window, test it, refit, next window. The rule file gets the spread before the images are loaded."""
from s21_pred import *; import subprocess,datetime
RF='/home/user/tess-moving-objects/results/followup/s0021_1334_1213_rules.txt'
def note(t): open(RF,'a').write(' '+datetime.datetime.utcnow().strftime('%H:%M')+' UTC '+t+'\n'); print(t,flush=True)
def key(r): return r['image']
def refit(rows,ch,seed=1):
    rng=np.random.default_rng(seed); n=len(ch); P0=np.r_[ch[rng.integers(n,size=4000)],ch[rng.integers(n,size=4000)]+.7*(ch[rng.integers(n,size=4000)]-ch[rng.integers(n,size=4000)])]
    S=Set(rows,ch[rng.integers(n,size=600)],nw=7); c=[]
    for sd in (1,2): p,z,h,_=sample(S,P0,360,96,seed=sd); c.append((z,p,h))
    b=max(c,key=lambda q:q[0]); ch=np.concatenate([q[2] for q in c]); g,s=shifts(S,b[1]); note('  refit with %d images: S/N %.2f and %.2f, 300 rigid shifts at most %.2f, TESS chi2 %.2f. %s'%(S.n,c[0][0],c[1][0],s.max(),tess_chi2(b[1][None])[0],show(ch))); return ch,b[1],S
if __name__=='__main__':
    ok=lambda r:r['info']<33554432 and r['maglim']>=19.0
    used=[r for r in json.load(open(W+'zl60.json')) if ok(r) and -60<=r['day']<=80]; ch,p,S=refit(used,np.load(W+'ch1.npy')); np.save(W+'chs0.npy',ch); print(season(S,p,[-60,-32,-16,0,16,32,80]))
    for i,win in enumerate([[(-170,-60),(80,150)],[(200,520)],[(-560,-170)],[(560,900)],[(900,1260)],[(-720,-560)]],1):
        rows={}
        for a,b in win:
            subprocess.run([sys.executable,'s21_zlist.py',f'chs{i-1}.npy',str(a),str(b),'5',f'zt.json'],stdout=subprocess.DEVNULL,check=True); rows.update({key(r):r for r in json.load(open(W+'zt.json'))})
        rows=[r for r in rows.values() if key(r) not in {key(u) for u in used}]; d=[a for w in win for a in w]; q=orb.sky(ch[::max(1,len(ch)//400)],[orb.obs(MJ0+x,'geo') for x in d])
        g=[r for r in rows if ok(r)]
        if len(g)<8: note(f'window {win}: only {len(g)} images, skipped'); np.save(W+f'chs{i}.npy',ch); continue
        if len(g)>220: g=sorted(sorted(g,key=lambda r:-r['maglim'])[:220],key=lambda r:r['mjd'])
        note(f'window {win}: {len(g)} images listed; place (RA, Dec, sd E and N in arcsec): '+'; '.join('day %d %.4f %.4f %.1f %.1f'%(x,*np.median(s,1),*(s.std(1)*3600)) for x,s in zip(d,q))); T,b=predict(ch,g,win); EN=T.en(ch[np.random.default_rng(5).choice(len(ch),1500)]); z=T.sn(None,(0,0),EN)[0].max(); rng=np.random.default_rng(5); sh=[(r*np.cos(t),r*np.sin(t)) for t,r in zip(rng.uniform(0,6.283,200),rng.uniform(40,120,200))]; c=np.array([T.sn(None,s,EN)[0].max() for s in sh]); pv=(1+(c>=z).sum())/201
        note('  result: %d images, S/N %.2f, 200 shifts median %.2f highest %.2f, p %.4f: %s'%(T.n,z,np.median(c),c.max(),pv,'PASS' if pv<.01 and z>=4 else 'no pass'))
        if not (pv<.01 and z>=4): break
        del T,EN; used+=g; ch,p,S=refit(used,ch); np.save(W+f'chs{i}.npy',ch); np.save(W+'best_s.npy',p); json.dump(used,open(W+'used.json','w')); print(season(S,p,[-720,-560,-170,-60,-32,0,32,80,200,520,900,1260]),flush=True)
