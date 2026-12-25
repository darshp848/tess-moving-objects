from fit import *
s_all=np.load('s_all.npy'); allidx=np.arange(len(rows)); out={}
def groups(idx):
    g=[[idx[0]]]
    for i in idx[1:]:
        if tdb[i]-tdb[g[-1][-1]]>60: g.append([i])
        else: g[-1].append(i)
    return g
def lin(idx,label):
    idx=np.asarray(idx); s,c,cov,ok=fit(s_all,idx); J=jac(s,idx,ra,dec); r0=wres(s,idx,ra,dec); m=len(idx)
    g_=np.linalg.norm(J.T@r0/np.sqrt((J**2).sum(0)))
    Q,_=np.linalg.qr(J); out[label]=dict(chi2=float(c),scaled_gradient_norm=float(g_),groups=[])
    for g in groups(list(idx)):
        if len(g)==m: continue
        best=None
        for th in np.radians(np.arange(0,360,1)):
            d=np.zeros(2*m)
            for i in g:
                k=list(idx).index(i); d[k]=10*np.sin(th)/sra[i]; d[m+k]=10*np.cos(th)/sdec[i]
            r=r0+d; dc=r@r-(Q.T@r)@(Q.T@r)-c
            if best is None or dc<best[0]: best=(float(dc),float(np.degrees(th)))
        out[label]['groups'].append(dict(group=nights[g[0]],n=len(g),lin_min_dchi2=best[0],pa=best[1],lin_could_shift_3sig=float(30/np.sqrt(best[0]))))
        print(label,nights[g[0]],'grad %.1e linear min dchi2 %.0f PA %.0f could shift %.2f"'%(g_,best[0],best[1],30/np.sqrt(best[0])))
lin(allidx,'all'); lin([i for i in allidx if not nights[i].startswith('2016')],'no2016'); lin([i for i in allidx if rows[i]['stn']!='X11'],'noVST'); lin([i for i in allidx if not nights[i].startswith('2024')],'no2024')
json.dump(out,open('linear.json','w'),indent=1)
