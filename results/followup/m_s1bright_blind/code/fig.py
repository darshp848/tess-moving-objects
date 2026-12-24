from ana import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
J=json.load(open('place2.json')); L=json.load(open('lists.json')); N=np.load('null.npz'); S=json.load(open('sets.json')); st=np.load('stack2.npz')
f=plt.figure(figsize=(15,7.6)); w=24
for i,k in enumerate(KS):
    p=pickle.load(open(f'p_{k}.pkl','rb')); r=J['rows'][i]; u=(r['place2'][0]-L[k]['ra'])*np.cos(np.radians(L[k]['de']))*3600; v=(r['place2'][1]-L[k]['de'])*3600; a,b=int(round((v+110)*4)),int(round((u+110)*4)); lu,lv=np.array(setpos()[11,i])+J['common']-[u,v]
    for j,(M,t) in enumerate(((p['F']/p['E']/p['norm'][0],'image'),(p['Ft']/p['E'],'other nights'))):
        ax=f.add_axes([.02+.097*i,.70-.24*j,.092,.2]); ax.imshow(M[a-w:a+w+1,b-w:b+w+1],origin='lower',vmin=-3,vmax=9,cmap='gray_r',extent=(-6.1,6.1,-6.1,6.1)); ax.add_patch(plt.Circle((0,0),1.4,fill=False,ec='tab:red',lw=1)); ax.plot([lu],[lv],'+',color='tab:blue',ms=8); ax.set_xlim(6.1,-6.1); ax.set_xticks([]);ax.set_yticks([])
        if j==0: ax.set_title(f"{k[4:]} {r['band']}\nS/N {r['SN_diff']:.1f}",fontsize=8)
        if i==0: ax.set_ylabel(t,fontsize=9)
f.text(.02,.95,'Set 11: S/N maps for a point source, 12 arcsec wide, North up, East left. Circle: place measured here. Cross: listed place after one common shift. Lower row: the same sky on other nights, same scale.',fontsize=10)
for x,l,t in(('A',.05,'Statistic A (point-like)'),('B',.37,'Statistic B (5 arcsec aperture)')):
    ax=f.add_axes([l,.08,.28,.33]); bn=np.arange(-1,19,.4); ax.hist(N[x+'_moved'],bn,histtype='step',color='tab:gray',label='path moved, 4000'); ax.hist(N[x+'_scrambled'],bn,histtype='step',color='tab:orange',label='places scrambled, 4000'); ax.set_yscale('log'); ax.set_ylim(.5,5000)
    v=[s[x] for s in S]; ax.plot(v,np.full(25,1.),'|',color='tab:blue',ms=14,label='25 sets'); ax.annotate('set 11',(S[11][x],1.3),ha='center',va='bottom',fontsize=9); ax.set_xlabel(t); ax.legend(fontsize=8,loc='upper center',frameon=False); ax.set_ylabel('trials')
M=st['S']; ax=f.add_axes([.69,.08,.14,.33]); sc=np.nanmax(M[(np.hypot(*np.meshgrid(np.arange(-8,8.01,.2),np.arange(-8,8.01,.2)))<1.5)]); ax.imshow(M/sc,origin='lower',extent=(-8,8,-8,8),vmin=-.1,vmax=.5,cmap='gray_r'); ax.set_xlim(8,-8); ax.set_title('Mean of 8 images, set 11',fontsize=9)
P=st['P']; ax=f.add_axes([.85,.08,.14,.33]); ax.imshow(P/P.max(),origin='lower',extent=(-8,8,-8,8),vmin=-.1,vmax=.5,cmap='gray_r'); ax.set_xlim(8,-8); ax.set_title('Stars, same images',fontsize=9)
f.savefig('set11.png',dpi=95)
