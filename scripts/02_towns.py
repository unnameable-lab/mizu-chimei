# 全国の町（大字・町丁目）をまとめ、水の字・高い字（対照）を付ける
import csv,re,json,sys
G=[('川と流れ','川河沢澤瀬淵渕滝瀧'),('池・沼・湿地','池沼湖潟'),('海と岸','浦浜濱江湊津洲州渚磯汐潮'),('湧き水と井戸','泉井湧'),('人が引いた水','堀溝堰樋堤'),('くぼ地','窪')]
EXTRA=[('清水','湧き水と井戸'),('久保','くぼ地'),('谷地','池・沼・湿地'),('谷戸','くぼ地'),('用水','人が引いた水')]
HIGH='山岡丘台峰嶺坂高上'   # 対照：高い土地を思わせる字
base=lambda n:re.sub(r'[一二三四五六七八九十]+丁目$','',n)
T={}
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8')):
    if not r['緯度']:continue
    k=(r['都道府県名'],r['市区町村名'],base(r['大字町丁目名']))
    T.setdefault(k,[]).append((float(r['緯度']),float(r['経度'])))
out=[]
for (pf,ci,nm),v in T.items():
    n=re.sub(r'^(大字|字)','',nm);hit=[]
    for w,g in EXTRA:
        if w in n:hit.append((g,w))
    for g,cs in G:
        for c in cs:
            if c in n and not any(c in w for _,w in hit):hit.append((g,c))
    hi=[c for c in HIGH if c in n]
    la=sum(p[0] for p in v)/len(v);lo=sum(p[1] for p in v)/len(v)
    out.append([pf,ci,n,round(la,5),round(lo,5),sorted({h[0] for h in hit}),''.join(dict.fromkeys(h[1] for h in hit)),''.join(hi)])
json.dump(out,open('towns.json','w'),ensure_ascii=False)
print(len(out),sum(1 for o in out if o[5]),sum(1 for o in out if o[7]))
