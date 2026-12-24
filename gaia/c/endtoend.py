"""end-to-end completeness from known objects: session A's accepted list (after extend.py and all rules) against the objects Gaia crossed"""
import sys;sys.path.insert(0,'code')
from ana2 import *
import re
t=pd.read_csv('true_sky.csv');t=t[t.jpl_name.notna()|t.gaia_tag.notna()].copy();t['ok']=t.fails.isna();t['okr']=t.fails.isna()|(t.fails.astype(str).str.strip()=='r')
def key(s):
    s=str(s);m=re.match(r'^\s*(\d+)[ (]',s+' ') if not re.match(r'^\s*\d{4} [A-Z]{2}',s) else None
    return ('n',int(m[1])) if m else ('p',re.sub(r'[^A-Z0-9]','',(re.search(r'\(?([A-Z]?/?\d{4} [A-Z]{1,2}\d*)\)?',s) or [s,s])[1].upper()))
def tk(s):
    a=str(s).split('/');return ('n',int(a[-1])) if a[-1].isdigit() and int(a[-1])>0 else ('p',re.sub(r'[^A-Z0-9]','',a[0].upper()))
T=set()
for r in t[t.ok].itertuples():
    if isinstance(r.jpl_name,str):T.add(key(r.jpl_name))
    if isinstance(r.gaia_tag,str):T.add(tk(r.gaia_tag))
R2=set()
for r in t[t.okr].itertuples():
    if isinstance(r.jpl_name,str):R2.add(key(r.jpl_name))
    if isinstance(r.gaia_tag,str):R2.add(tk(r.gaia_tag))
A=set()
for r in t.itertuples():
    if isinstance(r.jpl_name,str):A.add(key(r.jpl_name))
    if isinstance(r.gaia_tag,str):A.add(tk(r.gaia_tag))
print(t[t.ok][['jpl_name','gaia_tag','r_mid','G','visits']].drop_duplicates().sample(4,random_state=2).to_string(),t.ok.sum())
d=load(['b1','b2']);w=d[(d.kind!='comet')&d.good&d.obs&(d.r>5.5)&(d.r<30)]
g=w.groupby('sp').agg(kind=('kind','first'),name=('full_name','first'),V=('V','median'),cross=('det','size'),det=('det','sum'),r=('r','median'),rmin=('r','min'));al=d[d.good&d.obs].groupby('sp');g['rall']=al.r.median();g['span']=w.groupby('sp').tt.agg(lambda x:x.max()-x.min())
g['Gp']=g.V-.09;g['kk']=[key(n) for n in g.name];g['rec']=[k in T for k in g.kk];g['recr']=[k in R2 for k in g.kk];g['listed']=[k in A for k in g.kk]
g=g[(g.cross>=8)&((g.kind=='distant')|(g.rall>5.55))]          # Trojans: only those beyond 5.55 au on average, since the rule asks 5.5 at mid-arc
print(g[(g.Gp<20.5)&g.listed&~g.recr].groupby('kind').size())
B=[10,19,19.5,20,20.25,20.5,20.75,21,21.5]
for k,z in g.groupby('kind'):print(k);print(z.groupby(pd.cut(z.Gp,B),observed=True).agg(n=('rec','size'),passed=('rec','sum'),frac=('rec','mean'),no_r_rule=('recr','sum'),frac2=('recr','mean'),listed=('listed','sum')).round(2).T.to_string())
q=g[g.kind=='distant'];print(q.pivot_table(index=pd.cut(q.Gp,[10,20,20.5,20.75,21,21.5]),columns=pd.cut(q.r,[5.5,8,12,18,30]),values='rec',aggfunc=['sum','size'],observed=True).to_string())
print(q[(q.Gp<20.75)&~q.rec].round(2).to_string());g.drop(columns='kk').to_csv('endtoend.csv')

print('fails of listed known objects',t.fails.value_counts().head(12).to_dict())
n=t[t.jpl_name.notna()];n=n.assign(k=[key(x) for x in n.jpl_name]);n=n[n.k.isin(set(g[(g.kind=='distant')&~g.recr].kk) if False else set(key(x) for x in q[(~q.recr)&q.listed].name))];print(n[['jpl_name','r_mid','G','visits','detections','chi2_dof','score','loo_max','fails']].to_string())
print(q[(~q.recr)&(q.Gp<20.75)][['name','cross','det','r','span','Gp','listed']].round(2).to_string())
f=g[g.kind=='distant'];print('distant passing all rules but distance: by detections in the log',f.groupby(pd.cut(f.det,[-1,3,7,12,20,40,200])).recr.agg(['size','sum']).T.to_string())
