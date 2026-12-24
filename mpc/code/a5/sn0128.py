"""Why two S/N values on 28 January 2023: the same filter with one flat sky for a 521 px box next to the chip edge, and with a local sky and the masks."""
from m5 import *
F=load('decam-1167887-N11'); m=json.load(open(S5+'meas_c4d_230128_062242.json')); x,y=m['x'],m['y']; X,Y=int(round(x)),int(round(y)); h=260; s=np.s_[max(0,Y-h):Y+h+1,max(0,X-h):X+h+1]; sg=F.f/2.355
def sn(sub,bad): 
    sub=np.where(bad,0,sub); G=gaussian_filter(sub,sg); g=G[~bad]; sd=rob(g); G=G-np.median(g); j,i=Y-s[0].start,X-s[1].start; return G[j-1:j+2,i-1:i+2].max()/sd,sd,G[j-1:j+2,i-1:i+2].max()
raw=F.raw[s]; z=~np.isfinite(raw)|(raw==0); print('box',raw.shape,'object x,y %.1f %.1f'%(x,y),'share flagged %.3f'%F.dq[s].mean()); print('flat sky, no mask (as the reviewer): S/N %.1f sd %.2f peak %.1f'%sn(raw-np.median(raw[~z]),z)); print('local sky 96 px, no mask: %.1f sd %.2f peak %.1f'%sn(F.a[s],z)); print('local sky, masks: %.1f sd %.2f peak %.1f'%sn(F.a[s],F.bad[s]))
b=sep.Background(np.ascontiguousarray(F.raw),mask=F.bad,bw=96,bh=96).back()[s]; print('sky in the box: 5th, 50th, 95th percentile',np.percentile(b,[5,50,95]),'pixel noise',1/np.sqrt(F.ivm)); print('sky white-noise sd of filtered map expected %.2f'%(1/np.sqrt(F.ivm)/np.sqrt(4*np.pi)/sg)); 
print('sky by rows',np.round(np.median(raw,1)[::40],1)); print('by columns',np.round(np.median(raw,0)[::40],1))
