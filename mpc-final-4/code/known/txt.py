import re,html
T=lambda f:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',open(f,errors='ignore').read())))
for f in ('1608.08772.html','1606.02294.html'):
    t=T(f); print('#####',f,len(t))
    for m in re.finditer(r'(?i)faster than|slower than|beyond (about |~ ?)?\\?(sim ?)?50 ?au|closer than|within (about )?50|not (follow|recover)|main belt|three (images|times)|arcsec(onds)? (per|/) ?h|0288|Minor Planet Center',t): print('##',t[max(0,m.start()-200):m.end()+220])
for f,p in (('n2014b.html','2014B-0404'),('n2019a.html','2019A-0305'),('n2019b.html','2019B-1014')):
    t=T(f)
    print('=====',f,len(t),p,[t[max(0,m.start()-250):m.end()+30] for m in re.finditer(p,t)][:2])
