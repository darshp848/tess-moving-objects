from pk import *
A1=(58368.24284,14.481676,-16.657546,.10,'decam'); B1=(58372.15501,14.415963,-16.705434,.15,'decam'); B2=(58372.15384,14.416019,-16.705439,.2,'decam')
for l,g in (('7 Sep r + track',[A1]),('7 + 11 Sep + track',[A1,B1,B2])):
    C=cloud(g,n=400,rlim=(20,80)); e=els(C); print(l,{k:np.percentile(v,[2.5,16,50,84,97.5]).round(2).tolist() for k,v in e.items()})
    if len(g)==1:
        q=pred(C,[B1[0]])[0]; d=np.array([(B1[1]-q[0])*np.cos(np.radians(B1[2])),B1[2]-q[1]])*3600; print('  predicts 11 Sep r: measured minus predicted',d.round(1),'sd',np.sqrt(np.diag(q[2])).round(1),'chi2 %.2f'%(d@np.linalg.solve(q[2]+np.eye(2)*.02,d)),'region cov',q[2].round(1).tolist())
np.save(W+'cloudQ1.npy',C)
p,Cv,c2,r=fit([A1,B1,B2],np.median(C,0),lab='Q'); print('residual sigma',r.round(1))
json.dump([[x[0],x[1],x[2]] for x in (A1,B1)],open(W+'posQ.json','w'))
