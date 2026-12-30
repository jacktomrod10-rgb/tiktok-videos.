# common frame: 16384 m square, x east, z south; origin lon -1.975 lat 50.700
import numpy as np, geopandas as gpd, rasterio, math, glob, os, json, warnings
from rasterio import features; from rasterio.transform import from_origin
from PIL import Image; from scipy import ndimage as nd
warnings.filterwarnings('ignore')
LON0,LAT0=-1.975,50.700; KX=111320*math.cos(math.radians(LAT0)); KZ=111132.
X0,Z0,SZ=-9600.,-6144.,16384.
def to_xy(g): # lon/lat -> metres with y = -z
    from shapely import transform
    return transform(g,lambda a:np.c_[(a[:,0]-LON0)*KX,(a[:,1]-LAT0)*KZ])
def load(t):
    g=gpd.read_parquet(f'ov_{t}.parquet'); g['geometry']=to_xy(g.geometry.values); 
    g['n']=g.names.map(lambda x:(x or {}).get('primary') if isinstance(x,dict) else None) if 'names' in g else None
    return g
def ras(shapes,N,win=(X0,Z0,SZ),val=1,all_touched=False):
    x0,z0,s=win; T=from_origin(x0,-z0,s/N,s/N)
    shapes=[(g,v) for g,v in shapes if not g.is_empty]
    if not shapes: return np.zeros((N,N),np.float32)
    return features.rasterize(shapes,out_shape=(N,N),transform=T,fill=0,dtype='float32',all_touched=all_touched)
def lonlat(N,win=(X0,Z0,SZ)):
    x0,z0,s=win; c=(np.arange(N)+.5)*s/N; return (x0+c)/KX+LON0, LAT0-(z0+c)/KZ
def dem(N,z,win=(X0,Z0,SZ)):
    fs=glob.glob(f'z{z}/*.png'); xs=sorted({int(os.path.basename(f).split('_')[0]) for f in fs}); ys=sorted({int(os.path.basename(f)[:-4].split('_')[1]) for f in fs})
    M=np.zeros((len(ys)*256,len(xs)*256),np.float32)
    for f in fs:
        a,b=map(int,os.path.basename(f)[:-4].split('_')); p=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
        M[(b-ys[0])*256:(b-ys[0]+1)*256,(a-xs[0])*256:(a-xs[0]+1)*256]=p[...,0]*256+p[...,1]+p[...,2]/256-32768
    lo,la=lonlat(N,win); n=2**z*256
    px=(lo+180)/360*n-xs[0]*256-.5; py=(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n-ys[0]*256-.5
    return nd.map_coordinates(M,np.meshgrid(py,px,indexing='ij'),order=1,mode='nearest')
def sat(path,N,win=(X0,Z0,SZ)):
    from rasterio.warp import reproject,Resampling,transform as wt
    with rasterio.open(path) as d:
        lo,la=lonlat(N,win); 
        # sample via coarse grid of transformed coords
        LO,LA=np.meshgrid(lo[[0,-1]],la[[0,-1]]); X,Y=wt('EPSG:4326',d.crs,LO.ravel(),LA.ravel())
        A=np.c_[np.ones(4),[0,1,0,1],[0,0,1,1],[0,0,0,1]]; cx=np.linalg.solve(A,X); cy=np.linalg.solve(A,Y)
        w=d.window(min(X)-200,min(Y)-200,max(X)+200,max(Y)+200).round_offsets().round_lengths(); a=d.read(window=w).astype(np.float32); T=d.window_transform(w)
    u,v=np.meshgrid(np.linspace(0,1,N),np.linspace(0,1,N)); E=cx[0]+cx[1]*u+cx[2]*v+cx[3]*u*v; Nn=cy[0]+cy[1]*u+cy[2]*v+cy[3]*u*v
    c=(E-T.c)/T.a-.5; r=(Nn-T.f)/T.e-.5
    return np.stack([nd.map_coordinates(b,[r,c],order=1,mode='nearest') for b in a],-1)
def noise(N,cells,seed=0,oct=5):
    r=np.random.default_rng(seed); o=np.zeros((N,N),np.float32); amp=1;tot=0
    for k in range(oct):
        c=min(cells*2**k,N); g=r.random((c+3,c+3)).astype(np.float32); m=nd.zoom(g,(N/c)*1.0,order=1)[:N,:N] if N%c==0 else nd.zoom(g,N/c+.01,order=1)[:N,:N]
        o+=amp*m; tot+=amp; amp*=.5
    return o/tot
