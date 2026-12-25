from fit import *; from fit import t0
s_all=np.load('s_all.npy'); n=len(rows); allidx=np.arange(n)
nightlist=sorted(set(nights))
def groups(idx):
    g=[[idx[0]]]
    for i in idx[1:]:
        if tdb[i]-tdb[g[-1][-1]]>60: g.append([i])
        else: g[-1].append(i)
    return g
def predcov(s,cov,i):
    p0,_=predict(s,[i]); J=np.zeros((2,6))
    for kx in range(6):
        d=np.zeros(6); d[kx]=STEP[kx]
        a,_=predict(s+d,[i]); b,_=predict(s-d,[i]); df=(a-b)[0]/(2*STEP[kx])
        J[:,kx]=[df[0]*np.cos(dec[i])*206264.806,df[1]*206264.806]
    return J@cov@J.T
out={'leave_night_out':[],'group_shift':{}}
for nt in nightlist:
    keep=np.array([i for i in allidx if nights[i]!=nt]); left=[i for i in allidx if nights[i]==nt]
    s,c,cov,ok=fit(s_all,keep)
    for i in left:
        a,b=resid(s,[i],ra,dec); P=predcov(s,cov,i); Ct=P+np.diag([sra[i]**2,sdec[i]**2]); v=np.array([a[0],b[0]])
        ev=np.linalg.eigvalsh(P)
        out['leave_night_out'].append(dict(night=nt,ok=bool(ok),chi2_rest=float(c),off_ra=float(a[0]),off_dec=float(b[0]),off_arcsec=float(np.hypot(*v)),
          pred_1sig_major=float(np.sqrt(ev[-1])),nsigma=float(np.sqrt(v@np.linalg.solve(Ct,v)))))
        print(nt,'off %.3f" pred 1sig %.3f" nsig %.2f'%(out['leave_night_out'][-1]['off_arcsec'],np.sqrt(ev[-1]),out['leave_night_out'][-1]['nsigma']))
def shift_test(idx,label):
    s0,c0,cov0,ok0=fit(s_all,idx); res=[]
    for g in groups(list(idx)):
        if len(g)==len(idx): continue
        worst=None; allok=True
        for kdir in range(24):
            th=2*np.pi*kdir/24; RA=ra.copy(); DEC=dec.copy()
            for i in g:
                RA[i]+=np.radians(10*np.sin(th)/3600)/np.cos(dec[i]); DEC[i]+=np.radians(10*np.cos(th)/3600)
            s,c,cov,ok=fit(s0,idx,RA,DEC,maxit=60)
            if not ok:
                s,c,cov,ok=fit(s,idx,RA,DEC,maxit=60)
            allok&=bool(ok)
            dra,dde=resid(s,idx,RA,DEC); mx=float(max(np.abs(dra/sra[idx]).max(),np.abs(dde/sdec[idx]).max()))
            if worst is None or c-c0<worst[0]: worst=(float(c-c0),kdir*15,mx,float(c))
        # linear estimate of largest shift with delta chi2 = 9
        could=10*3/np.sqrt(max(worst[0],1e-9))
        d=dict(group=[nights[i] for i in g],min_dchi2=worst[0],pa_deg=worst[1],max_resid_sigma_after=worst[2],chi2_after=worst[3],
               chance_after=float(chi2dist.sf(worst[3],2*len(idx)-6)),could_shift_3sig_arcsec=float(could),all_converged=allok)
        res.append(d); print(label,d['group'][0],len(g),'min dchi2 %.1f at PA %d, could shift %.2f", maxres %.1f sig, conv %s'%(worst[0],worst[1],could,worst[2],allok))
    out['group_shift'][label]=dict(chi2=float(c0),dof=2*len(idx)-6,groups=res)
shift_test(allidx,'all')
shift_test(np.array([i for i in allidx if not nights[i].startswith('2016')]),'no2016')
shift_test(np.array([i for i in allidx if rows[i]['stn']!='X11']),'noVST')
shift_test(np.array([i for i in allidx if not nights[i].startswith('2024')]),'no2024')
json.dump(out,open('tests.json','w'),indent=1)
