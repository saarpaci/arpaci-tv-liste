"""Seçilen filmler için IMDb açık verisinden yönetmen, oyuncu, yıl ve puan alır."""
import json, collections
from aday import tsv
G=json.load(open('kisi_girdi.json')); S=set(G['yt'].values())|set(G['elle'].values()); O={t:dict(yon=[],oy=[]) for t in S}; N=set()
for x in tsv('title.basics'):
    if x[0] in S: O[x[0]].update(ad=x[2],oz=x[3],yil=x[5],dk=x[7],tur=x[8],tip=x[1])
for x in tsv('title.ratings'):
    if x[0] in S: O[x[0]].update(puan=float(x[1]),oyla=int(x[2]))
for x in tsv('title.crew'):
    if x[0] in S and x[1]!='\\N': O[x[0]]['yon']=x[1].split(',')[:2]; N|=set(O[x[0]]['yon'])
for x in tsv('title.principals'):
    if x[0] in S and x[3] in('actor','actress') and len(O[x[0]]['oy'])<4: O[x[0]]['oy'].append(x[2]); N.add(x[2])
A={x[0]:x[1] for x in tsv('name.basics') if x[0] in N}
for v in O.values(): v['yon']=[A.get(n,'?') for n in v['yon']]; v['oy']=[A.get(n,'?') for n in v['oy']]
json.dump(dict(yt={i:O[t] for i,t in G['yt'].items()},elle={i:O[t] for i,t in G['elle'].items()}),open('aday.json','w'),ensure_ascii=False,indent=0)
