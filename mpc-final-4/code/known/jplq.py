import sys,json,time,os
Q=os.environ['Q_DL']; sys.argv=['x',Q+'/o.json',Q+'/pos.json',Q+'/jpl.json','jpl']
src=open(os.path.dirname(os.path.abspath(__file__))+'/services.py').read().split('\nnights = {}')[0].replace('TMO = 240','TMO = 100').replace("range(6)","range(2)")
i=src.index("rate_dec=float(z.get("); k=src.index("mag=str(g(",i); src=src[:i]+"rate_dec=float(next(v for a_,v in z.items() if a_.startswith('Dec') and '/h' in a_)), "+src[k:]
exec(src)
P={}
for p in A['A35']['positions']: P.setdefault(p['utc_mid'][:10],p)
HZ=json.load(open(Q+'/hz.json')); F=['2016-09-01','2018-11-20','2024-08-24']
for d in F+[x for x in P if x not in F]:
    p=P[d]; R=res['nights'].setdefault(d,{}); u,s,ra,de=p['utc_mid'],p['stn'],p['ra_deg'],p['dec_deg']; h=HZ['A35 '+d]['136199 Eris']
    for n,a in (('control_eris',(h[0],h[1],.05,{'sb-class':'TNO,CEN'})),('tno_cen_1deg',(ra,de,1,{'sb-class':'TNO,CEN'})),('comets_1deg',(ra,de,1,{'sb-kind':'c'}))):
        t=time.time()
        try: x=jpl(u,s,a[0],a[1],a[2],d+' '+n,two=True,**a[3])
        except Exception as e: x=None; res['log'].append(f'{d} {n}: {e!r}'[:300])
        R[n]=None if x is None else dict(n=x['n'],warning=x['warning'],objects=[(q['name'],q['sep'],q['rate_ra'],q['rate_dec'],q['mag']) for q in x['objects'][:6]]); save(); print(d,n,round(time.time()-t),R[n],flush=True)
print(res['log'])
