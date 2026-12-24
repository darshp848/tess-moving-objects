"""per-object table and completeness tables for the branch"""
import sys;sys.path.insert(0,'code')
from ana2 import *
import json
def visits(q):
    "a visit = transits less than 1.2 days apart; returns visit id"
    q=q.sort_values(['sp','ob']);new=(q.sp!=q.sp.shift())|(q.ob-q.ob.shift()>1.2*86400e9);return q.assign(vis=new.cumsum())
if __name__=='__main__':
    d=load(sys.argv[1:]);O='/home/user/tess-moving-objects/gaia/c/';d=visits(d[d.seen])
    d['yr']=2014.5+(d.tt-2456840)/365.25
    q=d[d.obs]
    g=q.groupby('sp');v=q.groupby(['sp','vis']).agg(n=('det','sum'),t=('tt','min')).reset_index()
    o=pd.DataFrame(dict(transits_expected=g.size(),detected=g.det.sum(),orbit_ok_frac=g.good.mean().round(2),err3sig_med=g.err.median().round(2),V_med=g.V.median().round(2),V_min=g.V.min().round(2),r_min=g.r.min().round(2),r_max=g.r.max().round(2),chance_expected=g.pch.sum().round(2)))
    x=q[q.det].groupby('sp');o['G_med']=x.G.median().round(2);o['sep_med']=x.sep.median().round(3)
    o['visits']=v.groupby('sp').size();o['visits_ge2']=v[v.n>=2].groupby('sp').size();o['visits_ge3']=v[v.n>=3].groupby('sp').size();o=o.fillna({'visits_ge2':0,'visits_ge3':0})
    k=pd.read_csv(O+'KNOWN-OBJECTS.csv');o=k[['spkid','full_name','kind','class','H','first_obs']].merge(o.reset_index().rename(columns={'sp':'spkid'}),on='spkid').sort_values(['kind','V_med'])
    o.to_csv(O+'DETECTION-COUNTS.csv',index=False)
    w=q[q.det][['sp','full_name','tid','ob','ra','dec','dx','dy','G','V','r','delta','rate','vis']].copy();w['ob']=w.ob.astype(np.int64)
    for c,n in dict(ra=6,dec=6,dx=3,dy=3,G=2,V=2,r=3,delta=3,rate=2).items():w[c]=w[c].round(n)
    w.to_csv(O+'known-detections.csv.gz',index=False)
    print(o[o.kind!='trojan'].groupby('kind')[['transits_expected','detected','visits','visits_ge2','visits_ge3']].sum())
    print(len(o),'objects;',(o.detected>=3).groupby(o.kind).sum())
    print(o[(o.kind=='distant')&(o.detected>0)][['full_name','class','transits_expected','detected','orbit_ok_frac','V_med','G_med','visits','visits_ge2','visits_ge3','chance_expected']].head(70).to_string())
