from pk import *
s=[d for f in ('res1_P.json','res2_P.json') for r in json.load(open(W+f)).values() for d in r['sources'] if d['ok']]; s.sort(key=lambda d:d['mjd'])
G=[(d['mjd'],d['ra'],d['dec'],float(np.hypot(d['perr'],.05)),'decam') for d in s]; C=np.load(W+'cloudP2.npy')
cs=[d for r in json.load(open(W+'res3_P.json')).values() for d in r['sources'] if d['ok']]
for d in cs:
    g=G+[(d['mjd'],d['ra'],d['dec'],.08,'decam')]; q=sky(C,[obs(d['mjd'])])[0]; k=np.argmin(np.hypot((q[0]-d['ra'])*.98,q[1]-d['dec'])); p,Cv,c2,r=fit(g,C[k],lab='with 9 Oct i %.2f'%d['mag']); print('   ',state(p)['el'])
    if c2<40: np.savez(W+'fitP3.npz',p=p,C=Cv)
    o=pred(draw(p,Cv,200),[58764.17548],mid=p)[0]; print('   predicts 8 Oct: %.6f %.6f'%o[:2],'sd',np.sqrt(np.diag(o[2])).round(2))
    for l in lst2(o[0],o[1]):
        if l['image'].startswith('c4d_191008_0411'):
            G2,w,a,bd,sd=smap(l,True); x,y=map(float,w.all_world2pix(o[0],o[1],0)); X,Y=int(round(x)),int(round(y)); print('   chip',l['chip'],'x %.0f y %.0f'%(x,y),'masked' if not(0<=Y<bd.shape[0] and 0<=X<bd.shape[1]) or bd[Y,X] else 'good', 'S/N max within 4 px',G2[max(Y-4,0):Y+5,max(X-4,0):X+5].max().round(1) if 0<=X<2046 and 0<=Y<4094 else '')
