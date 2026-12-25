"""Joint fits of single tracklets that have no orbit in the lists, and of all comet tracklets."""
import sys; sys.argv=['pairs2.py','X','/dev/null','x'] if False else sys.argv
O=sys.argv[1]; src=open(__file__.replace('rest.py','pairs2.py')).read().split("res=[]; done=set()")[0]; exec(src)
out=[]; seen=set()
for k in sorted(K,key=lambda k:k['sep']/k['lim']):
    key=k['lines'][0][:12].strip(); 
    if not(k['list']=='cmt' or (k['list']=='unn' and k['lines'][0][5:12] not in OR)): continue
    if key in seen: continue
    seen.add(key); th=lines2obs(k['lines']); j=joint(th,[(Y0,E0,None),(Y0,E0,'us')],4,.1); d=dict(obj=O,list=k['list'],name=key,date=k['lines'][0][15:32],mag=k['lines'][0][65:70],n=th.n,tracklets_kept=sum(x['lines'][0][:12].strip()==key for x in K),joint=j,rms_alone=straight(th),motion=k['motion']); out.append(d)
    print(O,k['list'],key,d['date'],d['mag'],'n',th.n,'trk',d['tracklets_kept'],'alone %.2f'%d['rms_alone'],'chi2all %.3g us %.3g rms %.3g conv %s'%(j['chi2_all'],j['chi2_ours'],j['rms_theirs'],j['conv']) if j else None,flush=True)
json.dump(out,open(HERE+'/rest_%s.json'%O,'w'),indent=0,default=float)
