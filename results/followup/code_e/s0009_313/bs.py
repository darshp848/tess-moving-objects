from maps import *; import requests,re
def hor(t,ds="DES=K26B14S;"):
    r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='json',COMMAND="'2026 BS14;'",EPHEM_TYPE="'OBSERVER'",CENTER="'807'",QUANTITIES="'1,9'",TLIST="'"+' '.join(f'{x+2400000.5:.6f}' for x in t)+"'",TLIST_TYPE="'JD'",ANG_FORMAT="'DEG'",CSV_FORMAT="'YES'",EXTRA_PREC="'YES'"),timeout=60).json()['result']
    return np.array([[float(q) for q in l_.split(',')[3:6]] for l_ in r.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
G=np.arange(58508,58532,1.); H=hor(G); done={}
print('JPL',H[0],H[-1],flush=True); seen={}
for g,(ra,de,V) in zip(G,H):
    try: L=pix.lst(ra,de)
    except Exception: continue
    for i,v in L.items():
        m=re.match(r'c4d_(\d\d)(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)',i); t=Time(f'20{m[1]}-{m[2]}-{m[3]}T{m[4]}:{m[5]}:{m[6]}').mjd
        if abs(t-g)<=1.01 and v[2] in 'gri': seen[i]=(t+30/86400,v)
print(sorted((i,v[1][2]) for i,v in seen.items()),flush=True)
for i,(t,v) in sorted(seen.items())[:5]:
    ra,de,V=hor([t])[0]; L=pix.lst(ra,de); v=L.get(i)
    if not v: print(i,'not on a CCD'); continue
    r=smap(v,ra,de,i[4:10],i); z=r[0]; ii,jj=int(HY/STP),int(HX/STP); s=z[ii-5:ii+6,jj-5:jj+6]; y=np.nan_to_num(z); pk=np.argwhere((y==maximum_filter(y,7))&(y>5.5)&(np.hypot(E,N)<100)); print('  offsets',i,sorted([(round(float(np.hypot(E[a_,b_],N[a_,b_]))),round(float(E[a_,b_]),1),round(float(N[a_,b_]),1),round(float(y[a_,b_]),1)) for a_,b_ in pk])[:25]); print('##',i,v[2],'RA %.5f Dec %.5f V %.1f'%(ra,de,V),'S/N within 1.5 arcsec %.1f'%(np.nanmax(s) if np.isfinite(s).any() else np.nan),'99.9%% of the map %.1f'%np.nanpercentile(z,99.9),flush=True)
