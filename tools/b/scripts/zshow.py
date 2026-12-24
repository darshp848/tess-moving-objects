import re,sys,os,glob
for f in sorted(glob.glob(sys.argv[1]+'/*.out')):
    if len(sys.argv)>2 and not any(a in f for a in sys.argv[2:]): continue
    print('#',os.path.basename(f), end=' ')
    for l in open(f):
        m=re.search(r"'n': (\d+)",l); n=m[1] if m else ''
        if l.startswith('inject'):
            q=re.search(r"'results': (\[\[.*?\]\])",l)
            if q: r=eval(q[1]); print('|',l[:11].strip(),'n',n,'within3',sum(e<=3 for s,e in r),'S/N median',sorted(s for s,e in r)[12])
            else: print('|',l[:60].strip())
        elif "'sn'" in l: print('|',l.split()[0],'n',n,*re.findall(r"'(sn|off_max|off_med|dx|dy|r|rmag|lim5)': (-?[\d.]+)",l))
        else: print('|',l[:70].strip())
