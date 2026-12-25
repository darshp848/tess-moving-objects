"""known.json from the partial results. build5.py WORKDIR OUT"""
import sys,json,os
W=sys.argv[1]; r=lambda f: json.load(open(os.path.join(W,f))) if os.path.exists(os.path.join(W,f)) else {}
al=r('all.json'); sk=r('sky.json')['nights']; b=r('jpl_b.json'); s={**r('split1.json')}; 
for k,v in r('split2.json').items(): s[k]=v
pl=r('plantj.json'); hs=r('hzsky.json'); it=r('itfn.json')['A36']; el=r('elements.json'); e2=r('elem2.json'); P=r('plant.json'); N={}
for k,v in al['dates'].items():
    d=k[4:]; q=sk[k]['skybot']
    N[d]=dict(a36_motion_arcsec_per_hour_east_north=v['our_motion'],own_computation=dict(nearest=v['nearest'],within_3arcmin=v['within_3arcmin'],distant_within_1deg=v['distant_1deg'],distant_nearest=v['distant_nearest'],control_miss_arcsec=v['control_miss_arcsec']),
      skybot=dict(within_15arcmin=q and q['n'],nearest=[dict(name=x['name'],sep_arcsec=x['sep'],motion=[x['rate_ra'],x['rate_dec']],mag=x['mag']) for x in (q or {'objects':[]})['objects'][:3]],controls={a:c.get('skybot') for a,c in sk[k]['controls'].items()}),
      jpl=dict(distant_within_1deg=b.get(d,{}).get('tno_cen_1deg','no answer'),comets_within_1deg=b.get(d,{}).get('comets_1deg','no answer'),control_eris=b.get(d,{}).get('eris','no answer'),all_asteroids_box_3_3arcmin=s.get(d,'no answer'),control_asteroid=pl.get(d,'not run'),horizons_places_of_skybot_bodies=hs.get(d)))
t=lambda x:{a:c for a,c in x.items() if a!='gct_same_tilt'}
json.dump(dict(status='Lists read 25 December 2026 from 06:58 UTC by an AI program; no astronomer has checked it. No match in the lists read. Nothing was sent to anyone.',units='sep in arcsec; motion in arcsec an hour, east and north (JPL gives numbers as text)',nights=N,isolated_tracklets=it,orbit_comparison={**t(el),**e2},position_lists=P),open(sys.argv[2],'w'),indent=1)
