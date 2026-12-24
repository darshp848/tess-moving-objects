import sys; sys.argv=[sys.argv[0],'all']
exec(open('/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/zfit.py').read().split("if __name__=='__main__':")[0].replace("I=[(Dt['m_'+k],Dt[k],k.split('_')[3]) for k in names]","I=[(Dt['m_'+k],Dt[k],k.split('_')[3],k) for k in names]"))
import os; from search import joint; from search.stack import Field
X,l,p,pb=pickle.load(open(S+'zorb_99999.pkl','rb')); E,N=pos(pb); d=jd-T0; F_=np.array([q[2] for q in I])
q=orbit.pack(fr,pb,np.zeros(1)); print('epoch',q['jd'][0],'bary state',q['bary'][0].tolist(),{k:round(float(v[0]),4) for k,v in q['el'].items()})
a,b=val(E,N); a,b=a[:,0],b[:,0]
for ff in ('zg','zr','zi'):
    m=F_==ff; 
    if m.any(): fl=a[m].sum()/b[m].sum(); print(ff,m.sum(),'S/N %.1f mag %.2f'%(a[m].sum()/np.sqrt(b[m].sum()),25+dict(zg=.5,zr=0,zi=-.2)[ff]-2.5*np.log10(max(fl,1e-6))))
G=np.arange(-3,3.01,.25); out=[]
for x0,x1 in ((-600,-430),(-430,-300),(-130,-33),(-33,33),(33,330),(330,420),(420,560),(560,800),(800,930),(930,1010),(1010,1120),(1120,1300),(1300,1600),(1600,1900)):
    m=(d>=x0)&(d<x1)
    if m.sum()<4: continue
    M=np.empty((len(G),len(G)))
    for i,y in enumerate(G):
        for j,x in enumerate(G): u_,v=val(E,N,(x,y)); M[i,j]=u_[m].sum()/np.sqrt(v[m].sum())
    k=np.unravel_index(M.argmax(),M.shape); sig=0.9/max(M.max(),1); wm=b[m]; tm=(wm*(jd[m]-2400000.5)).sum()/wm.sum(); print('days %.0f..%.0f images %d S/N at orbit %.1f, best %.1f at E %.2f N %.2f'%(d[m].min(),d[m].max(),m.sum(),M[12,12],M.max(),G[k[1]],G[k[0]]))
s=a/np.sqrt(np.maximum(b,1e-9)); o=np.argsort(-s)[:8]; print('single images, highest S/N:',[(I[i][3][:40],round(float(s[i]),1)) for i in o]); print('share of summed S/N^2 weight in the 10 heaviest images',np.sort(b)[::-1][:10].sum()/b.sum(),'median single S/N',np.median(s).round(2),'positive share',(s>0).mean().round(2)); hf=np.arange(n)%2==0; print('odd/even',[(a[m].sum()/np.sqrt(b[m].sum())).round(1) for m in (hf,~hf)])
D_='/home/user/tess-moving-objects/data/'; F1=Field(S+'s0019_1_4','slow'); h2=json.load(open(S+'p4b.json')); h3=dict(x=1202.7,y=1565.3,tx=1024,ty=1536,delta=35.,va=.0037,vb=0.); M1=orbit.Model(F1,h['x'],h['y']); print('TESS on the ZTF orbit: S19',orbit.zscore(F1,M1.path(pb),orbit.tile_norm(F1,h)).round(2))
for nm_,hh in (('s0073_1_3',h2),('s0059_1_4',h3)):
    if os.path.exists(D_+nm_+'/N_slow.npy') and os.path.exists(D_+nm_+'/peaks_slow_fwd.json'): F=Field(D_+nm_,'slow'); fa=joint.Far(F,hh,fr); print(nm_,orbit.zscore(F,fa.path(pb),fa.norm).round(2))
for ts in ('2010-11-15','2014-11-15','2019-12-11','2024-11-15','2026-12-25'):
    T_=Time(ts+'T00:00:00'); jj=T_.tdb.jd; o=(known.eph()[0,3].compute(jj)+known.eph()[3,399].compute(jj))/known.AU; qq=orbit.pack(fr,np.r_[pb,p],np.zeros(len(p)+1)); O=orbit.Orbits(qq['bary'],qq['jd'],min(jj,T0)-60,max(jj,T0)+60,h=8.); r_,d_=known.unit2sky(O.seen(jj,o)[0]); print(ts,'geocentre RA %.5f Dec %.5f'%(r_[0],d_[0]),'sd arcsec %.2f %.2f'%(r_.std()*np.cos(np.radians(d_[0]))*3600,d_.std()*3600))
# picture: stack along the orbit, all seasons and two halves
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
g=np.arange(-20,20.5,.5); GX,GY=np.meshgrid(g,g); f_,ax=plt.subplots(1,6,figsize=(18,3.4)); S_=[('2018-19',(-600,-33)),('Nov 2019 - Jan 2020',(-33,33)),('2020-21',(33,560)),('2021-22',(560,930)),('2022-24',(930,1900)),('all',(-9e9,9e9))]
for A_,(t_,(x0,x1)) in zip(ax,S_):
    m=(d>=x0)&(d<x1); num=np.zeros(GX.size); den=num.copy(); u_,v=val(E+GX.ravel()[None],N+GY.ravel()[None]); Z_=(u_[m].sum(0)/np.sqrt(np.maximum(v[m].sum(0),1e-9))).reshape(GX.shape); A_.imshow(Z_[:,::-1],origin='lower',extent=(20,-20,-20,20),cmap='gray',vmin=-3,vmax=8); A_.set_title(f'{t_}: {m.sum()} images, S/N {Z_[40,40]:.1f}',fontsize=9)
f_.suptitle('Peak 4: ZTF difference images stacked along one orbit (arcsec, north up, east left)',fontsize=10); f_.tight_layout(); f_.savefig('/home/user/tess-moving-objects/results/followup/peak4_ztf.png',dpi=65)
