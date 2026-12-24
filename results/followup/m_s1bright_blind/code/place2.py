# places again from the PSF-flux map after the fixed light is taken away (peak within 1 arcsec of the orbit place), then the orbit again
exec(open('orbit2.py').read().split("for key in('place','listed')")[0])
c,D_,P,x=go([i for i in range(len(rows)) if i!=k5],'place'); L=json.load(open('lists.json')); res=[]
for i,k in enumerate(KS):
    p=pickle.load(open(f'p_{k}.pkl','rb')); cd=np.cos(np.radians(L[k]['de'])); u=(P[i,0]-L[k]['ra'])*cd*3600; v=(P[i,1]-L[k]['de'])*3600; a,b=int(round((v+110)*4)),int(round((u+110)*4)); w=4
    M=p['F']-p['Ft']; E=np.hypot(p['E'],p['Et'])*p['norm'][0]; q=M[a-w:a+w+1,b-w:b+w+1]; j,l=np.unravel_index(np.nanargmax(q),q.shape); a1,b1=a-w+j,b-w+l; s=M[a1-2:a1+3,b1-2:b1+3]; yy,xx=np.mgrid[-2:3,-2:3]; T2=np.stack([np.ones(25),xx.ravel(),yy.ravel(),xx.ravel()**2,yy.ravel()**2,(xx*yy).ravel()],1); f=np.linalg.lstsq(T2,s.ravel(),rcond=None)[0]; o=np.linalg.solve([[2*f[3],f[5]],[f[5],2*f[4]]],[-f[1],-f[2]]); o=np.clip(o,-2,2)
    U,V=G[b1]+o[0]*.25,G[a1]+o[1]*.25; rows[i]['place2']=[L[k]['ra']+U/3600/cd,L[k]['de']+V/3600]; fl=M[a1,b1]; rows[i]['mag_point_diff']=float(22.5-2.5*np.log10(fl)); rows[i]['SN_diff']=float(fl/E[a1,b1]); rows[i]['fixed_SN_here']=float((p['Ft']/p['Et'])[a1,b1]); er[i]=max(er[i],.05); Lq=setpos()[11,i]; rows[i]['minus_listed']=[U-Lq[0],V-Lq[1]]
    a3=p['A'][a1,b1]; print(k,'place',np.round(rows[i]['place2'],5),'S/N %.1f'%rows[i]['SN_diff'],'mag %.2f'%rows[i]['mag_point_diff'],'fixed %.1f'%rows[i]['fixed_SN_here'],'minus listed',np.round(rows[i]['minus_listed'],2),'from first orbit',np.round([U-u,V-v],2))
m=np.array([r_['minus_listed'] for r_ in rows]); g=[i for i in range(10) if i!=k5]; md=np.average(m[g],0,1/er[g]**2); print('one common shift',md.round(3)); [print('  residual to listed',rows[i]['image'],(m[i]-md).round(2),'err %.2f'%er[i]) for i in range(10)]
o2={}
for lab,keep in(('all ten',list(range(10))),('without 0924',g)):
    c,D_,P2,x=go(keep,'place2'); print(lab,'chi2 %.1f numbers %d; Sun distance %.2f'%(c,2*len(keep),np.linalg.norm(x[:3])),D_.round(2).tolist(),'rms',np.sqrt((D_[keep]**2).mean(0)).round(3)); o2[lab]=dict(chi2=c,numbers=2*len(keep),res=D_.round(3).tolist(),sun=float(np.linalg.norm(x[:3])))
json.dump(dict(rows=[{a:r_[a] for a in('image','band','place2','mag_point_diff','SN_diff','fixed_SN_here','minus_listed')} for r_ in rows],err=er.tolist(),common=md.tolist(),orbit=o2,listed_minus_shift=(m-md).tolist()),open('place2.json','w'),default=float)
