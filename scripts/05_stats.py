# 水の地名は今も低いか：同じ都道府県の町を基準にした倍率と、偶然の幅（±2標準偏差）
import json,math,collections,re
T=json.load(open('towns.json'));E=json.load(open('elev.json'));U=json.load(open('lu76.json'))
LOW=-3.0   # 周り500mより3m以上低い
def f_low(i): return None if E[i][1] is None else (1.0 if E[i][1]<=LOW else 0.0)
def f_wet(i): return None if U[i] is None else (1.0 if U[i][0]+U[i][1]>=0.5 else 0.0)
def core(n,chars):
    js=[n.find(c) for c in chars if c in n]; j=min(js) if js else 0
    return n[max(0,j-1):j+2]
def test(sel,chars,f):
    idx=[i for i in range(len(T)) if sel(i) and f(i) is not None]
    cl=collections.Counter((T[i][0],T[i][1],core(T[i][2],chars)) for i in idx)
    pref=collections.defaultdict(list)
    for i in range(len(T)):
        v=f(i)
        if v is not None:pref[T[i][0]].append(v)
    base={p:sum(v)/len(v) for p,v in pref.items()}
    o=e=var=0
    for i in idx:
        w=1/cl[(T[i][0],T[i][1],core(T[i][2],chars))];q=base[T[i][0]];o+=w*f(i);e+=w*q;var+=w*w*q*(1-q)
    return dict(n=len(cl),obs=o,exp=e,ratio=o/e if e else None,z=(o-e)/math.sqrt(var) if var else 0)
GR=['川と流れ','池・沼・湿地','海と岸','湧き水と井戸','人が引いた水','くぼ地']
GC={'川と流れ':'川河沢澤瀬淵渕滝瀧','池・沼・湿地':'池沼湖潟谷','海と岸':'浦浜濱江湊津洲州渚磯汐潮','湧き水と井戸':'泉井湧清','人が引いた水':'堀溝堰樋堤用','くぼ地':'窪久谷'}
R={'groups':[],'chars':[]}
rows=[('水の字すべて',lambda i:bool(T[i][5]),'川河沢澤瀬淵渕滝瀧池沼湖潟浦浜濱江湊津洲州渚磯汐潮泉井湧堀溝堰樋堤窪')]
rows+=[(g,(lambda g:lambda i:g in T[i][5])(g),GC[g]) for g in GR]
rows+=[('（対照）高い字：山・岡・丘・台・峰・坂・高・上',lambda i:bool(T[i][7]) and not T[i][5],'山岡丘台峰嶺坂高上')]
for name,sel,ch in rows:
    a=test(sel,ch,f_low);b=test(sel,ch,f_wet)
    R['groups'].append([name,a['n'],round(a['obs'],1),round(a['exp'],1),round(a['ratio'],2),round(a['z'],1),round(b['obs'],1),round(b['exp'],1),round(b['ratio'],2),round(b['z'],1)])
    print(f"{name:24s} n={a['n']:5d} 低い {a['ratio']:.2f} z={a['z']:5.1f} | 1976水田水辺 {b['ratio']:.2f} z={b['z']:5.1f}")
for c in ['川','井','沢','津','浜','瀬','江','浦','河','池','泉','堀','沼','久保','滝','清水','窪','堤','谷地','潟','湖','樋','溝','堰','磯','山','岡','台','坂']:
    sel=(lambda c:lambda i:c in T[i][2])(c)
    a=test(sel,c[0],f_low);b=test(sel,c[0],f_wet)
    R['chars'].append([c,a['n'],round(a['ratio'],2),round(a['z'],1),round(b['ratio'],2),round(b['z'],1)])
    print(f"  {c:3s} n={a['n']:5d} 低い {a['ratio']:.2f} z={a['z']:5.1f} | 水田水辺 {b['ratio']:.2f} z={b['z']:5.1f}")
# 全国の基準
lv=[f_low(i) for i in range(len(T)) if f_low(i) is not None];wv=[f_wet(i) for i in range(len(T)) if f_wet(i) is not None]
R['base']=[round(sum(lv)/len(lv),3),round(sum(wv)/len(wv),3)];print('base',R['base'])
json.dump(R,open('stats.json','w'),ensure_ascii=False)
