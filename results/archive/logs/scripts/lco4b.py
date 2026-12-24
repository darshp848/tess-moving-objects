import sys; sys.path.insert(0,'.'); import lco4, night, pickle, numpy as np, json, math; lco4.setup(); I=pickle.load(open(lco4.S+'lco4.pkl','rb')); A=lco4.cat0(); R=[]
# leak: light of catalogued stars that reaches the predicted place, Moffat wings (beta 2.5), in units of the frame's noise in one matched aperture. Drop a frame when it exceeds 0.5
for i in I:
    ra,de=i['place']; E,N=night.off(ra,de,A[:,0],A[:,1]); r=np.hypot(E,N)/lco4.SC; al=i['sg']*2.355/(2*math.sqrt(2**(1/2.5)-1)); pk=10**(.4*(i['zp']-A[:,2]))*1.5/math.pi/al**2; w=pk*(1+(r/al)**2)**-2.5; ap=4*math.pi*i['sg']**2; i['leak']=float(w[r*lco4.SC>1.5].sum()*ap/(i['sd']*math.sqrt(ap))); i['nearstar']=float((r*lco4.SC).min())
ok=[i for i in I if i['leak']<.5]
for i in I: print(i['name'],'leak %.2f nearest catalogued star %.1f"'%(i['leak'],i['nearstar']),'' if i['leak']<.5 else 'dropped')
O=[]
for nm,L in (('all frames',I),('frames without star light at the place',ok),('of these, first half',[i for i in ok if i['jd']<2459581.0]),('of these, second half',[i for i in ok if i['jd']>2459581.0]),('Tenerife',[i for i in ok if i['site'][0]=='Z']),('McDonald',[i for i in ok if i['site'][0]=='V'])):
    o,st=lco4.test(nm,L,400); O.append(o); print({a:(round(b,2) if isinstance(b,float) else b) for a,b in o.items()},flush=True)
    if nm.startswith('frames'): pickle.dump(st,open(lco4.S+'lco4_st.pkl','wb'))
R=json.load(open('../../results/archive/p4_lco.json')); R=[r for r in R if not r['name'].startswith(('all','frames','of these','Tene','McDo'))]+O; json.dump(R,open('../../results/archive/p4_lco.json','w'),indent=0,default=float)
