import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(sys.argv[1], encoding='utf-8'))
print(d['hits']['total'])
for h in d['hits']['hits']:
    m = h['metadata']
    t = ' '.join(re.sub('<[^>]+>', ' ', m.get('description', '')).split())
    k = re.search('neptun|centaur|on-?board|moving|solar system', (m['title'] + t).lower())
    print('-', h['id'], m['publication_date'], m['title'][:150], '|', ', '.join(c['name'] for c in m['creators'][:2]))
    if k and 'NMG' not in m['title']:
        print('     ', t[:900])
