import sys,json,pickle,numpy as np
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; sys.path.insert(0,S); import rf; from search import orbit
Q=json.load(open(S+'phot3.json')); R=json.load(open(S+'j3_ssois.json')); m={r['image'][:17]:r['mjd']+r['exptime']/2/86400 for r in R if r['archive']=='decam'}
D=[(m[q['image']],q['ra'],q['dec'],max(q['sig'],.06),'decam') for q in Q]
for l,d,t in (('2018+2020+2021 without 2017',rf.D+D[4:],None),('DECam only',D,None),('all',rf.D+D,1)):
    x,C,a,b,c2=rf.fit(d,wprior=1e-3,it=40); print(l,'chi2 %.1f for %d numbers'%(c2,2*len(d)),'E',a.round(2),'N',b.round(2)); p=rf.draw(x,C); print('  ',rf.show(p)); 
pickle.dump((x,C),open(S+'fit3c.pkl','wb')); json.dump(rf.D+D,open(S+'astrom3.json','w')); b0=(rf.mu+rf.Lc@x)[None]
q=orbit.pack(rf.fr,b0,np.zeros(1)); np.save(S+'state3.npy',np.r_[q['jd'],q['bary'][0]]); print('epoch JD TDB',q['jd'][0],'barycentric ICRF state',q['bary'][0].tolist())
from scipy.ndimage import maximum_filter
print('CFHT u on the final orbit:')
for d,v in rf.N.items():
    s=rf.sky(b0,[rf.obs(v['mjd'],'cfht')])[0]; z=np.load(S+f'cf_{d}.npz'); H=z['sn'].shape[0]//2; x_=(s[0,0]-v['ra0'])*np.cos(np.radians(v['de0']))*18000+H; y_=(s[1,0]-v['de0'])*18000+H; i,j=int(round(y_)),int(round(x_)); T=z['T']; sn=z['sn']; f=z['fl'][i-2:i+3,j-2:j+3]; w=sn[i-2:i+3,j-2:j+3]; ts=1.48*np.median(abs(T-np.median(T))); print(' night',d,'S/N at place %.1f, best within 0.4 arcsec %.1f, singles'%(sn[i,j],w.max()),z['s1'][:,i-2:i+3,j-2:j+3].max((1,2)).round(1).tolist(),'template there, sigma %.1f'%(T[i-3:i+4,j-3:j+4].max()/ts),'5-sigma depth / u',round(24.4+2.5*np.log10(300)-2.5*np.log10(max(f.max(),1e-3)),2))
s=rf.sky(rf.draw(x,C),[rf.obs(61398.2,'decam'),rf.obs(61420.3,'decam')]); print('now: 2026-12-24.2',np.median(s[0],1),s[0].std(1)*3600,'2027-01-15',np.median(s[1],1))
