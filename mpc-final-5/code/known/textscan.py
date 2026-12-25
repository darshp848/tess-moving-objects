"""Look through text files of public repositories for our orbit or our exposures. textscan.py DIR...  Lines or files with tilt 31.0 to 31.12 and node 321.6 to 322.0; exposure numbers of the file; places within 0.5 deg of ours at the nights are left to the position lists."""
import sys,os,re
I=re.compile(r'(?<![\d.])31\.(?:0\d*|1[01]\d*)(?![\d.])'); N=re.compile(r'(?<![\d.])32(?:1\.[6-9]\d*|2\.0\d*)(?![\d.])'); X=re.compile(r'(?<!\d)(562820|660462|660463|661964|661967|669945|1321786|602494)(?!\d)'); n=0
for D in sys.argv[1:]:
    for r,_,F in os.walk(D):
        for f in F:
            p=os.path.join(r,f)
            if not re.search(r'\.(txt|md|csv|json|jsonl|psv|tex|html|py|ipynb|yaml|yml|dat|log|tsv|obs|xml)$',f,re.I) or os.path.getsize(p)>2e8: continue
            n+=1; t=open(p,encoding='latin1').read(); L=t.split('\n')
            for k,l in enumerate(L):
                w=' '.join(L[k:k+12]) if len(l)<200 else l
                if I.search(l) and N.search(w) and len(l)<5000: print('ORBIT',p,k+1,l[:200])
            x=set(X.findall(t))
            if x: print('EXPOSURE',p,sorted(x))
print('files read',n)
