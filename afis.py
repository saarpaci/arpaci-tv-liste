"""Wikipedia sayfalarının baş görselini (film afişi, kanal logosu) bulur."""
import json, sys, urllib.request, urllib.parse
H = {'User-Agent': 'ArpaciTV/1.0 (ev ici kullanim)'}
T = [x for x in sys.argv[1].split(';') if x]
for i in range(0, len(T), 20):
    u = 'https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'redirects': 1, 'prop': 'pageimages', 'piprop': 'original|thumbnail', 'pithumbsize': 500, 'pilicense': 'any', 'pilimit': 50, 'titles': '|'.join(T[i:i+20])})
    d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=20).read())['query']
    for p in d['pages'].values():
        o, t = p.get('original', {}), p.get('thumbnail', {})
        print('AF', p['title'], '|', o.get('width'), o.get('height'), '|', t.get('source') or o.get('source'))
