import sys,re,requests,html
for u in sys.argv[1:]:
    r=requests.get(u,headers={'User-Agent':'generic-client/1.0'},timeout=(15,60)); t=re.sub(r'<(script|style)[\s\S]*?</\1>','',r.text); L=[(m[0],re.sub(r'<[^>]*>','',m[1]).strip()) for m in re.findall(r'<a[^>]*href="([^"]*)"[^>]*>([\s\S]*?)</a>',t)]; t=html.unescape(re.sub(r'<[^>]*>',' ',t)); t=re.sub(r'\s*\n\s*','\n',re.sub(r'[ \t]+',' ',t)); print('=====',u,r.status_code,len(t)); print(t[:6000]); print([l for l in L if 'wp-' not in l[0]][:60])
