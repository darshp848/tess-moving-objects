"""Cutouts of the measured exposures (own sky place, 10 arcsec) and, below each, one empty other night at the same sky place."""
import glob; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from m5 import *; from nights5 import crop
def stamp(F,ra,de,n=33,p=.263):
    g=(np.arange(n)-n//2)*p/3600; X,Y=np.meshgrid(-g/np.cos(np.radians(de)),g); x,y=F.pix(ra+X,de+Y); z=map_coordinates(gaussian_filter(F.a,.8),[y,x],order=1,mode='constant'); return z*np.sqrt(F.ivm)*2.6
if __name__=='__main__':
    N=json.load(open(S5+'nights.json')); M=[json.load(open(p)) for p in sorted(glob.glob(S5+'meas_*.json'))]; fig,ax=plt.subplots(2,len(M),figsize=(1.55*len(M),3.7))
    for i,m in enumerate(M):
        F=load(m['id']); 
        if m['id'].endswith('-N2') and m['mjd_mid']<57500: F.align(m['raw'][0],m['raw'][1])
        r,d=m['raw']; ax[0,i].imshow(stamp(F,r,d),origin='lower',vmin=-3,vmax=8,cmap='gray_r'); ax[0,i].set_title(m['image'][4:]+'\n'+m['filter'][:2]+' S/N %.0f'%m['sn'],fontsize=7)
        o=[n for n in N if n['im']==m['image'] and 'expect' in n and not('191211' in n['im'] and '200317' in n['other'])]; o.sort(key=lambda n:-n['expect'])
        if o: F,_=crop(S5+f"oth/{m['image']}__{o[0]['other']}.npz"); ax[1,i].imshow(stamp(F,m['ra'],m['dec']),origin='lower',vmin=-3,vmax=8,cmap='gray_r'); ax[1,i].set_title('other night\n'+o[0]['other'][4:10]+' '+o[0]['band'],fontsize=7)
    [ (a.set_xticks([]),a.set_yticks([])) for a in ax.ravel()]; plt.tight_layout(); plt.savefig(P0+'/../A5.png',dpi=110)
