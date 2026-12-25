import json,glob,os
for f in sorted(glob.glob(os.environ['S']+'/g96/res/*_45.json')):
    r=json.load(open(f)); p=r.get('planted',{}); q=lambda k:'%s/%s lost %s'%(p[k]['found'],p[k]['of'],p[k].get('lost','?')) if k in p else '-'
    print(r['no'],'V',r['V'],'nights',r['nights'],'exp',r['expected_sn'],r['expected_sn_07'],'| sn',r['sn'],'limit',r['limit'],'med',r['moved_median'],'p',r['p'],'n',r['n_moved'],'clean',(r.get('without_best_track') or {}).get('p'),'| G',r['G_best'],list(r['night_sn'].values()),'| V:',q('V'),'| V+.7:',q('V+0.7'),'| empty',r['empty']['sn'],r['empty']['p'],'miss',r.get('miss_arcsec'),r.get('at_true_place'),r.get('G_true_place'))
