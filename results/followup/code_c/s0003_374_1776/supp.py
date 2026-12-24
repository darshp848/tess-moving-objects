"""Reported orbits (Zenodo 25157200 table S1, SkyDex CSV files) like ours; also any row with a place near our path. Reads files as data only."""
import csv,sys,glob,os,re
csv.field_size_limit(10**9); W='/home/user/work/fu_slow/'; n=0; H=[]; files=0
def num(r,ks):
    for k in ks:
        try: return float(r[k])
        except (KeyError,TypeError,ValueError): pass
fs=[W+'dl_zen/S1.csv']+glob.glob(W+'dl_sky/skydex/**/*.csv',recursive=True)
for f in fs:
    if os.path.getsize(f)>6e7: print('skipped, too large',f[-70:]); continue
    files+=1
    with open(f,encoding='utf8',errors='replace') as h:
        try:
            for r in csv.DictReader(h):
                i=num(r,('i_deg','i','inc_deg','incl_deg','inclination','inclination_deg')); O=num(r,('node_deg','node','Omega_deg','om','raan_deg','long_node_deg')); a=num(r,('a_au','a','semi_major_axis_au'))
                if i is None or O is None: continue
                n+=1
                if abs(i-15.634)<.6 and abs((O-99.65+180)%360-180)<3 and (a is None or abs(a-39.29)<4): H.append((a,num(r,('e',)),i,O,num(r,('argp_deg','peri_deg','peri','w','arg_peri_deg')),f[-80:],[v for v in list(r.values())[:3]]))
        except csv.Error as x: print(f[-60:],x)
print('files',files,'rows with orbits',n,'similar',len(H)); [print(h) for h in sorted(H,key=str)[:25]]
