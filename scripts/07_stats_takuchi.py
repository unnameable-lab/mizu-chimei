# 水の地名の町は、50年でどれだけ宅地になったか（1976→2021、3次メッシュ）
import json,math,collections
T=json.load(open('towns.json'));U=json.load(open('lu76.json'));V=json.load(open('lu21.json'))
def wet76(i):return None if U[i] is None else U[i][0]+U[i][1]>=0.5
def f_b76(i):return None if U[i] is None else float(U[i][2]>=0.5)
def f_b21(i):return None if V[i] is None else float(V[i][2]>=0.5)
def f_conv(i):  # 1976年に田・水辺だった町が、2021年に建物用地が半分以上に
    if U[i] is None or V[i] is None or not wet76(i):return None
    return float(V[i][2]>=0.5)
def f_wet21(i): # 1976年に田・水辺だった町が、2021年も田・水辺のまま
    if U[i] is None or V[i] is None or not wet76(i):return None
    return float(V[i][0]+V[i][1]>=0.5)
def core(n,chars):
    js=[n.find(c) for c in chars if c in n]; j=min(js) if js else 0
    return n[max(0,j-1):j+2]
def test(sel,chars,f):
    idx=[i for i in range(len(T)) if sel(i) and f(i) is not None]
    if not idx:return dict(n=0,ratio=None,z=0,obs=0,exp=0)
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
def mean(sel,k,src):
    v=[src[i][k] for i in range(len(T)) if sel(i) and U[i] and V[i]];return sum(v)/len(v)
GR=['川と流れ','池・沼・湿地','海と岸','湧き水と井戸','人が引いた水','くぼ地']
GC={'川と流れ':'川河沢澤瀬淵渕滝瀧','池・沼・湿地':'池沼湖潟谷','海と岸':'浦浜濱江湊津洲州渚磯汐潮','湧き水と井戸':'泉井湧清','人が引いた水':'堀溝堰樋堤用','くぼ地':'窪久谷'}
rows=[('水の字すべて',lambda i:bool(T[i][5]),'川河沢澤瀬淵渕滝瀧池沼湖潟浦浜濱江湊津洲州渚磯汐潮泉井湧堀溝堰樋堤窪')]
rows+=[(g,(lambda g:lambda i:g in T[i][5])(g),GC[g]) for g in GR]
rows+=[('（対照）高い字：山・岡・丘・台・峰・坂・高・上',lambda i:bool(T[i][7]) and not T[i][5],'山岡丘台峰嶺坂高上')]
rows+=[('全国の町',lambda i:True,'')]
R={'groups':[],'chars':[]}
print('名前 | 平均：建物76→21 田水辺76→21 | 2021市街地 倍率 z | 田水辺だった町のうち宅地化 倍率 z | 田水辺のまま 倍率 z')
for name,sel,ch in rows:
    m=[mean(sel,2,U),mean(sel,2,V),mean(sel,0,U)+mean(sel,1,U),mean(sel,0,V)+mean(sel,1,V)]
    a=test(sel,ch,f_b21);b=test(sel,ch,f_conv);c=test(sel,ch,f_wet21)
    R['groups'].append([name,a['n'],*[round(x,3) for x in m],round(a['ratio'],2),round(a['z'],1),b['n'],round(b['obs'],1),round(b['exp'],1),round(b['ratio'],2),round(b['z'],1),round(c['ratio'],2),round(c['z'],1)])
    print(f"{name[:12]:12s} n={a['n']:6d} 建物 {m[0]:.2f}→{m[1]:.2f} 田水辺 {m[2]:.2f}→{m[3]:.2f} | 市街地 {a['ratio']:.2f} {a['z']:5.1f} | 宅地化 n={b['n']:5d} {b['ratio']:.2f} {b['z']:5.1f} | 残る {c['ratio']:.2f} {c['z']:5.1f}")
for ch in ['川','井','沢','津','浜','瀬','江','浦','河','池','泉','堀','沼','久保','滝','清水','窪','堤','谷地','潟','湖','樋','溝','堰','磯','山','岡','台','坂']:
    sel=(lambda c:lambda i:c in T[i][2])(ch)
    a=test(sel,ch[0],f_b21);b=test(sel,ch[0],f_conv);c=test(sel,ch[0],f_wet21)
    if b['n']<15: br=None
    R['chars'].append([ch,a['n'],round(a['ratio'],2),round(a['z'],1),b['n'],round(b['ratio'],2) if b['ratio'] else None,round(b['z'],1),round(c['ratio'],2) if c['ratio'] else None,round(c['z'],1)])
    print(f"  {ch:3s} n={a['n']:5d} 市街地 {a['ratio']:.2f} {a['z']:5.1f} | 宅地化 n={b['n']:5d} {b['ratio'] or 0:.2f} {b['z']:5.1f} | 残る {c['ratio'] or 0:.2f} {c['z']:5.1f}")
w=[f_conv(i) for i in range(len(T)) if f_conv(i) is not None];R['base']=[len(w),round(sum(w)/len(w),3)]
print('base wet76 towns',R['base'])
json.dump(R,open('stats_takuchi.json','w'),ensure_ascii=False)
