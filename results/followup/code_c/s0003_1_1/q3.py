from pk import *
G=[(58368.24284,14.481663,-16.657697,.12,'decam'),(58368.24373,14.481545,-16.657744,.25,'decam'),(58372.15501,14.415906,-16.705624,.18,'decam'),(58372.15384,14.415996,-16.705531,.2,'decam')]
json.dump(G,open(W+'gQ.json','w')); C=cloud(G,n=400,rlim=(20,70)); np.save(W+'cloudQ2.npy',C); json.dump([list(G[0][:3]),list(G[2][:3])],open(W+'posQ.json','w')); e=els(C); print({k:np.percentile(v,[2.5,16,50,84,97.5]).round(2).tolist() for k,v in e.items()})
q=pred(C,[58362.37976])[0]; print('1 Sep z:',q[0],q[1],'sd',np.sqrt(np.diag(q[2])).round(2)); l=[x for x in lst2(q[0],q[1]) if x['image']=='c4d_180901_090610']
print('chips there',[x['chip'] for x in l])
