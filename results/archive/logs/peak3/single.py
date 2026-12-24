import sys,json; sys.path.insert(0,'/home/user/tess-moving-objects/results/archive/peak3'); import night,ps1night,pickle
R=[]
for n in sorted({e['night'] for e in ps1night.E}):
    for im in ps1night.load(n):
        try:
            o,st,k=night.run(n+' single',[im],.25,verbose=0)
            if o.get('sn',0)>=3.5: print(n,im['name'][-22:],'S/N %.1f exp %.1f dE %.2f dN %.2f width %.2f control>=5 %d'%(o['sn'],o['expected'],o['dE'],o['dN'],o['width_ratio'],o['control_sn5']),flush=True)
            if o.get('sn',0)>=5: pickle.dump((st,o),open('st_one_%s.pkl'%im['name'][-12:],'wb'))
            R.append(o)
        except Exception as e: print(n,repr(e)[:80])
json.dump(R,open('r_single.json','w'),default=float)
