# cut/*.npz (cutout arrays, 3 MB) are kept outside the repository in /home/user/review_a19/cut_npz (git ignores cut/); png.py, extra.py and the local-noise step read them from cut/
import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C=[r for r in json.load(open('cut.json')) if r.get('status')=='ok']; fig,ax=plt.subplots(4,len(C),figsize=(1.8*len(C),7.4))
for i,r in enumerate(C):
    T=[r['image']]+['%s_other_%s'%(r['image'],o['image']) for o in r['others'] if o['status']=='ok'][:3]
    for j in range(4):
        a=ax[j,i]; a.set_xticks([]); a.set_yticks([])
        if j<len(T):
            try: s=np.load('cut/%s.npz'%T[j])['sn']; a.imshow(s[20:71,20:71],origin='lower',vmin=-3,vmax=8,cmap='gray_r'); a.plot([25],[25],'o',mfc='none',mec='r',ms=14,mew=.6); a.set_title(T[j][-17:][4:]+(' %s %.1f'%(r['filt'],r['sn']) if j==0 else ''),fontsize=5)
            except Exception as e: pass
fig.suptitle('A19 review: matched-filter S/N maps, 13 arcsec wide, N up in chip frame. Row 1: claimed image at claimed place. Rows 2-4: same sky place, other nights.',fontsize=7); plt.tight_layout(); plt.savefig('cutouts.png',dpi=90)
