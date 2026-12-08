# 水に関する字を含む町（大字・町丁目）を全国の住所データから拾い出す
import csv,re,json,collections,sys
G=[('川と流れ','川河沢澤瀬淵渕滝瀧'),('池・沼・湿地','池沼湖潟'),('海と岸','浦浜濱江湊津洲州渚磯汐潮'),('湧き水と井戸','泉井湧'),('人が引いた水','堀溝堰樋堤'),('くぼ地','窪')]
EXTRA=[('清水','湧き水と井戸'),('久保','くぼ地'),('谷地','池・沼・湿地'),('谷戸','くぼ地'),('用水','人が引いた水')]
base=lambda n:re.sub(r'[一二三四五六七八九十]+丁目$','',n)
T={}
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8')):
    if not r['緯度']:continue
    k=(r['都道府県名'],r['市区町村名'],base(r['大字町丁目名']))
    T.setdefault(k,[]).append((float(r['緯度']),float(r['経度'])))
out=[];cnt=collections.Counter();cntc=collections.Counter()
for (pf,ci,nm),v in T.items():
    n=re.sub(r'^(大字|字)','',nm)
    hit=[]
    for w,g in EXTRA:
        if w in n: hit.append((g,w))
    for g,cs in G:
        for c in cs:
            if c in n and not any(c in w for _,w in hit): hit.append((g,c))
    if not hit: continue
    la=sum(p[0] for p in v)/len(v); lo=sum(p[1] for p in v)/len(v)
    gs=sorted({h[0] for h in hit},key=[g for g,_ in G].index); cs=''.join(dict.fromkeys(h[1] for h in hit))
    out.append([n,pf+ci,gs[0],'|'.join(gs),cs,round(la,5),round(lo,5)])
    for g in gs: cnt[g]+=1
    for h in dict.fromkeys(h[1] for h in hit): cntc[h]+=1
print(len(T),'町のうち',len(out))
print(cnt); print(cntc.most_common())
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
