# orbit through my places without the 24 September image; what is at the orbit's place in that image
exec(open('extra.py').read().split("b,f=fit")[0].rsplit("er=np.array",1)[0].replace("while len(T_)<4000","while len(T_)<1").replace("print(","(lambda *a:None)("))
er=np.array([np.hypot(max(x['err'],x['err_planted']),.02) for x in rows]); J_=jd.copy(); O_=ob.copy(); out={}
def go(keep,key):
    global jd,ob
    jd,ob=J_[keep],O_[keep]; ra=np.array([rows[i][key][0] for i in keep]); de=np.array([rows[i][key][1] for i in keep]); b,f=fit(ra,de,er[keep]); n=len(keep); jd,ob=J_,O_; P=pred(b.x); D_=np.array([[(rows[i][key][0]-P[i,0])*np.cos(np.radians(P[i,1]))*3600,(rows[i][key][1]-P[i,1])*3600] for i in range(len(rows))]); return 2*b.cost,D_,P,b.x
k5=[x['image'] for x in rows].index('c4d_170924_235635')
for key in('place','listed'):
    for lab,keep in(('all',list(range(len(rows)))),('without 0924',[i for i in range(len(rows)) if i!=k5])):
        c,D_,P,x=go(keep,key); print(key,lab,'chi2 %.1f, numbers %d, free %d'%(c,2*len(keep),2*len(keep)-6),'Sun distance %.2f Earth %.2f-%.2f'%(np.linalg.norm(x[:3]),P[:,2].min(),P[:,2].max())); out[key+' '+lab]=dict(chi2=c,n=len(keep),res=D_.round(3).tolist(),sun=float(np.linalg.norm(x[:3])))
        for i,r_ in enumerate(rows): print('   ',r_['image'],r_['band'],D_[i].round(2).tolist(),'err %.2f'%er[i])
        if key=='place' and 'without' in lab: Pk=P
for i in [z for z in range(len(rows)) if z!=k5]:
    c,D_,_,_=go([z for z in range(len(rows)) if z not in(k5,i)],'place'); print('left out',rows[i]['image'],'predicted minus measured',(-D_[i]).round(2).tolist(),'err %.2f'%er[i],'chi2 of rest %.1f'%c)
L=json.load(open('lists.json')); k=KS[5]; p=pickle.load(open(f'p_{k}.pkl','rb')); u=(Pk[k5,0]-L[k]['ra'])*np.cos(np.radians(L[k]['de']))*3600; v=(Pk[k5,1]-L[k]['de'])*3600; a,b=int(round((v+110)*4)),int(round((u+110)*4))
print('0924 orbit place',Pk[k5,:2].round(5),'S/N point there',p['A'][a,b],'peak within 0.75"',np.nanmax(p['A'][a-3:a+4,b-3:b+4]),'spread',p['B'][a,b],'fixed light S/N in template',(p['Ft']/p['Et'])[a,b],'raw S/N science before subtraction',(p['F']/p['E'])[a,b])
q=setpos()[11,5]+rows[k5]['off_from_listed']; a2,b2=int(round((q[1]+110)*4)),int(round((q[0]+110)*4)); print('0924 measured place: raw S/N',(p['F']/p['E'])[a2,b2],'template flux/sci err',(p['Ft']/p['E'])[a2,b2],'diff',p['A'][a2,b2])
json.dump(out,open('orbit2.json','w'),default=float)
