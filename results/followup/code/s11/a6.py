from env import *
from search import followup as f
h,S=pickle.load(open(SC/'orbit_h.pkl','rb')); rng=np.random.default_rng(0)
for nm,fn in (('TESS only','lsq_0_0.15.npz'),('TESS + May 2018','lsq_1_0.15.npz')):
    q=np.load(SC/fn); X=q['x']+rng.multivariate_normal(np.zeros(6),q['C'],1500)*q['sc']; P=orbit.pack(S['frame'],X,np.zeros(1500)); el=P['el']; print(nm,'e<1 share',round(float((el['e']<1).mean()),2),'q 95%',np.percentile(el['q'],[2.5,97.5]).round(3))
    S2=dict(S); S2['chain']=X; S2['chain_z']=np.zeros(1500); pickle.dump((h,S2),open(SC/('orbit_L%d.pkl'%(1 if 'May' in nm else 0)),'wb')); C=f.Cloud(S2,1500,-1100,850,h=4.)
    for n,m,ra,de in (('23 May 2018',58261.20733663,218.24371705,-29.08660314),('15 Feb 2019 g',58529.3215,217.13133,-30.47911),('27 Feb 2019 i',58541.3918,216.57097,-30.60172),('18 Mar 2019 VST',58560.38992,215.38052,-30.66838),('13 Jul 2018 (unopened)',58312.03475,None,None),('24 Aug 2016',57624.0229,None,None)):
        a,b,L,W=C.middle(m,'decam'); E,N=f.offsets(C.at(m,'decam'),a,b)
        if ra: c=np.cos(np.radians(b)); d=np.array([(ra-a)*c*3600,(de-b)*3600]); K=np.cov(E,N)+np.eye(2)*.8**2; t='measured minus predicted %.1f %.1f, %.1f sigma (measuring error 0.8")'%(*d,np.sqrt(d@np.linalg.solve(K,d)))
        else: t=''
        print('  ',n,round(a,5),round(b,5),'95%% region %.0f x %.1f arcsec'%(L*60,W*60),t)
import json
q=np.load(SC/'lsq_1_0.15.npz'); b=orbit.pack(S['frame'],q['x'][None],np.zeros(1)); json.dump(dict(note='private; bound or not is open',fit='13 TESS positions (floor 0.15 px) and the mean DECam place of 23 May 2018 (0.15 arcsec); no February 2019 position used; no limit on e',epoch_jd_tdb=float(b['jd'][0]),barycentric_icrf_state_au_auday=b['bary'][0].tolist(),heliocentric_icrf_state=b['helio'][0].tolist(),elements={k:float(v[0]) for k,v in b['el'].items()},tess_positions=json.load(open(SC/'tesspos.json')),decam_2018_05_23=json.load(open(SC/'may.json'))),open('/home/user/tess-moving-objects/results/followup/s11peak_orbit.json','w'),indent=1)
