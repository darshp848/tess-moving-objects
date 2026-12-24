from env import *
from search import followup as f
from scipy.optimize import curve_fit
R=dict(g=(20.2,22.4),i=(19.3,21.4),z=(19.0,21.3))
for ref in ('190227_092325','190215_074213','190715_015718','190715_015919','190814_002000'):
    J=json.load(open(SC/f'dg_{ref}.json')); im={c:f.ccd_image(c,'ls-dr10',SC/'ccd') for c in J['chips']}
    def fw(d):
        a,w=im[d['chip']]; x,y=d['x'],d['y']; s=np.array(a[max(0,y-9):y+10,max(0,x-9):x+10],float)
        if s.shape!=(19,19) or not np.isfinite(s).all(): return None
        s=s-np.median(np.r_[s[:3].ravel(),s[-3:].ravel(),s[:,:3].ravel(),s[:,-3:].ravel()]); yy,xx=np.mgrid[-9:10,-9:10]
        g=lambda q,A,x0,y0,s1,s2,t: (A*np.exp(-((np.cos(t)*(xx-x0)+np.sin(t)*(yy-y0))**2/2/s1**2+(-np.sin(t)*(xx-x0)+np.cos(t)*(yy-y0))**2/2/s2**2))).ravel()
        try: p,_=curve_fit(g,0,s.ravel(),(s[9,9],0,0,1.8,1.8,.3),maxfev=400)
        except Exception: return None
        r=(s.ravel()-g(0,*p)); return abs(p[3]),abs(p[4]),p[1],p[2]
    st=[fw(d) for d in J['det'] if d['max_other']>15 and d.get('cat_sep',9)<.4 and 15<d['sn']<300][:120]; st=[q for q in st if q]; w0=np.median([np.sqrt(q[0]*q[1]) for q in st]); ps=[]
    for d in J['det']:
        if not(d['n_other']>=2 and d['max_other']<3.5 and d['near_orbit']<=30 and R[J['filt']][0]<=d['mag']<=R[J['filt']][1]): continue
        q=fw(d)
        if not q: continue
        lo,hi=sorted(q[:2]); d['w']=(lo/w0,hi/w0)
        if lo/w0>.75 and hi/w0<1.35 and np.hypot(q[2],q[3])<2:
            r,e=im[d['chip']][1].all_pix2world(d['x']+q[2],d['y']+q[3],0); d['ra'],d['dec']=float(r),float(e); ps.append(d)
    json.dump(ps,open(SC/f'sel_{ref}.json','w')); print(ref,J['filt'],'star width',round(w0,2),'5-sigma mag',round(np.median([d['mag']+2.5*np.log10(d['sn']/5) for d in J['det']]),2),'pass',len(ps))
    for d in sorted(ps,key=lambda d:d['near_orbit'])[:25]: print('  ',d['chip'][-3:],round(d['ra'],5),round(d['dec'],5),'EN',round(d['E']),round(d['N']),'sn',round(d['sn'],1),'mag',round(d['mag'],2),'near',round(d['near_orbit'],1),'other',round(d['max_other'],1),d['n_other'],'cat',round(d['cat_sep'],2),round(d['cat_flux'],2),'w',np.round(d['w'],2))
