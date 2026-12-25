"""KNOWN.md from the text template and the results; known.json from the results."""
import json,os,re
S=os.environ['S']; W=S+'/known/work/'; K=os.environ['P4']+'/known/'
L=lambda n: json.load(open(W+n)) if os.path.exists(W+n) else {}
s=open(S+'/known/tpl.md').read()
jp={}                                   # JPL answers by day
for f in ('jf.json','ja1.json','ja2.json','jf2.json','jf3.json','ja3.json','jf01.json','ja01.json','jfn.json','jan1.json','jan2.json','jaz.json','jaz2.json'):
    for d,v in L(f).get('nights',{}).items():
        for n,x in v.items():
            if x is not None: jp.setdefault(d[:10],{})[n]=x
D=['2000-09-03','2001-09-11','2001-09-19','2015-08-29','2015-10-29','2016-08-11','2017-07-21','2017-07-25','2017-08-21','2017-08-22','2024-08-26']
fmt=lambda d,n: 'no answer' if n not in jp.get(d,{}) else ('none' if jp[d][n]['n']==0 else ', '.join(f"{o[0].strip()} {o[1]:.0f}" for o in jp[d][n]['objects'][:3]))
for d in D: s=s.replace('{ALL '+d+'}',fmt(d,'all_ast')).replace('{TNO '+d+'}',fmt(d,'tno_cen_1deg'))
miss=lambda n:[d for d in D if n not in jp.get(d,{})]
s=s.replace('{ERISN}',str(sum(jp[d].get('control_eris',{'n':0})['n'] for d in D if d in jp))).replace('{MALL}',', '.join(miss('all_ast')) or 'none').replace('{MTNO}',', '.join(miss('tno_cen_1deg')) or 'none').replace('{MCOM}',', '.join(miss('comets_1deg')) or 'none')
c={d:jp[d]['comets_1deg']['objects'] for d in D if jp.get(d,{}).get('comets_1deg')}; s=s.replace('{COMNONE}',', '.join(d for d in c if not c[d]))
open(K+'KNOWN.md','w').write(s); print(re.findall(r'\{[A-Z][^}]*\}',s),{d:[(o[0],o[1]) for o in v] for d,v in c.items()},miss('all_ast'),miss('tno_cen_1deg'),miss('comets_1deg'))
sky={}
for f in ('sky.json',):
    for k,v in L(f).get('nights',{}).items(): sky[k[4:]]=[(o['name'],o['sep'],o['rate_ra'],o['rate_dec'],o['mag']) for o in (v.get('skybot') or {}).get('objects',[])[:3]]
for f in ('sky3.json','sky_0123.json'):
    for k,v in L(f).items(): sky[k]=dict(field=[(o['name'],o['sep'],o['rate_ra'],o['rate_dec'],o['mag']) for o in (v['field'] or {}).get('objects',[])[:3]],eris=[(o['name'],o['sep']) for o in (v['eris'] or {}).get('objects',[])[:1]])
z=L('sky2.json'); sky['2024-08-26T06:28:56Z']=[(o['name'],o['sep'],o['rate_ra'],o['rate_dec'],o['mag']) for o in (z or {}).get('objects',[])[:3]]
o=json.load(open(S+'/known/o_new.json'))['A36']
json.dump(dict(written_for='P4 (A36)',status='AI work, not checked by an astronomer, nothing was sent to anyone; "none" means not in the files named, on this date',lists_read='2026-12-25 05:44 to 06:40 UTC',alert=False,orbit={k:o[k] for k in ('state','epoch','el','chi2','positions','cov','p','F','o0')},searched_by_others=dict(cheng_li_yang_2025='DECaLS archive images, arXiv 2505.15806',nsc_dr2_rows=[dict(exposure=k,**z) for k,v in L('nscmeas.json').items() for z in v.get('within_3arcsec',[])],objects_of_others_on_the_same_exposures=L('same_exp.json')),mpc_orbits=L('all_new.json'),skybot=sky,jpl=jp,un165=L('un165.json'),isolated_tracklets=L('itfn_new.json').get('A36'),position_lists=L('pos_new_lists.json'),planted_rows=L('plant_new.json'),orbit_screens={k:L(k+'.json') for k in ('orb_new','orb_newj','orb_newg')},openrsi=L('openrsi.json'),near_misses_at_their_own_places=L('near_one.json'),w84_positions=L('w84_new.json'),sdss_positions=L('old_nights.json'),distant_objects_with_w84_positions=[x for x in L('far84.json') if x['name'] in ('2016 PY295','2017 MP42','2016 QX134')]),open(K+'known.json','w'),indent=1)
