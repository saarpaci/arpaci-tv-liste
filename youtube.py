"""Resmî YouTube kanallarının videolarını listeler, uygulama içinde oynatılabilenleri işaretler."""
import json, re, sys, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36', 'Accept-Language': 'en-GB', 'Cookie': 'SOCS=CAI; PREF=hl=en&gl=GB'}
def al(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=20) as r: return r.read().decode('utf-8', 'ignore')
def gez(o, ad):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == ad: yield v
            else: yield from gez(v, ad)
    elif isinstance(o, list):
        for v in o: yield from gez(v, ad)
def kanal(h):
    d = json.loads(re.search(r'var ytInitialData = (\{.*?\});</script>', al(f'https://www.youtube.com/{h}?gl=GB&hl=en'), re.S)[1]); o = []
    for v in gez(d, 'videoRenderer'):
        o.append((v['videoId'], v['title']['runs'][0]['text'], (v.get('lengthText') or {}).get('simpleText', '')))
    for v in gez(d, 'lockupViewModel'):
        if v.get('contentType') != 'LOCKUP_CONTENT_TYPE_VIDEO': continue
        s = next((t for t in gez(v, 'text') if isinstance(t, str) and re.fullmatch(r'[\d:]+', t)), '')
        o.append((v['contentId'], v['metadata']['lockupMetadataViewModel']['title']['content'], s))
    return o
def gomulur(i):
    try: al('https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote('https://www.youtube.com/watch?v=' + i)); return 'E'
    except urllib.error.HTTPError as e: return str(e.code)
    except Exception: return '?'
if __name__ == '__main__':
    for h in sys.argv[1:]:
        try: v = kanal(h)
        except Exception as e: print('##', h, 'HATA', repr(e)[:120]); continue
        with ThreadPoolExecutor(12) as p: g = list(p.map(lambda x: gomulur(x[0]), v))
        print('##', h, len(v))
        for (i, a, s), e in zip(v, g): print(f'{i} | {e} | {s} | {a}')
