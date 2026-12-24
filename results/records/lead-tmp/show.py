import subprocess,json,sys
G=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,cwd='/home/user/tess-moving-objects').stdout
tot={}
for b in 'bcde':
  for f in G('ls-tree','-r','--name-only',f'origin/survey-{b}','results').split():
    if f'part-{b}/' in f and f.endswith('.json') and '/s0' in f:
      r=json.loads(G('show',f'origin/survey-{b}:{f}'))
      if 'count' not in r: print(b,f,list(r)[:5]);continue
      n=[r['count'][q] for q in('fwd','rev')]
      print(b,f.split('/')[-1],r['mode'],'fwd',n[0]['6.5'],n[0]['7'],n[0]['7.5'],'rev',n[1]['6.5'],n[1]['7'],n[1]['7.5'],'SN',r['depth'].get('sn',[0]*3)[2],'t',sum(r['seconds'].values()))
      for h in r['peaks']['fwd']:
        if h['good'] and h['z']>=7.5: print('     ',round(h['z'],1),round(h['x']),round(h['y']),round(h['vx'],2),round(h['vy'],2),'d',round(h['delta'],1),'shape',round(h.get('vet',{}).get('shape',0),2),h.get('known'))
      for o in r['known_in_range']:
        if o['V']<22.2 and o['z'] is None: print('      missed',o['name'],o['V'],round(o['rate'],1),o['on_chip'])
