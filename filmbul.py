"""Lisanslı YouTube kanallarındaki uzun filmleri bulur; İngiltere'de ve uygulama içinde oynatılabilenleri ayırır."""
import json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from youtube import al, gez, kanal
def sure(s):
    n = 0
    for p in s.split(':'): n = n * 60 + int(p or 0)
    return n // 60
def cid(h): return re.search(r'"(?:externalId|browseId)":"(UC[\w-]{22})"', al(f'https://www.youtube.com/{h}'))[1]
def liste(l):
    d = json.loads(re.search(r'var ytInitialData = (\{.*?\});</script>', al(f'https://www.youtube.com/playlist?list={l}&gl=GB&hl=en'), re.S)[1]); o = []
    for v in gez(d, 'playlistVideoRenderer'): o.append((v['videoId'], v['title']['runs'][0]['text'], (v.get('lengthText') or {}).get('simpleText', '')))
    for v in gez(d, 'lockupViewModel'):
        if v.get('contentType') != 'LOCKUP_CONTENT_TYPE_VIDEO': continue
        s = next((t for t in gez(v, 'text') if isinstance(t, str) and re.fullmatch(r'[\d:]+', t)), '')
        o.append((v['contentId'], v['metadata']['lockupMetadataViewModel']['title']['content'], s))
    return o
def ayrinti(i):
    """(İngiltere'de var mı, gömülebilir mi, açıklama)"""
    try:
        h = al(f'https://www.youtube.com/watch?v={i}&gl=GB&hl=en')
        c = re.search(r'"availableCountries":(\[.*?\])', h); a = re.search(r'"shortDescription":"((?:[^"\\]|\\.)*)"', h)
        g = re.search(r'"playableInEmbed":(true|false)', h); d = re.search(r'"playabilityStatus":\{"status":"(\w+)"', h)
        return ('?' if not c else 'GB' in json.loads(c[1])), (g[1] if g else '?'), (d[1] if d else '?'), json.loads('"' + a[1] + '"') if a else ''
    except Exception as e: return '?', '?', repr(e)[:60], ''
if __name__ == '__main__':
    hepsi = {}
    for h in sys.argv[1:]:
        try:
            v = kanal(h + '/videos'); u = cid(h)
            for on in ('UULP', 'UULF'):
                try: v += liste(on + u[2:])
                except Exception as e: print('# liste yok', h, on, repr(e)[:80])
            for i, a, s in v:
                if s and sure(s) >= 40: hepsi.setdefault(i, dict(id=i, baslik=a, dk=sure(s), kanal=h))
            print('#', h, len(v), len(hepsi), flush=True)
        except Exception as e: print('#', h, 'HATA', repr(e)[:100], flush=True)
    with ThreadPoolExecutor(8) as p: r = list(p.map(ayrinti, hepsi))
    for f, (gb, gm, du, ac) in zip(hepsi.values(), r): f.update(gb=gb, gomulu=gm, durum=du, aciklama=ac[:900])
    json.dump(list(hepsi.values()), open('bulunan.json', 'w'), ensure_ascii=False, indent=1)
