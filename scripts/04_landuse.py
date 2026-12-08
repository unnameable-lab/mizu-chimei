# 1976年の土地利用（3次メッシュ・旧日本測地系）を町の中心点に当てる
import shapefile,glob,json
T=json.load(open('towns.json'))
def tky(la,lo):  # 世界測地系→旧日本測地系（近似式）
    return la+0.00010695*la-0.000017464*lo-0.0046017, lo+0.000046038*la+0.000083043*lo-0.010040
def mesh(la,lo):
    p=int(la*1.5);u=int(lo-100);q=int((la*1.5-p)*8);r=int((lo-100-u)*8)
    v=int(((la*1.5-p)*8-q)*10);w=int(((lo-100-u)*8-r)*10)
    return f'{p:02d}{u:02d}{q}{r}{v}{w}'
M={}
for f in glob.glob('/home/claude/dl3/l03x/*/*.shp'):
    for a in shapefile.Reader(f,encoding='cp932').iterRecords():
        v=[float(x) if str(x).replace('.','',1).isdigit() and float(x)<9999999 else 0.0 for x in a[1:16]]
        land=sum(v)-v[14]
        if land<=0:continue
        # 田, 湖沼, 河川地A, 河川地B, 海浜 を「水辺・水田」とする
        M[a[0]]=[round(v[0]/land,3),round((v[10]+v[11]+v[12]+v[13])/land,3),round((v[6]+v[7])/land,3)]
out=[M.get(mesh(*tky(t[3],t[4]))) for t in T]
json.dump(out,open('lu76.json','w'))
print(len(M),sum(1 for o in out if o))
