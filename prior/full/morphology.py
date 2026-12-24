from vet import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
def localstamp(q,xy):
 a,flux,ok=extract(q,xy)
 y,x=np.mgrid[-10:11,-10:11]
 bg=a[(x*x+y*y>=16)&np.isfinite(a)]
 if len(bg)<80 or ok.mean()<.5:return np.zeros_like(a)
 return (a-np.median(bg))/max(.6,1.4826*np.median(abs(bg-np.median(bg))))
def shape(sec):
 dest,t,w,q=setup(sec);_,tt,_,qq=setup(str(sec)+'_h')
 a=[r for r in csv.DictReader(open(dest/'repeat.csv')) if r['repeat']=='True']
 a.sort(key=lambda r:-float(r['hold']))
 out=[];pictures=[]
 dd={}
 for r in a:
  x,y=int(r['x']),int(r['y']);sign=1 if r['mode']=='pro' else -1
  z=(x//256*256,y//256*256)
  if z not in dd:dd[z]=geo(w,*z,t)[1]
  xy=[x,y]+sign*dd[z][int(r['idx'])]
  hxy=CubicSpline(t,xy)(tt)
  stamps=[localstamp(q,xy),localstamp(qq,hxy)]
  indices=np.array_split(np.arange(len(tt)),4)
  parts=[localstamp(qq[g[0]:g[-1]+1],hxy[g]) for g in indices]
  def assess(A):
   core=A[9:12,9:12];center=np.nanmax(core)
   region=A[5:16,5:16]
   Y,X=np.mgrid[-5:6,-5:6]
   ann=np.nanmax(region[X*X+Y*Y>=9])
   return bool(center>=2 and center>ann and A[10,10]>0)
  record={k:r[k] for k in ('mode','x','y','score','hold','ra','dec','vx','vy','near_Makemake')}
  record['quarters']=sum(assess(A) for A in parts)
  record['both']=all(assess(A) for A in stamps)
  record['compact']=record['both'] and record['quarters']>=3
  record['middle']=[round(float(v[10,10]),2) if np.isfinite(v[10,10]) else None for v in parts]
  out.append(record);pictures.append(stamps+parts)
 (dest/'morph.json').write_text(json.dumps(out,indent=1))
 for m in ['pro','anti']:
  group=[r for r in out if r['mode']==m]
  print(sec,m,len(group),sum(r['compact'] for r in group),[(r['x'],r['y'],r['quarters']) for r in group if r['compact']][:20])
 if not out:return
 order=sorted(range(len(out)),key=lambda i:(-out[i]['compact'],-float(out[i]['hold'])))[:10]
 fig,axs=plt.subplots(len(order),6,figsize=(10,len(order)*1.45),squeeze=False,facecolor='#11253c')
 for j,i in enumerate(order):
  for k,A in enumerate(pictures[i]):
   ax=axs[j,k];ax.imshow(A,origin='lower',cmap='magma',vmin=-2,vmax=6)
   ax.add_patch(plt.Circle((10,10),2.45,color='#50e2d8',fill=False,lw=.8))
   ax.set_xticks([]);ax.set_yticks([])
   if k==0:ax.set_ylabel(f"{out[i]['mode']}  {out[i]['x']}, {out[i]['y']}",rotation=0,ha='right',va='center',color='white')
   if j==0:ax.set_title(['Search','Reserved','Part 1','Part 2','Part 3','Part 4'][k],color='white')
 fig.subplots_adjust(hspace=.1,wspace=.06,left=.19,right=.99,top=.96,bottom=.02)
 fig.savefig(dest/'stamps.png',dpi=105,bbox_inches='tight')
if __name__=='__main__':shape(int(sys.argv[1]))

