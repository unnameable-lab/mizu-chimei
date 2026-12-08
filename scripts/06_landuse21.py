# 2021年の土地利用（3次メッシュ・世界測地系）を町の中心点に当てる
import shapefile,glob,json
T=json.load(open('towns.json'))
def mesh(la,lo):
    p=int(la*1.5);u=int(lo-100);q=int((la*1.5-p)*8);r=int((lo-100-u)*8)
    v=int(((la*1.5-p)*8-q)*10);w=int(((lo-100-u)*8-r)*10)
    return f'{p:02d}{u:02d}{q}{r}{v}{w}'
M={}
for f in glob.glob('/home/claude/dl4/x/**/*.shp',recursive=True):
    for a in shapefile.Reader(f,encoding='cp932').iterRecords():
        v=[float(x or 0) for x in a[1:14]]
        # 田,他農用地,森林,荒地,建物用地,道路,鉄道,他用地,河川湖沼,海浜,海水域,ゴルフ場,範囲外
        land=sum(v)-v[10]-v[12]
        if land<=0:continue
        M[a[0]]=[round(v[0]/land,3),round((v[8]+v[9])/land,3),round(v[4]/land,3)]
out=[M.get(mesh(t[3],t[4])) for t in T]
json.dump(out,open('lu21.json','w'))
print(len(M),sum(1 for o in out if o))
