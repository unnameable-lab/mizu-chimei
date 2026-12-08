# 地理院の標高タイル（dem_png, z11）から、町の中心と周り500mの8点の標高を読む
import json,math,os,io,urllib.request,concurrent.futures as cf
import numpy as np
from PIL import Image
Z=11;D='/home/claude/dl3/dem'
T=json.load(open('towns.json'))
def tp(la,lo):
    n=2**Z;x=(lo+180)/360*n;y=(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n
    return x,y
OFF=[(math.cos(a),math.sin(a)) for a in [i*math.pi/4 for i in range(8)]]
def ring(la,lo,r=0.5):
    return [(la+dy*r/110.57,lo+dx*r/(111.32*math.cos(math.radians(la)))) for dx,dy in OFF]
need=set()
for t in T:
    for la,lo in [(t[3],t[4])]+ring(t[3],t[4]):
        x,y=tp(la,lo);need.add((int(x),int(y)))
print('tiles',len(need))
def get(k):
    f=f'{D}/{Z}_{k[0]}_{k[1]}.png'
    if os.path.exists(f):return
    for i in range(3):
        try:
            b=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{k[0]}/{k[1]}.png',timeout=30).read();open(f,'wb').write(b);return
        except urllib.error.HTTPError as e:
            if e.code==404:open(f,'wb').write(b'');return
        except Exception:pass
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(get,need))
cache={}
def arr(k):
    if k not in cache:
        f=f'{D}/{Z}_{k[0]}_{k[1]}.png'
        if not os.path.getsize(f): cache[k]=None
        else:
            a=np.asarray(Image.open(f).convert('RGB')).astype(np.int64);v=a[...,0]*65536+a[...,1]*256+a[...,2]
            h=np.where(v<2**23,v*0.01,(v-2**24)*0.01).astype(float);h[v==2**23]=np.nan;cache[k]=h
    return cache[k]
def elev(la,lo):
    x,y=tp(la,lo);a=arr((int(x),int(y)))
    if a is None:return None
    v=a[min(255,int((y%1)*256)),min(255,int((x%1)*256))]
    return None if np.isnan(v) else float(v)
out=[]
for t in T:
    h0=elev(t[3],t[4]);rr=[elev(a,b) for a,b in ring(t[3],t[4])];rr=[r for r in rr if r is not None]
    out.append([h0, (h0-sum(rr)/len(rr)) if (h0 is not None and len(rr)>=5) else None])
json.dump(out,open('elev.json','w'))
print('ok',sum(1 for o in out if o[1] is not None),len(out))
