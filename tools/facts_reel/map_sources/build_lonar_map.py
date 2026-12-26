import numpy as np,cv2,io,json,subprocess,re,math,sys
from concurrent.futures import ThreadPoolExecutor as TP
import requests,rasterio,shapefile
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_bounds as fb
from PIL import Image
R=6378137.0
def mx(lon): return R*math.radians(lon)
def my(lat): return R*math.log(math.tan(math.pi/4+math.radians(lat)/2))
O="/tmp/w/map/"
S=requests.Session()
def tile(z,x,y):
    for _ in range(4):
        try:
            r=S.get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png",timeout=30); r.raise_for_status()
            a=np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB")).astype(np.float32); return a[...,0]*256+a[...,1]+a[...,2]/256-32768
        except Exception as e: err=e
    raise err
def relief(name,w,s,e,n,z,ex):
    W=2*math.pi*R; N=2**z; ts=W/N
    x0=int((mx(w)+W/2)//ts);x1=int((mx(e)+W/2)//ts);y0=int((W/2-my(n))//ts);y1=int((W/2-my(s))//ts)
    dem=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    def f(c):
        dem[(c[1]-y0)*256:(c[1]-y0+1)*256,(c[0]-x0)*256:(c[0]-x0+1)*256]=tile(z,*c)
    with TP(16) as p: list(p.map(f,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]))
    L=x0*ts-W/2;T=W/2-y0*ts; H,Wd=dem.shape; res=ts/256
    tr=fb(L,T-H*res,L+Wd*res,T,Wd,H)
    col=np.zeros((3,H,Wd),np.uint8)
    with rasterio.open("/tmp/w/geo/NE2_50M_SR_W/NE2_50M_SR_W.tif") as d:
        for b in range(3): reproject(rasterio.band(d,b+1),col[b],dst_transform=tr,dst_crs="EPSG:3857",src_crs="EPSG:4326",resampling=Resampling.cubic)
    col=col.transpose(1,2,0).astype(np.float32)/255
    gy,gx=np.gradient(np.maximum(dem,0)*ex/res); 
    n_=1/np.sqrt(gx*gx+gy*gy+1); sh=(-gx*-0.55+ -gy*-0.55+0.63)*n_/0.63 if False else ((gx*0.55+gy*0.55)+0.63)*n_/0.63
    sea=dem<=0
    land=col*np.array([.62,.66,.52])*np.clip(sh,.3,1.7)[...,None]
    dp=np.clip(-dem/4000,0,1)[...,None]
    sg=((np.gradient(np.minimum(dem,0)*ex*.4/res)[1])*.55+1)
    seac=(np.array([.10,.26,.36])*(1-dp)+np.array([.03,.11,.20])*dp)*np.clip(sg,.7,1.3)[...,None]
    o=np.where(sea[...,None],seac,land); o=(np.clip(o,0,1)*255).astype(np.uint8)
    Image.fromarray(o).save(O+name+".jpg",quality=93); print(name,o.shape,flush=True)
    return [L,T-H*res,L+Wd*res,T]
base="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
def ls(p): return re.findall(r"<Prefix>([^<]*L2A/)",S.get(f"{base}?list-type=2&prefix={p}&delimiter=/",timeout=30).text)
def s2(name,b,W,items):
    H=int(W*(b[3]-b[1])/(b[2]-b[0])); tr=fb(*b,W,H); acc=np.zeros((3,H,W),np.uint8)
    def rd(p):
        o=np.zeros((3,H,W),np.uint8)
        try:
            with rasterio.open("/vsicurl/"+base+p+"TCI.tif") as d:
                res=(b[2]-b[0])/W
                lv=[i for i,f in enumerate(d.overviews(1)) if f*10<=res*1.3]
            with rasterio.open("/vsicurl/"+base+p+"TCI.tif",**({"overview_level":lv[-1]} if lv else {})) as d:
                for k in range(3): reproject(rasterio.band(d,k+1),o[k],dst_transform=tr,dst_crs="EPSG:3857",src_nodata=0,resampling=Resampling.cubic)
        except Exception as e: print(p,str(e)[:60])
        return o
    with TP(8) as ex: rs=list(ex.map(rd,items))
    return acc,rs
def merge(rs):
    st=np.stack([r.transpose(1,2,0) for r in rs]).astype(np.float32); lum=st.sum(3); lum[lum==0]=1e9
    st=st[np.argsort(lum,0)[0],np.arange(st.shape[1])[:,None],np.arange(st.shape[2])[None]]
    return st.astype(np.uint8)
meta={}
if __name__=="__main__":
    meta["india"]=relief("india",58,2,102,41,6,7)
    meta["state"]=relief("state",70,9.5,84,27.5,8,5)
    # district mosaic
    b=[mx(75.35),my(18.9),mx(77.45),my(22.3)]
    it=[]
    for c in "EFG":
        for r in "BCDE":
            v=[p for p in ls(f"sentinel-s2-l2a-cogs/43/Q/{c}{r}/2020/2/") if "_0_" in p]; it+=v[:6]
    print(len(it),flush=True)
    _,rs=s2("district",b,1700,it)
    st=np.stack([r.transpose(1,2,0) for r in rs]); lum=st.astype(np.int32).sum(3); 
    ok=lum>0; o=np.zeros(st.shape[1:],np.uint8)
    m=np.ma.masked_array(lum,~ok); idx=np.ma.argsort(m,0,fill_value=10**6); cnt=ok.sum(0)
    pick=np.take_along_axis(idx,np.maximum((cnt-1)//2,0)[None],0)[0]
    o=st[pick,np.arange(st.shape[1])[:,None],np.arange(st.shape[2])[None]]
    Image.fromarray(o).save(O+"district.jpg",quality=93); meta["district"]=b; print("district",o.shape,flush=True)
    cx,cy=mx(76.508),my(19.976); hw=5200; b=[cx-hw,cy-hw*1.7,cx+hw,cy+hw*1.7]
    _,rs=s2("l",b,1000,["sentinel-s2-l2a-cogs/43/Q/FC/2020/5/S2B_43QFC_20200526_0_L2A/","sentinel-s2-l2a-cogs/43/Q/FC/2020/6/S2B_43QFC_20200605_0_L2A/","sentinel-s2-l2a-cogs/43/Q/FC/2020/6/S2A_43QFC_20200610_0_L2A/","sentinel-s2-l2a-cogs/43/Q/FC/2020/12/S2A_43QFC_20201207_0_L2A/"])
    for n,r in zip(("0526","0605","0610","1207"),rs): Image.fromarray(r.transpose(1,2,0)).save(O+f"lonar_{n}.png")
    meta["lonar"]=b
    # borders, simplified, mercator
    def rings(f,test,tol):
        out=[]
        for r in shapefile.Reader("/tmp/w/geo/"+f,encoding="latin1").iterShapeRecords():
            d=r.record.as_dict()
            if not test(d): continue
            P=r.shape.points; Q=list(r.shape.parts)+[len(P)]
            for a,c in zip(Q,Q[1:]):
                p=np.array([(mx(x),my(y)) for x,y in P[a:c]],np.float32)
                p=cv2.approxPolyDP(p[:,None],tol,True)[:,0]
                if len(p)>5 and cv2.contourArea(p)>tol*tol*6: out.append([d["ST_NM"],p.round().astype(int).tolist()])
        return out
    json.dump({"bounds":meta,"states":rings("Admin2",lambda d:1,1500),"district":rings("2011_Dist",lambda d:d["DISTRICT"]=="Buldana",150)},open(O+"map.json","w"))
