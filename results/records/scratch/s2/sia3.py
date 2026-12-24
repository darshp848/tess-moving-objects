import requests,re,sys
for ra,de,d in ((260.3457,-28.1049,'1305'),(272.847,-31.8854,'1406'),(273.1605,-31.8554,'1406'),(260.983,-27.294,'1303'),(9.5838,-7.4205,'1910'),(26.64,4.2,'20')):
    for i in range(4):
        try: t=requests.get('https://datalab.noirlab.edu/sia/calibrated_all',params=dict(POS=f'{ra},{de}',SIZE='0.02'),timeout=(15,100)).text; break
        except requests.RequestException: t=''
    r=sorted({q for q in re.findall(r'siaRef=([^&]*)&',t) if q.startswith('c4d_'+d) and '_oo' in q and ('_ooi' in q)}); print(ra,de,len(re.findall('<TR>',t)),r[:30])
