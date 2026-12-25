"""SkyDex text: lines with a tilt of 30.9 to 31.2 and a size of 41.2 to 42.1 au; files that name DECaLS / Legacy Survey exposures and moving-object searches; the P4 exposure numbers."""
import os,re,sys
R=sys.argv[1]; T=re.compile(r'(?<![\d.])(30\.9\d*|31\.[01]\d*)(?![\d])'); A=re.compile(r'(?<![\d.])(41\.[2-9]\d*|42\.0\d*)(?![\d])'); E=re.compile(r'(?<!\d)(488158|660462|660463|661964|661967|669945|670328|1321786|c4d_151029_005520|c4d_170721_05(?:4349|4645)|c4d_170725_0(?:65052|70105)|c4d_170821_041907|c4d_170822_040132|c4d_240826_062811)(?!\d)'); n=0; L=[]; X=[]; D=[]
for dp,_,fs in os.walk(R):
    for f in fs:
        p=os.path.join(dp,f)
        if f.rsplit('.',1)[-1].lower() not in('md','txt','csv','psv','json','tsv','py','log') or os.path.getsize(p)>4e7: continue
        t=open(p,encoding='utf8',errors='replace').read(); n+=1; q=os.path.relpath(p,R)
        for l in t.split('\n'):
            if len(l)<3000:
                if T.search(l) and A.search(l) and re.search(r'(?i)tno|kbo|incl|a_au|orbit|q=|perihel',l): L.append((q,l[:260]))
                m=E.search(l)
                if m: X.append((q,m[1],l[:160]))
        if f.endswith('.md') and re.search('DECaLS|2014B-0404',t) and re.search(r'(?i)trans-neptunian|TNO|distant object',t): D.append(q)
print('files',n); print('orbit-like lines',len(L)); [print('  ',x) for x in L[:20]]; print('exposure numbers',len(X)); [print('  ',x) for x in X[:20]]; print('md files that name DECaLS and distant objects',len(D),D[:40])
