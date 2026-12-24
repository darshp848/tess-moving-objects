import sys,json,re,urllib.request,urllib.parse,numpy as np
n=sys.argv[1];s,c,d=map(int,re.findall(r'\d+',n));L='/home/user/work/lead/'
K=json.load(open(L+f'known/s{s:04}_c{c}_ccd{d}.json'))
for m,x in(('fast',''),('slow','_slow')):
    r=json.load(open(f'/home/user/tess-moving-objects/results/part-c/{n}{x}.json'));P=json.load(open(L+f'data/small/{n}/peaks_{m}_fwd.json'))
    for o in r['known_in_range']:
        if o['z'] or o['V']>=22.2 or o['on_chip'][1]-o['on_chip'][0]<17: continue
        k=[q for q in K if q['name']==o['name']][0];tr=np.array(k['track']);X=[np.interp(r['tref'],tr[:,0],tr[:,i]) for i in(1,2)]
        nm=re.sub(r'^\((\d+)\).*',r'\1',o['name'])
        try: j=json.load(urllib.request.urlopen('https://ssd-api.jpl.nasa.gov/sbdb.api?sstr='+urllib.parse.quote(nm),timeout=30))['orbit'];q=(j['condition_code'],j['n_obs_used'],j['data_arc'],j['first_obs'],j['last_obs'])
        except Exception as e: q=str(e)[:60]
        H=sorted([(round(float(np.hypot(h['x']-X[0],h['y']-X[1])),1),round(h['z'],1),round(h['vx'],1),round(h['vy'],1)) for v in P.values() for h in v['hits'] if np.hypot(h['x']-X[0],h['y']-X[1])<40 and np.hypot(h['vx']-k['vx'],h['vy']-k['vy'])<1.5])
        print(m,o['name'],'V',round(o['V'],1),'place',np.round(X),'v',k['vx'],k['vy'],'chip',o['on_chip'],'orbit code, obs, arc:',q,'raw peaks within 40 px (dist,z,vx,vy):',H[:4])
