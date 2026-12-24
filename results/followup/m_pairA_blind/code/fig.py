from ana import *
import os
import sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s0=int(sys.argv[1]); N=np.load('null.npz'); S=json.load(open('sets.json')); J=json.load(open(f'place2_{s0}.json')); sh=J['common']; SP=setpos(); w=24; n=len(KS); f=plt.figure(figsize=(16,7))
for i,k in enumerate(KS):
    p=ld(k); u,v=SP[s0,i]+sh; a,b=int(round((v+110)*4)),int(round((u+110)*4)); r=J['rows'][i]
    for j,(M,t) in enumerate(((p['F']/p['E']/p['norm'][0],'image'),(p['Ft']/p['E'],'other nights'))):
        ax=f.add_axes([.025+.0695*i,.72-.19*j,.066,.16]); ax.imshow(M[a-w:a+w+1,b-w:b+w+1],origin='lower',vmin=-3,vmax=9,cmap='gray_r',extent=(-6.1,6.1,-6.1,6.1)); ax.add_patch(plt.Circle((0,0),1.4,fill=False,ec='tab:red',lw=1)); ax.set_xlim(6.1,-6.1); ax.set_xticks([]);ax.set_yticks([])
        if j==0: ax.set_title(f"{k[4:]} {r['band']}\nS/N {r.get('SN',r['forced_SN']):.1f}",fontsize=7)
        if i==0: ax.set_ylabel(t,fontsize=9)
f.text(.02,.955,f'Set {s0}: S/N maps for a point source, 12 arcsec wide, North up, East left. Circle: listed place after one common shift. Lower row: the same sky on other nights, same scale.',fontsize=10)
for x,l,t in(('A',.05,'Statistic A (point-like)'),('B',.37,'Statistic B (5 arcsec aperture)')):
    ax=f.add_axes([l,.08,.28,.36]); hi=max([z[x] for z in S if z[x]==z[x]]+[12]); bn=np.arange(-1,hi+2,.4); ax.hist(N[x+'_moved'],bn,histtype='step',color='tab:gray',label='path moved, 4000'); ax.hist(N[x+'_scrambled'],bn,histtype='step',color='tab:orange',label='places scrambled, 4000')
    if x=='A': ax.hist(N['A_freepeak'],bn,histtype='step',color='tab:green',label='each image its own best peak, 4000')
    ax.set_yscale('log'); ax.set_ylim(.5,8000); ax.plot([z[x] for z in S],np.full(len(S),1.),'|',color='tab:blue',ms=14,label=f'{len(S)} sets'); ax.annotate(f'set {s0}',(S[s0][x],1.3),ha='center',va='bottom',fontsize=9); ax.set_xlabel(t); ax.set_ylabel('trials'); ax.legend(fontsize=8,frameon=False,loc='upper center')
z=np.load(f'stack_{s0}.npz'); rr=np.hypot(*np.meshgrid(np.arange(-8,8.01,.2),np.arange(-8,8.01,.2)))
for M,l,t in((z['S'],.69,f'Mean of images, set {s0}'),(z['PS'],.85,'Stars, same images')):
    ax=f.add_axes([l,.08,.14,.36]); ax.imshow(M/np.nanmax(M[rr<1.5]),origin='lower',extent=(-8,8,-8,8),vmin=-.1,vmax=.7,cmap='gray_r'); ax.set_xlim(8,-8); ax.set_title(t,fontsize=9)
f.savefig(f'set{s0}.png',dpi=90)
