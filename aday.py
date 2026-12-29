"""Resmî YouTube kanallarındaki filmleri toplar ve IMDb'nin açık veri dosyalarıyla (kişisel kullanım) eşleştirip puan ekler."""
import csv, gzip, io, json, re, sys, unicodedata, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor
from youtube import al, gez
csv.field_size_limit(10**9)
def sn(s):
    n = 0
    for p in s.split(':'): n = n * 60 + int(p or 0)
    return n
def veri(u): return json.loads(re.search(r'var ytInitialData = (\{.*?\});</script>', al(u), re.S)[1])
def videolar(d):
    o = []
    for ad in ('videoRenderer', 'playlistVideoRenderer', 'gridVideoRenderer'):
        for v in gez(d, ad):
            t = v.get('title') or {}
            o.append((v.get('videoId'), (t.get('runs') or [{}])[0].get('text') or t.get('simpleText', ''), (v.get('lengthText') or {}).get('simpleText', '')))
    for v in gez(d, 'lockupViewModel'):
        if v.get('contentType') != 'LOCKUP_CONTENT_TYPE_VIDEO': continue
        s = next((t for t in gez(v, 'text') if isinstance(t, str) and re.fullmatch(r'[\d:]+', t)), '')
        o.append((v['contentId'], v['metadata']['lockupMetadataViewModel']['title']['content'], s))
    return o
def kanal(h):
    """Kanalın adı, yükleme listesi ve bütün oynatma listelerinin ilk 100 videosu."""
    try:
        s = al(f'https://www.youtube.com/{h}/playlists?gl=GB&hl=en')
        u = re.search(r'"externalId":"(UC[\w-]{22})"', s)[1]; ad = (re.search(r'<meta property="og:title" content="([^"]*)"', s) or [0, h])[1]
        pl = list(dict.fromkeys(re.findall(r'"(PL[\w-]{16,40})"', s)))[:30]
        L = {}
        def bir(p):
            try: return videolar(veri(f'https://www.youtube.com/playlist?list={p}&gl=GB&hl=en'))
            except Exception: return []
        with ThreadPoolExecutor(4) as e:
            for r in e.map(bir, ['UULF' + u[2:], 'UULP' + u[2:], 'UU' + u[2:]] + pl):
                for i, t, z in r:
                    if i and z: L[i] = (t, sn(z))
        return h, ad, len(pl), L
    except Exception as e: return h, 'HATA ' + repr(e)[:80], 0, {}
def ara(q):
    """Aramada çıkan uzun videoların kanalları; yeni resmî kanal bulmak için."""
    try:
        o = []
        for v in gez(veri('https://www.youtube.com/results?sp=EgIYAg%253D%253D&search_query=' + urllib.request.quote(q)), 'videoRenderer'):
            k = v['ownerText']['runs'][0]
            if 'browseEndpoint' not in k.get('navigationEndpoint', {}): continue
            r = 'VERIFIED' in json.dumps(v.get('ownerBadges', []))
            o.append(f"{'+' if r else ' '} {k['text']} {k['navigationEndpoint']['browseEndpoint'].get('canonicalBaseUrl','')} | {v['title']['runs'][0]['text'][:70]} | {(v.get('lengthText') or {}).get('simpleText')}")
        return q, o
    except Exception as e: return q, [repr(e)[:80]]
def duz(s):
    s = unicodedata.normalize('NFKD', s.lower().replace('&', ' and ')).encode('ascii', 'ignore').decode() if s.isascii() or not re.search('[а-я가-힣]', s.lower()) else s.lower()
    s = re.sub(r"[^\w\s]", ' ', s.replace("'", '').replace('’', '')); return re.sub(r'\s+', ' ', s).strip()
COP = re.compile(r'\b(full|free|complete|official|hd|4k|movie|movies|film|films|english|subtitles?|subs?|with|with eng|eng|remastered|restored|feature|length)\b', re.I)
def parcalar(t):
    p = [t] + re.split(r'\s*[|()\[\]:•/!–—"“”«»]\s*|\s+-\s+', t); o = set()
    for x in p + [' '.join(p[1:3])]:
        for y in (x, COP.sub(' ', x), re.sub(r'\b(19|20)\d\d\b', ' ', COP.sub(' ', x))):
            y = duz(y)
            if len(y) > 1 and not y.isdigit(): o.add(y)
    return o
def tsv(ad):
    r = urllib.request.urlopen(f'https://datasets.imdbws.com/{ad}.tsv.gz', timeout=120)
    f = io.TextIOWrapper(gzip.GzipFile(fileobj=io.BufferedReader(r, 1 << 20)), encoding='utf-8'); f.readline()
    for s in f: yield s.rstrip('\n').split('\t')
if __name__ == '__main__':
    A = json.load(open('aday_girdi.json'))
    with ThreadPoolExecutor(3) as e:
        for q, o in e.map(ara, A.get('ara', [])):
            print('?? ' + q); print('\n'.join('   ' + x for x in o[:14]), flush=True)
        V = {}
        for h, ad, n, L in e.map(kanal, A['kanal']):
            print(f'# {h} | {ad} | {n} liste | {len(L)} video', flush=True)
            for i, (t, z) in L.items(): V.setdefault(i, (t, z, h))
    enaz = A.get('enaz', 40) * 60; kisa = set(A.get('kisa', []))
    V = {i: v for i, v in V.items() if v[1] >= (150 if v[2] in kisa else enaz)}
    print('toplam aday video', len(V), flush=True)
    P = {i: parcalar(v[0]) for i, v in V.items()}; S = set().union(*P.values()) if P else set()
    R = {x[0]: (float(x[1]), int(x[2])) for x in tsv('title.ratings')}
    ad2t = collections.defaultdict(set); B = {}
    TUR = {'movie', 'tvMovie', 'short', 'video', 'tvMiniSeries', 'tvSpecial', 'tvShort'}
    for x in tsv('title.basics'):
        if x[0] not in R or x[1] not in TUR: continue
        B[x[0]] = x
        for y in {duz(x[2]), duz(x[3])} & S: ad2t[y].add(x[0])
    for x in tsv('title.akas'):
        if x[0] in B:
            y = duz(x[2])
            if y in S: ad2t[y].add(x[0])
    O = []
    for i, (t, z, h) in V.items():
        yil = {int(y) for y in re.findall(r'\b(19[1-9]\d|20[0-2]\d)\b', t)}; en = None
        for p in P[i]:
            for c in ad2t.get(p, ()):
                b = B[c]; r, oy = R[c]
                if b[7] == '\\N' or b[5] == '\\N': continue
                f = abs(int(b[7]) * 60 - z); 
                if f > max(150, z * .07): continue
                y = int(b[5])
                if yil and not any(abs(y - k) <= 1 for k in yil): continue
                puan = (len(p.split()) * 3 + (4 if yil else 0) - f / 60 + min(oy, 20000) ** .3)
                if not en or puan > en[0]: en = (puan, c, r, oy, p)
        if en:
            b = B[en[1]]; O.append(dict(yt=i, baslik=t, sn=z, kanal=h, imdb=en[1], tip=b[1], ad=b[2], oz=b[3], yil=int(b[5]), dk=int(b[7]), tur=b[8], puan=en[2], oy=en[3], esles=en[4]))
    # elle istenen filmler (Internet Archive için): ad|yıl
    E = {}
    I = {tuple(x.rsplit('|', 1)) for x in A.get('elle', [])}; ist = {(duz(a), int(y)): f'{a}|{y}' for a, y in I}
    for c, b in B.items():
        if b[5].isdigit():
            for n in {duz(b[2]), duz(b[3])}:
                for dy in (0, -1, 1):
                    k = ist.get((n, int(b[5]) + dy))
                    if k and (k not in E or R[c][1] > E[k]['oy']): E[k] = dict(imdb=c, ad=b[2], yil=int(b[5]), dk=b[7], tur=b[8], puan=R[c][0], oy=R[c][1])
    json.dump(dict(film=sorted(O, key=lambda x: -x['puan']), elle=E, tum={i: v for i, v in V.items()}), open('aday.json', 'w'), ensure_ascii=False, indent=0)
    print('eşleşen', len(O))
