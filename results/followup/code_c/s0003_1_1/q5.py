from pk import *
ra,de=14.573548,-16.584294; k=cat(ra,de,.02,.02); d=np.hypot((k['ra']-ra)*.958,k['dec']-de)*3600; o=np.argsort(d)[:3]; print('catalog near the 1 Sep place:',[(round(float(d[i]),1),round(float(22.5-2.5*np.log10(max(k['flux_z'][i],1e-3))),2)) for i in o])
n=0;t=0
for l in sorted(lst2(ra,de),key=lambda l:-l['exp']):
    if abs(l['mjd']-58362.4)<.6 or l['band'] not in 'riz' or n>=6: continue
    G,w,_,bd,_=smap(l); x,y=map(int,w.all_world2pix(ra,de,0)); 
    if 5<x<G.shape[1]-5 and 5<y<G.shape[0]-5 and not bd[y,x]: n+=1; print('  ',l['image'],l['band'],'smoothed S/N max within 1 arcsec %.1f'%G[y-4:y+5,x-4:x+5].max())
