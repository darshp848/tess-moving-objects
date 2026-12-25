import json,os
D=os.environ['Q_DL']+'/'; L=lambda n:json.load(open(D+n)); t=open(D+'../code/known_tpl.md').read(); s=L('sky.json')['nights']; allj=L('jplall.json') if os.path.exists(D+'jplall.json') else {'nights':{},'log':[]}
for d in('2023-07-31','2024-08-24','2024-09-04'):
    x=(s.get('A35 '+d) or {}).get('skybot'); v='no answer' if not x else ('nothing within 15 arcmin' if not x['objects'] else f"{x['objects'][0]['name'].lstrip('- ')}, {x['objects'][0]['sep']:.0f}")
    t=t.replace('SKY'+d[5:7]+d[8:],v)
c=lambda n:[(k,(q['controls'].get(n) or {}).get('skybot')) for k,q in s.items() if 'controls' in q]
g=lambda n:sum(isinstance(x,dict) and x['sep']<5 for _,x in c(n))
t=t.replace('SKYN',str(g('136199 Eris'))+' of the 10').replace('on SKYM.','on '+str(g('81298'))+' of the 10.').replace(' nights asked','')
t=t.replace('COMCTL','Comet 67P is found by JPL at its place on 1 September 2016 (0.6 arcsec). No other comet control was run.')
a={d:(allj['nights'].get(d) or {}).get('all_ast','not asked') for d in('2016-09-01','2018-11-20')}
t=t.replace('- JPLALL','- JPL with all asteroids (box of 3.3 arcmin half width) was asked for two nights only: '+'; '.join(f"{d}: "+('no answer within 5 minutes' if x is None else x if isinstance(x,str) else ('no object' if x['n']==0 else 'found '+', '.join(o[0] for o in x['objects']))) for d,x in a.items())+'. That is a gap, not a "no match". For near asteroids the Center\'s file and SkyBoT stand in.')
t=t.replace("**Would their search see it?**","No numbered object has a discovery date of 1 to 9 September 2016 at Cerro Tololo.\n\n**Would their search see it?**") if False else t
t=t.replace("- Isolated tracklets of W84 on those nights exist (133 lines), none near A35.","- No numbered object was discovered at Cerro Tololo on 1 to 9 September 2016, by the Center's list.\n- Isolated tracklets of W84 on those nights exist (133 lines), none near A35.")
t=t.replace("a field that the team published as searched, on all three nights that field was taken","a field that the team published as part of its survey, on all three nights that field was taken")
open(D+'../known.md','w').write(t)
json.dump(dict(written_for='A35',lists_read='2026-12-25',alert=False,program_2016B_0288=dict(pi='Scott Sheppard (Carnegie Institution)',title='Extreme Trans-Neptunian Objects: Towards a Super-Earth in the Outer Solar System',nights_awarded=5.5,**L('prog.json')),objects_tied_to_0288_exposures=L('fin.json')['objects_tied'],nights=L('near.json'),mpc_orbits=L('all.json'),objects_2016QR=L('r2016.json'),skybot=s,jpl=L('jpl.json'),jpl_all_asteroids=allj,isolated_tracklets=L('itfn.json')['A35'],kids_mahlke_2018=L('kids.json'),orbitsift=L('sift.json'),ve39_joint_fits=L('ve.json'),not_answered=[k for k,v in s.items() if not v.get('skybot')]),open(D+'../known.json','w'),indent=1)
print(t.count('\n'),[l for l in t.splitlines() if 'SKY' in l or 'JPLALL' in l or 'COMCTL' in l])
